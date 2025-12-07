# Speaker 加载问题修复

## 问题描述
Web 界面的 speaker 下拉列表无法加载，显示错误。

## 根本原因
优化版 `app_optimized.py` 缺少 `/config` 端点，该端点用于返回可用的 voice 列表。

原始日志显示：
```
INFO: 107.172.39.47:51222 - "GET /config HTTP/1.1" 404 Not Found
```

## 修复方案
在 `app_optimized.py` 中添加 `/config` 端点：

```python
@app.get("/config")
async def get_config():
    """Get available voices configuration"""
    voices = sorted(service.voice_presets.keys())
    return JSONResponse({
        "voices": voices,
        "default_voice": service.default_voice_key,
    })
```

## 修复结果

### 可用的 Voice 选项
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

### 验证
```bash
curl http://localhost:8765/config
```

## 状态
✅ 已修复并重新部署
✅ 7 个 voice 选项可用
✅ 默认 voice: en-Carter_man

---
修复时间: 2025-12-06 13:55
