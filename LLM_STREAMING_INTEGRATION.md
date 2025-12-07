# LLM 流式输出 + VibeVoice TTS 集成指南

## 核心原理

VibeVoice Realtime TTS 支持**流式文本输入**和**流式音频输出**，这与大语言模型（LLM）的流式文本生成完美匹配：

```
LLM 流式输出 → 实时传输到 TTS → 边生成边播放音频
   (文本流)         (WebSocket)        (音频流)
```

## 工作流程

1. **LLM 生成文本**：逐字或逐句生成文本（如 OpenAI、Claude、本地 LLM）
2. **实时传输**：通过 WebSocket 将文本片段发送到 VibeVoice
3. **TTS 转换**：VibeVoice 实时将文本转为音频流
4. **播放音频**：客户端接收 PCM16 音频数据并播放

## 方案一：Python 客户端（推荐用于后端集成）

### 完整示例代码

```python
import asyncio
import websockets
import json
from openai import AsyncOpenAI
import pyaudio
import numpy as np

# VibeVoice 配置
VIBEVOICE_WS_URL = "wss://vibe-voice.aws.xin/stream"
VIBEVOICE_AUTH = ("your_username", "your_password")  # HTTP Basic Auth

# 音频配置
SAMPLE_RATE = 24000
CHANNELS = 1
CHUNK_SIZE = 4096

class LLMToTTSStreamer:
    def __init__(self):
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.ws = None
        
    async def connect_tts(self, voice="en-Carter_man", cfg_scale=1.5):
        """连接到 VibeVoice WebSocket"""
        # 构建 WebSocket URL（带认证）
        auth_str = f"{VIBEVOICE_AUTH[0]}:{VIBEVOICE_AUTH[1]}"
        import base64
        auth_header = base64.b64encode(auth_str.encode()).decode()
        
        url = f"{VIBEVOICE_WS_URL}?voice={voice}&cfg={cfg_scale}"
        
        self.ws = await websockets.connect(
            url,
            extra_headers={"Authorization": f"Basic {auth_header}"}
        )
        print("✓ 已连接到 VibeVoice TTS")
        
    def start_audio_playback(self):
        """启动音频播放流"""
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=CHANNELS,
            rate=SAMPLE_RATE,
            output=True,
            frames_per_buffer=CHUNK_SIZE
        )
        print("✓ 音频播放已启动")
        
    async def play_audio_stream(self):
        """接收并播放 TTS 音频流"""
        try:
            async for message in self.ws:
                if isinstance(message, bytes):
                    # PCM16 音频数据
                    self.stream.write(message)
                elif isinstance(message, str):
                    # 日志消息
                    log = json.loads(message)
                    if log.get("type") == "log":
                        event = log.get("event")
                        if event == "backend_first_chunk_sent":
                            print("🔊 开始播放音频...")
                        elif event == "backend_stream_complete":
                            print("✓ 音频播放完成")
        except websockets.exceptions.ConnectionClosed:
            print("✓ TTS 连接已关闭")
            
    async def stream_llm_to_tts(self, llm_client, prompt, model="gpt-4"):
        """核心方法：LLM 流式输出 → TTS 流式转换"""
        
        # 1. 连接 TTS
        await self.connect_tts()
        
        # 2. 启动音频播放
        self.start_audio_playback()
        
        # 3. 启动音频接收任务
        audio_task = asyncio.create_task(self.play_audio_stream())
        
        # 4. 流式获取 LLM 输出
        print("🤖 LLM 开始生成...")
        full_text = ""
        sentence_buffer = ""
        
        stream = await llm_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                full_text += text
                sentence_buffer += text
                
                # 按句子分割（遇到句号、问号、感叹号）
                if any(p in text for p in ['.', '!', '?', '。', '！', '？', '\n']):
                    if sentence_buffer.strip():
                        print(f"📤 发送: {sentence_buffer.strip()}")
                        # 发送到 TTS
                        await self.ws.send(sentence_buffer.strip())
                        sentence_buffer = ""
        
        # 发送剩余文本
        if sentence_buffer.strip():
            print(f"📤 发送: {sentence_buffer.strip()}")
            await self.ws.send(sentence_buffer.strip())
        
        # 5. 关闭 WebSocket（触发 TTS 完成）
        await self.ws.close()
        
        # 6. 等待音频播放完成
        await audio_task
        
        print(f"\n✓ 完整文本:\n{full_text}")
        
    def cleanup(self):
        """清理资源"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.audio.terminate()

# 使用示例
async def main():
    # 初始化 OpenAI 客户端
    client = AsyncOpenAI(api_key="your-api-key")
    
    # 创建流式处理器
    streamer = LLMToTTSStreamer()
    
    try:
        # 执行流式转换
        await streamer.stream_llm_to_tts(
            llm_client=client,
            prompt="请用英文介绍一下人工智能的发展历史",
            model="gpt-4"
        )
    finally:
        streamer.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
```

### 依赖安装

```bash
pip install websockets pyaudio openai numpy
```

## 方案二：JavaScript/浏览器客户端

### 完整示例代码

```javascript
class LLMToTTSStreamer {
    constructor(vibevoiceUrl, auth) {
        this.vibevoiceUrl = vibevoiceUrl;
        this.auth = auth;
        this.audioContext = null;
        this.audioQueue = [];
        this.isPlaying = false;
    }

    async connectTTS(voice = 'en-Carter_man', cfgScale = 1.5) {
        const url = `${this.vibevoiceUrl}?voice=${voice}&cfg=${cfgScale}`;
        
        this.ws = new WebSocket(url);
        this.ws.binaryType = 'arraybuffer';
        
        // 添加 HTTP Basic Auth
        const authHeader = btoa(`${this.auth.username}:${this.auth.password}`);
        // 注意：WebSocket 不直接支持 headers，需要在 URL 中传递或使用代理
        
        return new Promise((resolve, reject) => {
            this.ws.onopen = () => {
                console.log('✓ 已连接到 VibeVoice TTS');
                resolve();
            };
            this.ws.onerror = reject;
        });
    }

    initAudio() {
        this.audioContext = new (window.AudioContext || window.webkitAudioContext)({
            sampleRate: 24000
        });
        console.log('✓ 音频上下文已初始化');
    }

    async playAudioBuffer(pcm16Data) {
        // 将 PCM16 转为 Float32
        const int16Array = new Int16Array(pcm16Data);
        const float32Array = new Float32Array(int16Array.length);
        
        for (let i = 0; i < int16Array.length; i++) {
            float32Array[i] = int16Array[i] / 32768.0;
        }

        // 创建音频缓冲区
        const audioBuffer = this.audioContext.createBuffer(
            1, // 单声道
            float32Array.length,
            24000
        );
        audioBuffer.getChannelData(0).set(float32Array);

        // 播放
        const source = this.audioContext.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(this.audioContext.destination);
        source.start();
    }

    startAudioReceiver() {
        this.ws.onmessage = async (event) => {
            if (event.data instanceof ArrayBuffer) {
                // 音频数据
                await this.playAudioBuffer(event.data);
            } else {
                // 日志消息
                const log = JSON.parse(event.data);
                if (log.type === 'log') {
                    if (log.event === 'backend_first_chunk_sent') {
                        console.log('🔊 开始播放音频...');
                    } else if (log.event === 'backend_stream_complete') {
                        console.log('✓ 音频播放完成');
                    }
                }
            }
        };
    }

    async streamLLMToTTS(openaiApiKey, prompt, model = 'gpt-4') {
        // 1. 连接 TTS
        await this.connectTTS();
        
        // 2. 初始化音频
        this.initAudio();
        
        // 3. 启动音频接收
        this.startAudioReceiver();
        
        // 4. 流式调用 OpenAI API
        console.log('🤖 LLM 开始生成...');
        
        const response = await fetch('https://api.openai.com/v1/chat/completions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${openaiApiKey}`
            },
            body: JSON.stringify({
                model: model,
                messages: [{ role: 'user', content: prompt }],
                stream: true
            })
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let sentenceBuffer = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            const chunk = decoder.decode(value);
            const lines = chunk.split('\n').filter(line => line.trim() !== '');

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    if (data === '[DONE]') continue;

                    try {
                        const json = JSON.parse(data);
                        const content = json.choices[0]?.delta?.content;
                        
                        if (content) {
                            sentenceBuffer += content;
                            
                            // 按句子分割
                            if (/[.!?。！？\n]/.test(content)) {
                                if (sentenceBuffer.trim()) {
                                    console.log(`📤 发送: ${sentenceBuffer.trim()}`);
                                    this.ws.send(sentenceBuffer.trim());
                                    sentenceBuffer = '';
                                }
                            }
                        }
                    } catch (e) {
                        console.error('解析错误:', e);
                    }
                }
            }
        }

        // 发送剩余文本
        if (sentenceBuffer.trim()) {
            console.log(`📤 发送: ${sentenceBuffer.trim()}`);
            this.ws.send(sentenceBuffer.trim());
        }

        // 关闭连接
        this.ws.close();
    }
}

// 使用示例
async function main() {
    const streamer = new LLMToTTSStreamer(
        'wss://vibe-voice.aws.xin/stream',
        { username: 'your_username', password: 'your_password' }
    );

    await streamer.streamLLMToTTS(
        'your-openai-api-key',
        'Please introduce the history of artificial intelligence in English',
        'gpt-4'
    );
}

// 在页面加载后执行
main();
```

## 方案三：本地 LLM（Ollama）集成

```python
import asyncio
import websockets
import httpx
import pyaudio

async def stream_ollama_to_tts(prompt, model="llama2"):
    """使用本地 Ollama LLM"""
    
    # 连接 TTS
    ws = await websockets.connect(
        "ws://localhost:8765/stream?voice=en-Carter_man"
    )
    
    # 启动音频播放
    audio = pyaudio.PyAudio()
    stream = audio.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=24000,
        output=True
    )
    
    # 音频接收任务
    async def receive_audio():
        async for msg in ws:
            if isinstance(msg, bytes):
                stream.write(msg)
    
    audio_task = asyncio.create_task(receive_audio())
    
    # 流式调用 Ollama
    async with httpx.AsyncClient() as client:
        sentence_buffer = ""
        
        async with client.stream(
            'POST',
            'http://localhost:11434/api/generate',
            json={"model": model, "prompt": prompt, "stream": True},
            timeout=None
        ) as response:
            async for line in response.aiter_lines():
                if line:
                    import json
                    data = json.loads(line)
                    text = data.get('response', '')
                    sentence_buffer += text
                    
                    if any(p in text for p in ['.', '!', '?', '\n']):
                        if sentence_buffer.strip():
                            await ws.send(sentence_buffer.strip())
                            sentence_buffer = ""
        
        if sentence_buffer.strip():
            await ws.send(sentence_buffer.strip())
    
    await ws.close()
    await audio_task
    
    stream.close()
    audio.terminate()

# 运行
asyncio.run(stream_ollama_to_tts("Tell me about AI"))
```

## 关键技术点

### 1. 文本分割策略

```python
# 按句子分割（推荐）
if any(p in text for p in ['.', '!', '?', '。', '！', '？', '\n']):
    send_to_tts(sentence_buffer)
    
# 按固定长度分割（备选）
if len(sentence_buffer) > 100:
    send_to_tts(sentence_buffer)
```

### 2. WebSocket 参数

- `voice`: 语音预设（如 `en-Carter_man`）
- `cfg`: CFG scale（1.0-2.0，默认 1.5）
- `steps`: 推理步数（默认 5）

### 3. 音频格式

- **采样率**: 24000 Hz
- **格式**: PCM16（16-bit signed integer）
- **声道**: 单声道（Mono）

### 4. 延迟优化

```python
# 首字延迟：~300ms
# 优化策略：
# 1. 尽早发送第一个句子
# 2. 使用较低的 CFG scale (1.0-1.5)
# 3. 减少推理步数（3-5 步）
```

## 完整工作流程图

```
┌─────────────┐
│  用户输入    │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  LLM 流式生成文本    │  ← OpenAI/Claude/Ollama
│  "Hello" "world"... │
└──────┬──────────────┘
       │ (逐句/逐段)
       ▼
┌─────────────────────┐
│  WebSocket 传输      │  ← wss://vibe-voice.aws.xin/stream
│  sentence by sentence│
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  VibeVoice TTS      │  ← 实时转换
│  文本 → 音频流       │
└──────┬──────────────┘
       │ (PCM16 音频)
       ▼
┌─────────────────────┐
│  客户端播放音频      │  ← PyAudio/Web Audio API
│  边接收边播放        │
└─────────────────────┘
```

## 性能指标

- **首字延迟**: ~300ms（从发送文本到听到第一个音）
- **生成速度**: 1.86x 实时（55秒音频用时29秒）
- **并发限制**: 当前配置为单连接（可通过移除 `websocket_lock` 支持多连接）

## 故障排查

### 问题 1: 音频断断续续
**原因**: 网络延迟或句子过长  
**解决**: 减小句子长度，增加发送频率

### 问题 2: 首字延迟过长
**原因**: CFG scale 过高或推理步数过多  
**解决**: 降低 `cfg=1.0`，减少 `steps=3`

### 问题 3: 音频质量差
**原因**: 推理步数过少  
**解决**: 增加 `steps=7-10`（会增加延迟）

## 生产环境建议

1. **负载均衡**: 部署多个 VibeVoice 实例
2. **缓存策略**: 对常见文本进行音频缓存
3. **监控告警**: 监控延迟、错误率、GPU 使用率
4. **降级方案**: 准备备用 TTS 服务（如 Azure TTS）

## 参考资源

- VibeVoice 项目: https://github.com/microsoft/VibeVoice
- 在线演示: https://vibe-voice.aws.xin
- WebSocket 文档: https://websockets.readthedocs.io/
