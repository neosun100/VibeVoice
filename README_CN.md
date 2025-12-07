<div align="center">

# 🎙️ VibeVoice

### 开源实时文本转语音系统（支持流式输入）

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://hub.docker.com/r/neosun/vibevoice-allinone)
[![HuggingFace](https://img.shields.io/badge/🤗-Models-yellow)](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f)

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="400">
</picture>

**VibeVoice** 是由微软研究院开发的前沿框架，用于从文本生成**富有表现力**、**长篇**、**多说话人**的对话音频。

[🌐 项目主页](https://microsoft.github.io/VibeVoice) | [📄 技术报告](https://arxiv.org/pdf/2508.19205) | [🤗 模型](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f) | [🐳 Docker Hub](https://hub.docker.com/r/neosun/vibevoice-allinone)

</div>

---

## ✨ 功能特性

- 🚀 **超低延迟**：首个音频块延迟约 300 毫秒
- 📝 **流式文本输入**：支持增量文本处理的实时 TTS
- 🎭 **多说话人支持**：长篇模型支持最多 4 个不同说话人
- ⏱️ **长篇生成**：生成长达 90 分钟的连续语音
- 🎵 **高质量音频**：24kHz、16-bit PCM 音频输出
- 🔌 **WebSocket API**：实时流式接口
- 🐳 **Docker 就绪**：一键部署，支持 GPU
- 🌍 **多语言**：支持英语和中文

---

## 🚀 快速开始

### 方式一：Docker（推荐）

使用我们的一体化 Docker 镜像是运行 VibeVoice 最简单的方式：

```bash
# 拉取镜像
docker pull neosun/vibevoice-allinone:latest

# 使用 GPU 运行
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  neosun/vibevoice-allinone:latest

# 或使用 Docker Compose
docker-compose -f docker-compose.allinone.yml up -d
```

**访问服务：**
- 🌐 Web 界面：`http://localhost:8765`
- 🔌 WebSocket API：`ws://localhost:8765/stream`
- ⚙️ 配置 API：`http://localhost:8765/config`

**环境要求：**
- Docker 20.10+
- NVIDIA Docker Runtime（GPU 支持）
- NVIDIA GPU 8GB+ 显存（或 CPU 模式）

### 方式二：直接安装

#### 前置条件
- Python 3.9 或更高版本
- CUDA 11.8+（GPU 支持）
- 8GB+ GPU 显存（或 CPU 模式）

#### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/neosun100/VibeVoice.git
cd VibeVoice

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -e .
pip install flash-attn --no-build-isolation  # 可选，加速推理

# 下载模型（首次运行时自动下载）
python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('microsoft/VibeVoice-Realtime-0.5B', \
    local_dir='./models/VibeVoice-Realtime-0.5B')"
```

#### 运行服务

```bash
# 启动 WebSocket 服务器
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --port 8765

# 或使用自定义设置运行
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cuda \
  --port 8765 \
  --host 0.0.0.0
```

**验证安装：**
```bash
# 检查服务健康状态
curl http://localhost:8765/config

# 预期输出：可用语音列表
```

---

## 📖 使用示例

### WebSocket API

#### Python 示例

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def text_to_speech():
    params = {
        "text": "你好，我是 VibeVoice。我可以实时生成自然的语音。",
        "voice": "en-Carter_man",
        "cfg": "1.5",
        "steps": "5"
    }
    uri = f'ws://localhost:8765/stream?{urlencode(params)}'
    
    audio_chunks = []
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # 音频数据（16-bit PCM, 24kHz）
                audio_chunks.append(message)
                print(f"收到音频块：{len(message)} 字节")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("生成完成！")
                    break
    
    # 保存音频文件
    import wave
    with wave.open("output.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b''.join(audio_chunks))

asyncio.run(text_to_speech())
```

#### JavaScript 示例

```javascript
const ws = new WebSocket('ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man');

const audioChunks = [];

ws.onmessage = (event) => {
  if (event.data instanceof Blob) {
    // 音频数据
    audioChunks.push(event.data);
    console.log('收到音频块');
  } else {
    // JSON 消息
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

### 可用语音

查询可用语音：
```bash
curl http://localhost:8765/config
```

**响应：**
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

### 命令行测试

```bash
# 使用 websocat（安装：apt install websocat / brew install websocat）
echo '{"text":"你好世界","voice":"en-Carter_man"}' | \
  websocat "ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man" > output.wav

# 使用 curl + wscat
wscat -c "ws://localhost:8765/stream?text=你好世界&voice=en-Carter_man"
```

---

## ⚙️ 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `MODEL_PATH` | 模型目录路径 | `./models/VibeVoice-Realtime-0.5B` |
| `MODEL_DEVICE` | 运行设备 | `cuda` |
| `OPTIMIZE_FOR_SPEED` | 启用速度优化 | `1` |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDA 内存配置 | `expandable_segments:True` |

### Docker 环境变量

```bash
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  -e MODEL_DEVICE=cuda \
  -e OPTIMIZE_FOR_SPEED=1 \
  neosun/vibevoice-allinone:latest
```

### WebSocket 参数

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| `text` | string | 要合成的文本 | 必需 |
| `voice` | string | 语音预设名称 | `en-Carter_man` |
| `cfg` | float | 分类器自由引导比例 | `1.5` |
| `steps` | int | 推理步数（1-10） | `5` |

---

## 📁 项目结构

```
VibeVoice/
├── vibevoice/              # 核心库
│   ├── modular/           # 模型实现
│   ├── processor/         # 文本和音频处理器
│   ├── schedule/          # 扩散调度器
│   └── configs/           # 模型配置
├── demo/                  # 演示应用
│   ├── web/              # Web 界面
│   ├── voices/           # 语音预设
│   └── vibevoice_realtime_demo.py  # WebSocket 服务器
├── docs/                  # 文档
├── Dockerfile.allinone    # 一体化 Docker 镜像
├── docker-compose.allinone.yml
└── README.md
```

---

## 🛠️ 技术栈

- **深度学习**：PyTorch、Transformers、Diffusers
- **音频处理**：LibROSA、NumPy、SciPy
- **Web 框架**：FastAPI、WebSockets
- **模型架构**：流匹配扩散、ConvNeXt 块
- **部署**：Docker、NVIDIA CUDA
- **模型中心**：Hugging Face

---

## 🔧 高级用法

### CPU 模式

```bash
# 在 CPU 上运行（较慢但不需要 GPU）
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cpu \
  --port 8765
```

### 自定义语音预设

将语音提示文件放在 `demo/voices/streaming_model/` 目录：
```
demo/voices/streaming_model/
├── my-custom-voice.npy
└── another-voice.npy
```

### 与大语言模型集成

```python
import asyncio
import websockets

async def stream_llm_to_tts(llm_stream):
    """将 LLM 输出直接流式传输到 TTS"""
    uri = 'ws://localhost:8765/stream?voice=en-Carter_man'
    
    async with websockets.connect(uri) as ws:
        async for token in llm_stream:
            # 发送每个到达的 token
            await ws.send(json.dumps({"text": token}))
        
        # 发送结束信号
        await ws.send(json.dumps({"text": "", "end": True}))
        
        # 接收音频块
        async for message in ws:
            if isinstance(message, bytes):
                yield message  # 音频块
```

---

## 📊 性能基准

| 指标 | 值 |
|------|-----|
| 首个音频延迟 | ~300ms |
| 实时因子（RTF） | 0.05-0.1（GPU） |
| 音频质量 | 24kHz、16-bit PCM |
| 模型大小 | 5 亿参数 |
| GPU 内存 | ~4GB（推理） |
| 最大生成长度 | ~10 分钟（流式） |

---

## 🤝 贡献指南

我们欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支（`git checkout -b feature/amazing-feature`）
3. 提交更改（`git commit -m '添加某个功能'`）
4. 推送到分支（`git push origin feature/amazing-feature`）
5. 开启 Pull Request

**贡献准则：**
- 遵循 PEP 8 代码风格
- 为新功能添加测试
- 更新文档
- 确保所有测试通过

---

## 📝 更新日志

### 版本 0.0.1（2025-12-07）
- ✨ 首次发布 VibeVoice-Realtime-0.5B 模型
- 🐳 Docker 一体化镜像
- 🔌 WebSocket 流式 API
- 🌐 多语言 Web 界面
- 📚 完整文档

### 即将推出的功能
- [ ] 更多语音预设
- [ ] 生成过程中的流式文本输入
- [ ] 多说话人长篇模型
- [ ] 中文语言支持
- [ ] 语音克隆功能

---

## ⚠️ 风险与限制

- **语言支持**：目前针对英语优化；中文支持为实验性
- **深度伪造风险**：该技术可能被滥用于创建深度伪造内容。请负责任和道德地使用
- **研究目的**：本项目旨在用于研究和教育目的
- **语音定制**：语音提示已嵌入；自定义语音克隆需要额外设置
- **单说话人**：实时模型一次仅支持一个说话人

详细风险评估请参阅[技术报告](https://arxiv.org/pdf/2508.19205)。

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

---

## 📚 引用

如果您在研究中使用 VibeVoice，请引用：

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

## 📱 关注我们

<div align="center">

![微信公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

**扫码关注我们的微信公众号**

</div>

---

## 🙏 致谢

- 微软研究院的 VibeVoice 原始研究
- Hugging Face 提供模型托管
- 开源社区的贡献

---

<div align="center">

**由 VibeVoice 社区用 ❤️ 制作**

[报告 Bug](https://github.com/neosun100/VibeVoice/issues) · [请求功能](https://github.com/neosun100/VibeVoice/issues) · [文档](https://github.com/neosun100/VibeVoice/tree/main/docs)

</div>
