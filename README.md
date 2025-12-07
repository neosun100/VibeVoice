<div align="center">

## 🎙️ VibeVoice: Open-Source Frontier Voice AI

[![English](https://img.shields.io/badge/Language-English-blue)](#english) [![中文](https://img.shields.io/badge/语言-中文-red)](#中文) [![日本語](https://img.shields.io/badge/言語-日本語-green)](#日本語) [![한국어](https://img.shields.io/badge/언어-한국어-orange)](#한국어)

[![Project Page](https://img.shields.io/badge/Project-Page-blue?logo=microsoft)](https://microsoft.github.io/VibeVoice)
[![Hugging Face](https://img.shields.io/badge/HuggingFace-Collection-orange?logo=huggingface)](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f)
[![Technical Report](https://img.shields.io/badge/Technical-Report-red?logo=adobeacrobatreader)](https://arxiv.org/pdf/2508.19205)
[![Docker Hub](https://img.shields.io/badge/Docker-Hub-blue?logo=docker)](https://hub.docker.com/r/neosun/vibevoice-allinone)

</div>

---

# English

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="300">
</picture>
</div>

## 🚀 Quick Start with Docker (Recommended)

The easiest way to run VibeVoice is using our all-in-one Docker image:

```bash
# Pull the image
docker pull neosun/vibevoice-allinone:latest

# Run with GPU support (all IPs accessible)
docker run -d --name vibevoice --gpus all -p 0.0.0.0:8765:8765 neosun/vibevoice-allinone:latest
```

**Access the service:**
- Web Interface: `http://your-server-ip:8765`
- WebSocket API: `ws://your-server-ip:8765/stream`
- Config API: `http://your-server-ip:8765/config`

**Requirements:**
- NVIDIA GPU with CUDA support
- Docker with NVIDIA Container Toolkit
- At least 8GB GPU memory

**What's included:**
- VibeVoice-Realtime-0.5B model (pre-downloaded)
- All dependencies and optimizations
- 7 voice presets
- WebSocket server for real-time TTS

## 📡 API Usage

### WebSocket API

Connect to `ws://your-server-ip:8765/stream` with query parameters:

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def test_tts():
    params = {
        "text": "Hello, this is VibeVoice speaking.",
        "voice": "en-Carter_man",  # Available voices: see /config
        "cfg": "1.5",              # Classifier-free guidance scale
        "steps": "5"               # Inference steps
    }
    uri = f'ws://your-server-ip:8765/stream?{urlencode(params)}'
    
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # Audio data (16-bit PCM, 24kHz)
                print(f"Received audio chunk: {len(message)} bytes")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("Generation complete!")
                    break

asyncio.run(test_tts())
```

### Available Voices

Query available voices:
```bash
curl http://your-server-ip:8765/config
```

Response:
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

### Testing with curl + websocat

```bash
# Install websocat
# Ubuntu/Debian: apt install websocat
# macOS: brew install websocat

# Test WebSocket connection
echo '{"text":"Hello World","voice":"en-Carter_man"}' | \
  websocat "ws://your-server-ip:8765/stream?text=Hello%20World&voice=en-Carter_man"
```

## 📰 News

**2025-12-07:** 🐳 Released all-in-one Docker image on Docker Hub for easy deployment.

**2025-12-03:** 📣 Open-sourced [VibeVoice‑Realtime‑0.5B](docs/vibevoice-realtime-0.5b.md), a real‑time text‑to‑speech model supporting streaming text input and robust long-form speech generation.

## Overview

VibeVoice is a novel framework for generating **expressive**, **long-form**, **multi-speaker** conversational audio from text.

**Model variants:**
- **Long-form multi-speaker model**: Up to 90 minutes with 4 distinct speakers
- **[Realtime streaming TTS](docs/vibevoice-realtime-0.5b.md)**: ~300ms first audio latency, streaming text input

For more details, see the [Project Page](https://microsoft.github.io/VibeVoice) and [Technical Report](https://arxiv.org/pdf/2508.19205).

## Risks and Limitations

- English and Chinese only
- Potential for deepfakes - use responsibly
- Research purposes only
- See full details in [Technical Report](https://arxiv.org/pdf/2508.19205)

---

# 中文

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="300">
</picture>
</div>

## 🚀 Docker 快速启动（推荐）

使用我们的一体化 Docker 镜像是最简单的运行方式：

```bash
# 拉取镜像
docker pull neosun/vibevoice-allinone:latest

# 运行服务（支持所有 IP 访问）
docker run -d --name vibevoice --gpus all -p 0.0.0.0:8765:8765 neosun/vibevoice-allinone:latest
```

**访问服务：**
- Web 界面：`http://你的服务器IP:8765`
- WebSocket API：`ws://你的服务器IP:8765/stream`
- 配置 API：`http://你的服务器IP:8765/config`

**系统要求：**
- 支持 CUDA 的 NVIDIA GPU
- 安装了 NVIDIA Container Toolkit 的 Docker
- 至少 8GB 显存

**包含内容：**
- VibeVoice-Realtime-0.5B 模型（已预下载）
- 所有依赖和优化
- 7 种语音预设
- 实时 TTS 的 WebSocket 服务器

## 📡 API 使用方法

### WebSocket API

连接到 `ws://你的服务器IP:8765/stream`，使用查询参数：

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def test_tts():
    params = {
        "text": "你好，我是 VibeVoice。",
        "voice": "en-Carter_man",  # 可用语音：查看 /config
        "cfg": "1.5",              # 分类器自由引导比例
        "steps": "5"               # 推理步数
    }
    uri = f'ws://你的服务器IP:8765/stream?{urlencode(params)}'
    
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # 音频数据（16位 PCM，24kHz）
                print(f"收到音频块：{len(message)} 字节")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("生成完成！")
                    break

asyncio.run(test_tts())
```

### 可用语音

查询可用语音：
```bash
curl http://你的服务器IP:8765/config
```

### 使用 curl + websocat 测试

```bash
# 安装 websocat
# Ubuntu/Debian: apt install websocat
# macOS: brew install websocat

# 测试 WebSocket 连接
echo '{"text":"你好世界","voice":"en-Carter_man"}' | \
  websocat "ws://你的服务器IP:8765/stream?text=你好世界&voice=en-Carter_man"
```

## 📰 新闻

**2025-12-07：** 🐳 在 Docker Hub 发布一体化 Docker 镜像，便于部署。

**2025-12-03：** 📣 开源 [VibeVoice‑Realtime‑0.5B](docs/vibevoice-realtime-0.5b.md)，支持流式文本输入和长文本语音生成的实时文本转语音模型。

## 概述

VibeVoice 是一个用于从文本生成**富有表现力**、**长篇**、**多说话人**对话音频的新型框架。

**模型变体：**
- **长篇多说话人模型**：最长 90 分钟，支持 4 个不同说话人
- **[实时流式 TTS](docs/vibevoice-realtime-0.5b.md)**：首个音频延迟约 300ms，支持流式文本输入

更多详情请参见[项目页面](https://microsoft.github.io/VibeVoice)和[技术报告](https://arxiv.org/pdf/2508.19205)。

## 风险和限制

- 仅支持英语和中文
- 可能被用于深度伪造 - 请负责任使用
- 仅用于研究目的
- 详见[技术报告](https://arxiv.org/pdf/2508.19205)

---

# 日本語

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="300">
</picture>
</div>

## 🚀 Docker クイックスタート（推奨）

オールインワン Docker イメージを使用するのが最も簡単な方法です：

```bash
# イメージをプル
docker pull neosun/vibevoice-allinone:latest

# サービスを実行（すべての IP からアクセス可能）
docker run -d --name vibevoice --gpus all -p 0.0.0.0:8765:8765 neosun/vibevoice-allinone:latest
```

**サービスへのアクセス：**
- Web インターフェース：`http://サーバーIP:8765`
- WebSocket API：`ws://サーバーIP:8765/stream`
- 設定 API：`http://サーバーIP:8765/config`

**必要要件：**
- CUDA 対応の NVIDIA GPU
- NVIDIA Container Toolkit がインストールされた Docker
- 最低 8GB の GPU メモリ

**含まれるもの：**
- VibeVoice-Realtime-0.5B モデル（事前ダウンロード済み）
- すべての依存関係と最適化
- 7 つの音声プリセット
- リアルタイム TTS 用 WebSocket サーバー

## 📡 API の使用方法

### WebSocket API

`ws://サーバーIP:8765/stream` に接続し、クエリパラメータを使用：

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def test_tts():
    params = {
        "text": "こんにちは、VibeVoice です。",
        "voice": "en-Carter_man",  # 利用可能な音声：/config を参照
        "cfg": "1.5",              # 分類器フリーガイダンススケール
        "steps": "5"               # 推論ステップ数
    }
    uri = f'ws://サーバーIP:8765/stream?{urlencode(params)}'
    
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # オーディオデータ（16ビット PCM、24kHz）
                print(f"オーディオチャンクを受信：{len(message)} バイト")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("生成完了！")
                    break

asyncio.run(test_tts())
```

### 利用可能な音声

利用可能な音声を照会：
```bash
curl http://サーバーIP:8765/config
```

## 📰 ニュース

**2025-12-07：** 🐳 簡単なデプロイのため、Docker Hub にオールインワン Docker イメージをリリース。

**2025-12-03：** 📣 ストリーミングテキスト入力と長文音声生成をサポートするリアルタイムテキスト読み上げモデル [VibeVoice‑Realtime‑0.5B](docs/vibevoice-realtime-0.5b.md) をオープンソース化。

## 概要

VibeVoice は、テキストから**表現豊かな**、**長編**、**複数話者**の会話音声を生成する新しいフレームワークです。

詳細は[プロジェクトページ](https://microsoft.github.io/VibeVoice)と[技術レポート](https://arxiv.org/pdf/2508.19205)をご覧ください。

---

# 한국어

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="300">
</picture>
</div>

## 🚀 Docker 빠른 시작 (권장)

올인원 Docker 이미지를 사용하는 것이 가장 쉬운 방법입니다:

```bash
# 이미지 가져오기
docker pull neosun/vibevoice-allinone:latest

# 서비스 실행 (모든 IP에서 접근 가능)
docker run -d --name vibevoice --gpus all -p 0.0.0.0:8765:8765 neosun/vibevoice-allinone:latest
```

**서비스 접근:**
- 웹 인터페이스: `http://서버IP:8765`
- WebSocket API: `ws://서버IP:8765/stream`
- 설정 API: `http://서버IP:8765/config`

**요구 사항:**
- CUDA 지원 NVIDIA GPU
- NVIDIA Container Toolkit이 설치된 Docker
- 최소 8GB GPU 메모리

**포함 내용:**
- VibeVoice-Realtime-0.5B 모델 (사전 다운로드됨)
- 모든 종속성 및 최적화
- 7개의 음성 프리셋
- 실시간 TTS용 WebSocket 서버

## 📡 API 사용 방법

### WebSocket API

`ws://서버IP:8765/stream`에 연결하고 쿼리 매개변수 사용:

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def test_tts():
    params = {
        "text": "안녕하세요, VibeVoice입니다.",
        "voice": "en-Carter_man",  # 사용 가능한 음성: /config 참조
        "cfg": "1.5",              # 분류기 자유 가이던스 스케일
        "steps": "5"               # 추론 단계
    }
    uri = f'ws://서버IP:8765/stream?{urlencode(params)}'
    
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # 오디오 데이터 (16비트 PCM, 24kHz)
                print(f"오디오 청크 수신: {len(message)} 바이트")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("생성 완료!")
                    break

asyncio.run(test_tts())
```

### 사용 가능한 음성

사용 가능한 음성 조회:
```bash
curl http://서버IP:8765/config
```

## 📰 뉴스

**2025-12-07:** 🐳 쉬운 배포를 위해 Docker Hub에 올인원 Docker 이미지 출시.

**2025-12-03:** 📣 스트리밍 텍스트 입력과 긴 형식의 음성 생성을 지원하는 실시간 텍스트 음성 변환 모델 [VibeVoice‑Realtime‑0.5B](docs/vibevoice-realtime-0.5b.md) 오픈소스 공개.

## 개요

VibeVoice는 텍스트에서 **표현력 있는**, **긴 형식의**, **다중 화자** 대화 오디오를 생성하는 새로운 프레임워크입니다.

자세한 내용은 [프로젝트 페이지](https://microsoft.github.io/VibeVoice) 및 [기술 보고서](https://arxiv.org/pdf/2508.19205)를 참조하세요.

---

<div align="center">

**License:** MIT | **Citation:** See [Technical Report](https://arxiv.org/pdf/2508.19205)

</div>
