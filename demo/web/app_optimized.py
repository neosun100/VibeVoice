import datetime
import asyncio
import json
import os
import time
import psutil
from pathlib import Path
from typing import Optional

import torch
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.websockets import WebSocketDisconnect, WebSocketState

from vibevoice.modular.modeling_vibevoice_streaming_inference import (
    VibeVoiceStreamingForConditionalGenerationInference,
)
from vibevoice.processor.vibevoice_streaming_processor import (
    VibeVoiceStreamingProcessor,
)

BASE = Path(__file__).parent
SAMPLE_RATE = 24_000

# Global metrics
metrics = {
    "total_requests": 0,
    "active_connections": 0,
    "total_tokens_generated": 0,
    "total_inference_time": 0.0,
    "avg_tokens_per_second": 0.0,
    "model_loaded": False,
    "gpu_available": torch.cuda.is_available(),
}

app = FastAPI(title="VibeVoice Realtime TTS")

# Import existing service
import sys
sys.path.insert(0, str(BASE))
from app import StreamingTTSService, get_timestamp

# Initialize service
model_path = os.environ.get("MODEL_PATH", "default_model")
device = os.environ.get("MODEL_DEVICE", "cuda")
service = StreamingTTSService(model_path=model_path, device=device)

@app.on_event("startup")
async def startup():
    """Load model on startup"""
    print(f"[{get_timestamp()}] Starting VibeVoice TTS service...")
    service.load()
    metrics["model_loaded"] = True
    
    # Warmup
    print(f"[{get_timestamp()}] Warming up model...")
    try:
        warmup_text = "Hello, this is a warmup test."
        list(service.stream(warmup_text, cfg_scale=1.5, inference_steps=5))
        print(f"[{get_timestamp()}] Model warmup complete")
    except Exception as e:
        print(f"[{get_timestamp()}] Warmup failed: {e}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    gpu_info = {}
    if torch.cuda.is_available():
        gpu_info = {
            "gpu_name": torch.cuda.get_device_name(0),
            "gpu_memory_allocated": f"{torch.cuda.memory_allocated(0) / 1024**3:.2f} GB",
            "gpu_memory_reserved": f"{torch.cuda.memory_reserved(0) / 1024**3:.2f} GB",
        }
    
    return JSONResponse({
        "status": "healthy",
        "model_loaded": metrics["model_loaded"],
        "gpu_available": metrics["gpu_available"],
        "gpu_info": gpu_info,
        "active_connections": metrics["active_connections"],
        "timestamp": get_timestamp(),
    })

@app.get("/config")
async def get_config():
    """Get available voices configuration"""
    voices = sorted(service.voice_presets.keys())
    return JSONResponse({
        "voices": voices,
        "default_voice": service.default_voice_key,
    })

@app.get("/metrics")
async def get_metrics():
    """Performance metrics endpoint"""
    gpu_metrics = {}
    if torch.cuda.is_available():
        gpu_metrics = {
            "gpu_utilization": f"{torch.cuda.utilization(0)}%",
            "gpu_memory_used": torch.cuda.memory_allocated(0) / 1024**3,
            "gpu_memory_total": torch.cuda.get_device_properties(0).total_memory / 1024**3,
            "gpu_memory_percent": (torch.cuda.memory_allocated(0) / torch.cuda.get_device_properties(0).total_memory) * 100,
        }
    
    cpu_metrics = {
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "memory_percent": psutil.virtual_memory().percent,
        "memory_used_gb": psutil.virtual_memory().used / 1024**3,
        "memory_total_gb": psutil.virtual_memory().total / 1024**3,
    }
    
    return JSONResponse({
        "service_metrics": {
            "total_requests": metrics["total_requests"],
            "active_connections": metrics["active_connections"],
            "total_tokens_generated": metrics["total_tokens_generated"],
            "avg_tokens_per_second": round(metrics["avg_tokens_per_second"], 2),
            "total_inference_time_seconds": round(metrics["total_inference_time"], 2),
        },
        "gpu_metrics": gpu_metrics,
        "system_metrics": cpu_metrics,
        "timestamp": get_timestamp(),
    })

@app.get("/")
async def index():
    return FileResponse(BASE / "index.html")

@app.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    metrics["active_connections"] += 1
    metrics["total_requests"] += 1
    
    start_time = time.time()
    tokens_generated = 0
    
    try:
        params = dict(websocket.query_params)
        text = params.get("text", "")
        cfg = float(params.get("cfg", "1.5"))
        steps = int(params.get("steps", "5"))
        voice = params.get("voice")
        
        print(f"[{get_timestamp()}] Request: text_len={len(text)}, cfg={cfg}, steps={steps}, voice={voice}")
        
        if not text.strip():
            await websocket.send_json({"error": "Empty text"})
            return
        
        for audio_chunk in service.stream(
            text=text,
            cfg_scale=cfg,
            inference_steps=steps,
            voice_key=voice,
        ):
            if websocket.client_state != WebSocketState.CONNECTED:
                break
            
            audio_bytes = (audio_chunk * 32767).astype("int16").tobytes()
            await websocket.send_bytes(audio_bytes)
            tokens_generated += len(audio_chunk)
        
        elapsed = time.time() - start_time
        tokens_per_sec = tokens_generated / elapsed if elapsed > 0 else 0
        
        # Update metrics
        metrics["total_tokens_generated"] += tokens_generated
        metrics["total_inference_time"] += elapsed
        if metrics["total_requests"] > 0:
            metrics["avg_tokens_per_second"] = metrics["total_tokens_generated"] / metrics["total_inference_time"]
        
        print(f"[{get_timestamp()}] Completed: {tokens_generated} tokens in {elapsed:.2f}s ({tokens_per_sec:.1f} tok/s)")
        
    except WebSocketDisconnect:
        print(f"[{get_timestamp()}] Client disconnected")
    except Exception as e:
        print(f"[{get_timestamp()}] Error: {e}")
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.send_json({"error": str(e)})
    finally:
        metrics["active_connections"] -= 1
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.close()

@app.get("/api-docs")
async def api_docs():
    """API documentation page"""
    return FileResponse(BASE / "api-guide-cn.html")

app.mount("/", StaticFiles(directory=str(BASE), html=True), name="static")
