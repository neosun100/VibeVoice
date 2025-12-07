<div align="center">

# 🎙️ VibeVoice

### 開源即時文字轉語音系統（支援串流輸入）

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://hub.docker.com/r/neosun/vibevoice-allinone)
[![HuggingFace](https://img.shields.io/badge/🤗-Models-yellow)](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f)

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="400">
</picture>

**VibeVoice** 是由微軟研究院開發的前沿框架，用於從文字生成**富有表現力**、**長篇**、**多說話人**的對話音訊。

[🌐 專案主頁](https://microsoft.github.io/VibeVoice) | [📄 技術報告](https://arxiv.org/pdf/2508.19205) | [🤗 模型](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f) | [🐳 Docker Hub](https://hub.docker.com/r/neosun/vibevoice-allinone)

</div>

---

## ✨ 功能特性

- 🚀 **超低延遲**：首個音訊塊延遲約 300 毫秒
- 📝 **串流文字輸入**：支援增量文字處理的即時 TTS
- 🎭 **多說話人支援**：長篇模型支援最多 4 個不同說話人
- ⏱️ **長篇生成**：生成長達 90 分鐘的連續語音
- 🎵 **高品質音訊**：24kHz、16-bit PCM 音訊輸出
- 🔌 **WebSocket API**：即時串流介面
- 🐳 **Docker 就緒**：一鍵部署，支援 GPU
- 🌍 **多語言**：支援英語和中文

---

## 🚀 快速開始

### 方式一：Docker（推薦）

使用我們的一體化 Docker 映像是執行 VibeVoice 最簡單的方式：

```bash
# 拉取映像
docker pull neosun/vibevoice-allinone:latest

# 使用 GPU 執行
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  neosun/vibevoice-allinone:latest

# 或使用 Docker Compose
docker-compose -f docker-compose.allinone.yml up -d
```

**存取服務：**
- 🌐 Web 介面：`http://localhost:8765`
- 🔌 WebSocket API：`ws://localhost:8765/stream`
- ⚙️ 設定 API：`http://localhost:8765/config`

**環境需求：**
- Docker 20.10+
- NVIDIA Docker Runtime（GPU 支援）
- NVIDIA GPU 8GB+ 顯示記憶體（或 CPU 模式）

### 方式二：直接安裝

#### 前置條件
- Python 3.9 或更高版本
- CUDA 11.8+（GPU 支援）
- 8GB+ GPU 顯示記憶體（或 CPU 模式）

#### 安裝步驟

```bash
# 複製儲存庫
git clone https://github.com/neosun100/VibeVoice.git
cd VibeVoice

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝相依套件
pip install -e .
pip install flash-attn --no-build-isolation  # 可選，加速推理

# 下載模型（首次執行時自動下載）
python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('microsoft/VibeVoice-Realtime-0.5B', \
    local_dir='./models/VibeVoice-Realtime-0.5B')"
```

#### 執行服務

```bash
# 啟動 WebSocket 伺服器
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --port 8765

# 或使用自訂設定執行
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cuda \
  --port 8765 \
  --host 0.0.0.0
```

**驗證安裝：**
```bash
# 檢查服務健康狀態
curl http://localhost:8765/config

# 預期輸出：可用語音清單
```

---

## 📖 使用範例

### WebSocket API

#### Python 範例

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def text_to_speech():
    params = {
        "text": "你好，我是 VibeVoice。我可以即時生成自然的語音。",
        "voice": "en-Carter_man",
        "cfg": "1.5",
        "steps": "5"
    }
    uri = f'ws://localhost:8765/stream?{urlencode(params)}'
    
    audio_chunks = []
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # 音訊資料（16-bit PCM, 24kHz）
                audio_chunks.append(message)
                print(f"收到音訊塊：{len(message)} 位元組")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("生成完成！")
                    break
    
    # 儲存音訊檔案
    import wave
    with wave.open("output.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b''.join(audio_chunks))

asyncio.run(text_to_speech())
```

#### JavaScript 範例

```javascript
const ws = new WebSocket('ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man');

const audioChunks = [];

ws.onmessage = (event) => {
  if (event.data instanceof Blob) {
    // 音訊資料
    audioChunks.push(event.data);
    console.log('收到音訊塊');
  } else {
    // JSON 訊息
    const data = JSON.parse(event.data);
    if (data.type === 'done') {
      console.log('生成完成！');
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

### 可用語音

查詢可用語音：
```bash
curl http://localhost:8765/config
```

**回應：**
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

### 命令列測試

```bash
# 使用 websocat（安裝：apt install websocat / brew install websocat）
echo '{"text":"你好世界","voice":"en-Carter_man"}' | \
  websocat "ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man" > output.wav

# 使用 curl + wscat
wscat -c "ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man"
```

---

## ⚙️ 設定說明

### 環境變數

| 變數 | 說明 | 預設值 |
|------|------|--------|
| `MODEL_PATH` | 模型目錄路徑 | `./models/VibeVoice-Realtime-0.5B` |
| `MODEL_DEVICE` | 執行裝置 | `cuda` |
| `OPTIMIZE_FOR_SPEED` | 啟用速度最佳化 | `1` |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDA 記憶體設定 | `expandable_segments:True` |

### Docker 環境變數

```bash
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  -e MODEL_DEVICE=cuda \
  -e OPTIMIZE_FOR_SPEED=1 \
  neosun/vibevoice-allinone:latest
```

### WebSocket 參數

| 參數 | 類型 | 說明 | 預設值 |
|------|------|------|--------|
| `text` | string | 要合成的文字 | 必需 |
| `voice` | string | 語音預設名稱 | `en-Carter_man` |
| `cfg` | float | 分類器自由引導比例 | `1.5` |
| `steps` | int | 推理步數（1-10） | `5` |

---

## 📁 專案結構

```
VibeVoice/
├── vibevoice/              # 核心函式庫
│   ├── modular/           # 模型實作
│   ├── processor/         # 文字和音訊處理器
│   ├── schedule/          # 擴散排程器
│   └── configs/           # 模型設定
├── demo/                  # 示範應用
│   ├── web/              # Web 介面
│   ├── voices/           # 語音預設
│   └── vibevoice_realtime_demo.py  # WebSocket 伺服器
├── docs/                  # 文件
├── Dockerfile.allinone    # 一體化 Docker 映像
├── docker-compose.allinone.yml
└── README.md
```

---

## 🛠️ 技術堆疊

- **深度學習**：PyTorch、Transformers、Diffusers
- **音訊處理**：LibROSA、NumPy、SciPy
- **Web 框架**：FastAPI、WebSockets
- **模型架構**：流匹配擴散、ConvNeXt 區塊
- **部署**：Docker、NVIDIA CUDA
- **模型中心**：Hugging Face

---

## 🔧 進階用法

### CPU 模式

```bash
# 在 CPU 上執行（較慢但不需要 GPU）
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cpu \
  --port 8765
```

### 自訂語音預設

將語音提示檔案放在 `demo/voices/streaming_model/` 目錄：
```
demo/voices/streaming_model/
├── my-custom-voice.npy
└── another-voice.npy
```

### 與大型語言模型整合

```python
import asyncio
import websockets

async def stream_llm_to_tts(llm_stream):
    """將 LLM 輸出直接串流傳輸到 TTS"""
    uri = 'ws://localhost:8765/stream?voice=en-Carter_man'
    
    async with websockets.connect(uri) as ws:
        async for token in llm_stream:
            # 傳送每個到達的 token
            await ws.send(json.dumps({"text": token}))
        
        # 傳送結束訊號
        await ws.send(json.dumps({"text": "", "end": True}))
        
        # 接收音訊塊
        async for message in ws:
            if isinstance(message, bytes):
                yield message  # 音訊塊
```

---

## 📊 效能基準

| 指標 | 值 |
|------|-----|
| 首個音訊延遲 | ~300ms |
| 即時因子（RTF） | 0.05-0.1（GPU） |
| 音訊品質 | 24kHz、16-bit PCM |
| 模型大小 | 5 億參數 |
| GPU 記憶體 | ~4GB（推理） |
| 最大生成長度 | ~10 分鐘（串流） |

---

## 🤝 貢獻指南

我們歡迎貢獻！請遵循以下步驟：

1. Fork 本儲存庫
2. 建立特性分支（`git checkout -b feature/amazing-feature`）
3. 提交變更（`git commit -m '新增某個功能'`）
4. 推送到分支（`git push origin feature/amazing-feature`）
5. 開啟 Pull Request

**貢獻準則：**
- 遵循 PEP 8 程式碼風格
- 為新功能新增測試
- 更新文件
- 確保所有測試通過

---

## 📝 更新日誌

### 版本 0.0.1（2025-12-07）
- ✨ 首次發布 VibeVoice-Realtime-0.5B 模型
- 🐳 Docker 一體化映像
- 🔌 WebSocket 串流 API
- 🌐 多語言 Web 介面
- 📚 完整文件

### 即將推出的功能
- [ ] 更多語音預設
- [ ] 生成過程中的串流文字輸入
- [ ] 多說話人長篇模型
- [ ] 中文語言支援
- [ ] 語音複製功能

---

## ⚠️ 風險與限制

- **語言支援**：目前針對英語最佳化；中文支援為實驗性
- **深度偽造風險**：該技術可能被濫用於建立深度偽造內容。請負責任和道德地使用
- **研究目的**：本專案旨在用於研究和教育目的
- **語音客製化**：語音提示已嵌入；自訂語音複製需要額外設定
- **單說話人**：即時模型一次僅支援一個說話人

詳細風險評估請參閱[技術報告](https://arxiv.org/pdf/2508.19205)。

---

## 📄 授權

本專案採用 MIT 授權 - 詳見 [LICENSE](LICENSE) 檔案。

---

## 📚 引用

如果您在研究中使用 VibeVoice，請引用：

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

## 📱 關注我們

<div align="center">

![微信公眾號](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

**掃碼關注我們的微信公眾號**

</div>

---

## 🙏 致謝

- 微軟研究院的 VibeVoice 原始研究
- Hugging Face 提供模型託管
- 開源社群的貢獻

---

<div align="center">

**由 VibeVoice 社群用 ❤️ 製作**

[回報 Bug](https://github.com/neosun100/VibeVoice/issues) · [請求功能](https://github.com/neosun100/VibeVoice/issues) · [文件](https://github.com/neosun100/VibeVoice/tree/main/docs)

</div>
