<div align="center">

# 🎙️ VibeVoice

### Open-Source Real-Time Text-to-Speech with Streaming Input

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://hub.docker.com/r/neosun/vibevoice-allinone)
[![HuggingFace](https://img.shields.io/badge/🤗-Models-yellow)](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f)

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="400">
</picture>

**VibeVoice** is a cutting-edge framework for generating **expressive**, **long-form**, **multi-speaker** conversational audio from text, developed by Microsoft Research.

[🌐 Project Page](https://microsoft.github.io/VibeVoice) | [📄 Technical Report](https://arxiv.org/pdf/2508.19205) | [🤗 Models](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f) | [🐳 Docker Hub](https://hub.docker.com/r/neosun/vibevoice-allinone)

</div>

---

## ✨ Features

- 🚀 **Ultra-Low Latency**: ~300ms first audio chunk latency
- 📝 **Streaming Text Input**: Real-time TTS with incremental text processing
- 🎭 **Multi-Speaker Support**: Up to 4 distinct speakers in long-form models
- ⏱️ **Long-Form Generation**: Generate up to 90 minutes of continuous speech
- 🎵 **High Quality**: 24kHz, 16-bit PCM audio output
- 🔌 **WebSocket API**: Real-time streaming interface
- 🐳 **Docker Ready**: One-command deployment with GPU support
- 🌍 **Multi-Language**: English and Chinese support

---

## 🚀 Quick Start

### Method 1: Docker (Recommended)

The easiest way to run VibeVoice is using our all-in-one Docker image:

```bash
# Pull the image
docker pull neosun/vibevoice-allinone:latest

# Run with GPU support
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  neosun/vibevoice-allinone:latest

# Or use Docker Compose
docker-compose -f docker-compose.allinone.yml up -d
```

**Access the service:**
- 🌐 Web Interface: `http://localhost:8765`
- 🔌 WebSocket API: `ws://localhost:8765/stream`
- ⚙️ Config API: `http://localhost:8765/config`

**Requirements:**
- Docker 20.10+
- NVIDIA Docker Runtime (for GPU support)
- NVIDIA GPU with 8GB+ VRAM (or CPU mode)

### Method 2: Direct Installation

#### Prerequisites
- Python 3.9 or higher
- CUDA 11.8+ (for GPU support)
- 8GB+ GPU memory (or CPU mode)

#### Installation Steps

```bash
# Clone the repository
git clone https://github.com/neosun100/VibeVoice.git
cd VibeVoice

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e .
pip install flash-attn --no-build-isolation  # Optional, for faster inference

# Download model (automatic on first run)
python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('microsoft/VibeVoice-Realtime-0.5B', \
    local_dir='./models/VibeVoice-Realtime-0.5B')"
```

#### Run the Service

```bash
# Start WebSocket server
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --port 8765

# Or run with custom settings
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cuda \
  --port 8765 \
  --host 0.0.0.0
```

**Verify Installation:**
```bash
# Check service health
curl http://localhost:8765/config

# Expected output: List of available voices
```

---

## 📖 Usage Examples

### WebSocket API

#### Python Example

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def text_to_speech():
    params = {
        "text": "Hello, this is VibeVoice speaking. I can generate natural speech in real-time.",
        "voice": "en-Carter_man",
        "cfg": "1.5",
        "steps": "5"
    }
    uri = f'ws://localhost:8765/stream?{urlencode(params)}'
    
    audio_chunks = []
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # Audio data (16-bit PCM, 24kHz)
                audio_chunks.append(message)
                print(f"Received audio chunk: {len(message)} bytes")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("Generation complete!")
                    break
    
    # Save audio to file
    import wave
    with wave.open("output.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b''.join(audio_chunks))

asyncio.run(text_to_speech())
```

#### JavaScript Example

```javascript
const ws = new WebSocket('ws://localhost:8765/stream?text=Hello%20World&voice=en-Carter_man');

const audioChunks = [];

ws.onmessage = (event) => {
  if (event.data instanceof Blob) {
    // Audio data
    audioChunks.push(event.data);
    console.log('Received audio chunk');
  } else {
    // JSON message
    const data = JSON.parse(event.data);
    if (data.type === 'done') {
      console.log('Generation complete!');
      playAudio(audioChunks);
    }
  }
};

function playAudio(chunks) {
  const audioBlob = new Blob(chunks, { type: 'audio/wav' });
  const audioUrl = URL.createObjectURL(audioBlob);
  const audio = new Audio(audioUrl);
  audio.play();
}
```

### Available Voices

Query available voices:
```bash
curl http://localhost:8765/config
```

**Response:**
```json
{
  "voices": [
    "en-Carter_man",
    "en-Davis_man",
    "en-Emma_woman",
    "en-Frank_man",
    "en-Grace_woman",
    "en-Mike_man",
    "in-Samuel_man"
  ],
  "default_voice": "en-Carter_man"
}
```

### Command Line Testing

```bash
# Using websocat (install: apt install websocat / brew install websocat)
echo '{"text":"Hello World","voice":"en-Carter_man"}' | \
  websocat "ws://localhost:8765/stream?text=Hello%20World&voice=en-Carter_man" > output.wav

# Using curl + wscat
wscat -c "ws://localhost:8765/stream?text=Hello%20World&voice=en-Carter_man"
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MODEL_PATH` | Path to model directory | `./models/VibeVoice-Realtime-0.5B` |
| `MODEL_DEVICE` | Device to run model on | `cuda` |
| `OPTIMIZE_FOR_SPEED` | Enable speed optimizations | `1` |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDA memory config | `expandable_segments:True` |

### Docker Environment Variables

```bash
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  -e MODEL_DEVICE=cuda \
  -e OPTIMIZE_FOR_SPEED=1 \
  neosun/vibevoice-allinone:latest
```

### WebSocket Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `text` | string | Text to synthesize | Required |
| `voice` | string | Voice preset name | `en-Carter_man` |
| `cfg` | float | Classifier-free guidance scale | `1.5` |
| `steps` | int | Inference steps (1-10) | `5` |

---

## 📁 Project Structure

```
VibeVoice/
├── vibevoice/              # Core library
│   ├── modular/           # Model implementations
│   ├── processor/         # Text and audio processors
│   ├── schedule/          # Diffusion schedulers
│   └── configs/           # Model configurations
├── demo/                  # Demo applications
│   ├── web/              # Web interface
│   ├── voices/           # Voice presets
│   └── vibevoice_realtime_demo.py  # WebSocket server
├── docs/                  # Documentation
├── Dockerfile.allinone    # All-in-one Docker image
├── docker-compose.allinone.yml
└── README.md
```

---

## 🛠️ Tech Stack

- **Deep Learning**: PyTorch, Transformers, Diffusers
- **Audio Processing**: LibROSA, NumPy, SciPy
- **Web Framework**: FastAPI, WebSockets
- **Model Architecture**: Flow-matching diffusion, ConvNeXt blocks
- **Deployment**: Docker, NVIDIA CUDA
- **Model Hub**: Hugging Face

---

## 🔧 Advanced Usage

### CPU Mode

```bash
# Run on CPU (slower but no GPU required)
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cpu \
  --port 8765
```

### Custom Voice Presets

Place your voice prompt files in `demo/voices/streaming_model/`:
```
demo/voices/streaming_model/
├── my-custom-voice.npy
└── another-voice.npy
```

### Integration with LLMs

```python
import asyncio
import websockets

async def stream_llm_to_tts(llm_stream):
    """Stream LLM output directly to TTS"""
    uri = 'ws://localhost:8765/stream?voice=en-Carter_man'
    
    async with websockets.connect(uri) as ws:
        async for token in llm_stream:
            # Send each token as it arrives
            await ws.send(json.dumps({"text": token}))
        
        # Signal end of text
        await ws.send(json.dumps({"text": "", "end": True}))
        
        # Receive audio chunks
        async for message in ws:
            if isinstance(message, bytes):
                yield message  # Audio chunk
```

---

## 📊 Performance Benchmarks

| Metric | Value |
|--------|-------|
| First Audio Latency | ~300ms |
| Real-time Factor (RTF) | 0.05-0.1 (GPU) |
| Audio Quality | 24kHz, 16-bit PCM |
| Model Size | 0.5B parameters |
| GPU Memory | ~4GB (inference) |
| Max Generation Length | ~10 minutes (streaming) |

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Contribution Guidelines:**
- Follow PEP 8 style guide
- Add tests for new features
- Update documentation
- Ensure all tests pass

---

## 📝 Changelog

### Version 0.0.1 (2025-12-07)
- ✨ Initial release with VibeVoice-Realtime-0.5B model
- 🐳 Docker all-in-one image
- 🔌 WebSocket streaming API
- 🌐 Multi-language web interface
- 📚 Comprehensive documentation

### Upcoming Features
- [ ] More voice presets
- [ ] Streaming text input during generation
- [ ] Multi-speaker long-form models
- [ ] Chinese language support
- [ ] Voice cloning capabilities

---

## ⚠️ Risks and Limitations

- **Language Support**: Currently optimized for English; Chinese support is experimental
- **Deepfake Risks**: This technology can be misused for creating deepfakes. Use responsibly and ethically
- **Research Purpose**: This project is intended for research and educational purposes
- **Voice Customization**: Voice prompts are embedded; custom voice cloning requires additional setup
- **Single Speaker**: Real-time model supports only one speaker at a time

For detailed risk assessment, see the [Technical Report](https://arxiv.org/pdf/2508.19205).

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📚 Citation

If you use VibeVoice in your research, please cite:

```bibtex
@article{vibevoice2025,
  title={VibeVoice: Expressive Long-Form Multi-Speaker Text-to-Speech},
  author={VibeVoice Team},
  journal={arXiv preprint arXiv:2508.19205},
  year={2025}
}
```

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/VibeVoice&type=Date)](https://star-history.com/#neosun100/VibeVoice)

---

## 📱 Follow Us

<div align="center">

![WeChat Official Account](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

**Scan to follow our WeChat Official Account**

</div>

---

## 🙏 Acknowledgments

- Original VibeVoice research by Microsoft Research
- Hugging Face for model hosting
- Open-source community for contributions

---

<div align="center">

**Made with ❤️ by the VibeVoice Community**

[Report Bug](https://github.com/neosun100/VibeVoice/issues) · [Request Feature](https://github.com/neosun100/VibeVoice/issues) · [Documentation](https://github.com/neosun100/VibeVoice/tree/main/docs)

</div>
