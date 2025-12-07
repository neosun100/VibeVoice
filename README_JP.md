<div align="center">

# 🎙️ VibeVoice

### オープンソースのリアルタイムテキスト読み上げシステム（ストリーミング入力対応）

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-brightgreen.svg)](https://hub.docker.com/r/neosun/vibevoice-allinone)
[![HuggingFace](https://img.shields.io/badge/🤗-Models-yellow)](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f)

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="Figures/VibeVoice_logo_white.png">
  <img src="Figures/VibeVoice_logo.png" alt="VibeVoice Logo" width="400">
</picture>

**VibeVoice** は、マイクロソフトリサーチが開発した、テキストから**表現豊かな**、**長編**、**マルチスピーカー**の会話音声を生成する最先端のフレームワークです。

[🌐 プロジェクトページ](https://microsoft.github.io/VibeVoice) | [📄 技術レポート](https://arxiv.org/pdf/2508.19205) | [🤗 モデル](https://huggingface.co/collections/microsoft/vibevoice-68a2ef24a875c44be47b034f) | [🐳 Docker Hub](https://hub.docker.com/r/neosun/vibevoice-allinone)

</div>

---

## ✨ 機能

- 🚀 **超低レイテンシ**：最初の音声チャンクまで約300ms
- 📝 **ストリーミングテキスト入力**：インクリメンタルなテキスト処理によるリアルタイムTTS
- 🎭 **マルチスピーカー対応**：長編モデルでは最大4人の異なる話者に対応
- ⏱️ **長編生成**：最大90分の連続音声を生成
- 🎵 **高品質**：24kHz、16-bit PCM音声出力
- 🔌 **WebSocket API**：リアルタイムストリーミングインターフェース
- 🐳 **Docker対応**：ワンコマンドでGPU対応デプロイ
- 🌍 **多言語**：英語と中国語に対応

---

## 🚀 クイックスタート

### 方法1：Docker（推奨）

オールインワンDockerイメージを使用するのが最も簡単な方法です：

```bash
# イメージをプル
docker pull neosun/vibevoice-allinone:latest

# GPUサポートで実行
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  neosun/vibevoice-allinone:latest

# またはDocker Composeを使用
docker-compose -f docker-compose.allinone.yml up -d
```

**サービスへのアクセス：**
- 🌐 Webインターフェース：`http://localhost:8765`
- 🔌 WebSocket API：`ws://localhost:8765/stream`
- ⚙️ 設定API：`http://localhost:8765/config`

**要件：**
- Docker 20.10+
- NVIDIA Docker Runtime（GPUサポート用）
- NVIDIA GPU 8GB以上のVRAM（またはCPUモード）

### 方法2：直接インストール

#### 前提条件
- Python 3.9以上
- CUDA 11.8+（GPUサポート用）
- 8GB以上のGPUメモリ（またはCPUモード）

#### インストール手順

```bash
# リポジトリをクローン
git clone https://github.com/neosun100/VibeVoice.git
cd VibeVoice

# 仮想環境を作成
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係をインストール
pip install -e .
pip install flash-attn --no-build-isolation  # オプション、推論を高速化

# モデルをダウンロード（初回実行時に自動）
python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('microsoft/VibeVoice-Realtime-0.5B', \
    local_dir='./models/VibeVoice-Realtime-0.5B')"
```

#### サービスを実行

```bash
# WebSocketサーバーを起動
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --port 8765

# またはカスタム設定で実行
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cuda \
  --port 8765 \
  --host 0.0.0.0
```

**インストールの確認：**
```bash
# サービスの健全性をチェック
curl http://localhost:8765/config

# 期待される出力：利用可能な音声のリスト
```

---

## 📖 使用例

### WebSocket API

#### Python例

```python
import asyncio
import websockets
import json
from urllib.parse import urlencode

async def text_to_speech():
    params = {
        "text": "こんにちは、VibeVoiceです。リアルタイムで自然な音声を生成できます。",
        "voice": "en-Carter_man",
        "cfg": "1.5",
        "steps": "5"
    }
    uri = f'ws://localhost:8765/stream?{urlencode(params)}'
    
    audio_chunks = []
    async with websockets.connect(uri) as ws:
        async for message in ws:
            if isinstance(message, bytes):
                # 音声データ（16-bit PCM, 24kHz）
                audio_chunks.append(message)
                print(f"音声チャンクを受信：{len(message)} バイト")
            elif isinstance(message, str):
                data = json.loads(message)
                if data.get("type") == "done":
                    print("生成完了！")
                    break
    
    # 音声ファイルを保存
    import wave
    with wave.open("output.wav", "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b''.join(audio_chunks))

asyncio.run(text_to_speech())
```

#### JavaScript例

```javascript
const ws = new WebSocket('ws://localhost:8765/stream?text=こんにちは世界&voice=en-Carter_man');

const audioChunks = [];

ws.onmessage = (event) => {
  if (event.data instanceof Blob) {
    // 音声データ
    audioChunks.push(event.data);
    console.log('音声チャンクを受信');
  } else {
    // JSONメッセージ
    const data = JSON.parse(event.data);
    if (data.type === 'done') {
      console.log('生成完了！');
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

### 利用可能な音声

利用可能な音声を照会：
```bash
curl http://localhost:8765/config
```

**レスポンス：**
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

### コマンドラインテスト

```bash
# websocatを使用（インストール：apt install websocat / brew install websocat）
echo '{"text":"こんにちは世界","voice":"en-Carter_man"}' | \
  websocat "ws://localhost:8765/stream?text=こんにちは世界&voice=en-Carter_man" > output.wav

# curl + wscatを使用
wscat -c "ws://localhost:8765/stream?text=こんにちは世界&voice=en-Carter_man"
```

---

## ⚙️ 設定

### 環境変数

| 変数 | 説明 | デフォルト |
|------|------|-----------|
| `MODEL_PATH` | モデルディレクトリのパス | `./models/VibeVoice-Realtime-0.5B` |
| `MODEL_DEVICE` | モデルを実行するデバイス | `cuda` |
| `OPTIMIZE_FOR_SPEED` | 速度最適化を有効化 | `1` |
| `PYTORCH_CUDA_ALLOC_CONF` | CUDAメモリ設定 | `expandable_segments:True` |

### Docker環境変数

```bash
docker run -d \
  --name vibevoice \
  --gpus all \
  -p 8765:8765 \
  -e MODEL_DEVICE=cuda \
  -e OPTIMIZE_FOR_SPEED=1 \
  neosun/vibevoice-allinone:latest
```

### WebSocketパラメータ

| パラメータ | 型 | 説明 | デフォルト |
|-----------|-----|------|-----------|
| `text` | string | 合成するテキスト | 必須 |
| `voice` | string | 音声プリセット名 | `en-Carter_man` |
| `cfg` | float | 分類器フリーガイダンススケール | `1.5` |
| `steps` | int | 推論ステップ数（1-10） | `5` |

---

## 📁 プロジェクト構造

```
VibeVoice/
├── vibevoice/              # コアライブラリ
│   ├── modular/           # モデル実装
│   ├── processor/         # テキストと音声プロセッサ
│   ├── schedule/          # 拡散スケジューラ
│   └── configs/           # モデル設定
├── demo/                  # デモアプリケーション
│   ├── web/              # Webインターフェース
│   ├── voices/           # 音声プリセット
│   └── vibevoice_realtime_demo.py  # WebSocketサーバー
├── docs/                  # ドキュメント
├── Dockerfile.allinone    # オールインワンDockerイメージ
├── docker-compose.allinone.yml
└── README.md
```

---

## 🛠️ 技術スタック

- **ディープラーニング**：PyTorch、Transformers、Diffusers
- **音声処理**：LibROSA、NumPy、SciPy
- **Webフレームワーク**：FastAPI、WebSockets
- **モデルアーキテクチャ**：フローマッチング拡散、ConvNeXtブロック
- **デプロイ**：Docker、NVIDIA CUDA
- **モデルハブ**：Hugging Face

---

## 🔧 高度な使用法

### CPUモード

```bash
# CPUで実行（遅いがGPU不要）
python demo/vibevoice_realtime_demo.py \
  --model_path ./models/VibeVoice-Realtime-0.5B \
  --device cpu \
  --port 8765
```

### カスタム音声プリセット

音声プロンプトファイルを `demo/voices/streaming_model/` に配置：
```
demo/voices/streaming_model/
├── my-custom-voice.npy
└── another-voice.npy
```

### LLMとの統合

```python
import asyncio
import websockets

async def stream_llm_to_tts(llm_stream):
    """LLM出力を直接TTSにストリーミング"""
    uri = 'ws://localhost:8765/stream?voice=en-Carter_man'
    
    async with websockets.connect(uri) as ws:
        async for token in llm_stream:
            # 各トークンを到着時に送信
            await ws.send(json.dumps({"text": token}))
        
        # テキスト終了を通知
        await ws.send(json.dumps({"text": "", "end": True}))
        
        # 音声チャンクを受信
        async for message in ws:
            if isinstance(message, bytes):
                yield message  # 音声チャンク
```

---

## 📊 パフォーマンスベンチマーク

| 指標 | 値 |
|------|-----|
| 最初の音声レイテンシ | ~300ms |
| リアルタイムファクター（RTF） | 0.05-0.1（GPU） |
| 音声品質 | 24kHz、16-bit PCM |
| モデルサイズ | 5億パラメータ |
| GPUメモリ | ~4GB（推論） |
| 最大生成長 | ~10分（ストリーミング） |

---

## 🤝 貢献

貢献を歓迎します！以下の手順に従ってください：

1. リポジトリをフォーク
2. 機能ブランチを作成（`git checkout -b feature/amazing-feature`）
3. 変更をコミット（`git commit -m '素晴らしい機能を追加'`）
4. ブランチにプッシュ（`git push origin feature/amazing-feature`）
5. プルリクエストを開く

**貢献ガイドライン：**
- PEP 8スタイルガイドに従う
- 新機能にテストを追加
- ドキュメントを更新
- すべてのテストが通ることを確認

---

## 📝 変更履歴

### バージョン 0.0.1（2025-12-07）
- ✨ VibeVoice-Realtime-0.5Bモデルの初回リリース
- 🐳 Dockerオールインワンイメージ
- 🔌 WebSocketストリーミングAPI
- 🌐 多言語Webインターフェース
- 📚 包括的なドキュメント

### 今後の機能
- [ ] より多くの音声プリセット
- [ ] 生成中のストリーミングテキスト入力
- [ ] マルチスピーカー長編モデル
- [ ] 中国語サポート
- [ ] 音声クローニング機能

---

## ⚠️ リスクと制限

- **言語サポート**：現在は英語に最適化されています。中国語サポートは実験的です
- **ディープフェイクリスク**：この技術はディープフェイクの作成に悪用される可能性があります。責任を持って倫理的に使用してください
- **研究目的**：このプロジェクトは研究および教育目的を意図しています
- **音声カスタマイズ**：音声プロンプトは埋め込まれています。カスタム音声クローニングには追加の設定が必要です
- **シングルスピーカー**：リアルタイムモデルは一度に1人の話者のみをサポートします

詳細なリスク評価については、[技術レポート](https://arxiv.org/pdf/2508.19205)を参照してください。

---

## 📄 ライセンス

このプロジェクトはMITライセンスの下でライセンスされています - 詳細は[LICENSE](LICENSE)ファイルを参照してください。

---

## 📚 引用

研究でVibeVoiceを使用する場合は、以下を引用してください：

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

## 📱 フォローする

<div align="center">

![WeChat公式アカウント](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)

**WeChat公式アカウントをフォローするにはスキャンしてください**

</div>

---

## 🙏 謝辞

- マイクロソフトリサーチによるVibeVoiceの原研究
- モデルホスティングを提供するHugging Face
- オープンソースコミュニティの貢献

---

<div align="center">

**VibeVoiceコミュニティが ❤️ を込めて制作**

[バグ報告](https://github.com/neosun100/VibeVoice/issues) · [機能リクエスト](https://github.com/neosun100/VibeVoice/issues) · [ドキュメント](https://github.com/neosun100/VibeVoice/tree/main/docs)

</div>
