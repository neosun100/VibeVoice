FROM nvcr.io/nvidia/pytorch:24.07-py3

WORKDIR /app

COPY . /app/

RUN pip install --no-cache-dir -e . && \
    pip install --no-cache-dir flash-attn --no-build-isolation

RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('microsoft/VibeVoice-Realtime-0.5B', local_dir='/app/models/VibeVoice-Realtime-0.5B')"

# Enable APEX FusedRMSNorm for GPU optimization
ENV OPTIMIZE_FOR_SPEED=1

EXPOSE 8765

CMD ["python", "demo/vibevoice_realtime_demo.py", "--model_path", "/app/models/VibeVoice-Realtime-0.5B", "--port", "8765"]
