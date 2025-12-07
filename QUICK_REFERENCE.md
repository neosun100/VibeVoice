# VibeVoice TTS 快速参考

## 🚀 快速启动

```bash
cd /home/neo/upload/VibeVoice
docker-compose -f docker-compose.optimized.yml up -d
```

## 📊 监控命令

```bash
# 健康检查
curl http://localhost:8765/health | jq

# 性能指标
curl http://localhost:8765/metrics | jq

# 查看日志
docker logs -f vibevoice-realtime-opt

# 容器状态
docker ps | grep vibevoice
```

## 🌐 访问地址

| 端点 | 本地 | 外部 | 认证 |
|------|------|------|------|
| Web 界面 | http://localhost:8765/ | https://vibe-voice.aws.xin/ | ✅ |
| 健康检查 | http://localhost:8765/health | https://vibe-voice.aws.xin/health | ❌ |
| 性能指标 | http://localhost:8765/metrics | https://vibe-voice.aws.xin/metrics | ❌ |
| WebSocket | ws://localhost:8765/stream | wss://vibe-voice.aws.xin/stream | ✅ |

**外部认证信息**:
- 用户名: `admin`
- 密码: `jiasunm@amazon.com`

## 🔧 常用操作

```bash
# 重启服务
docker-compose -f docker-compose.optimized.yml restart

# 停止服务
docker-compose -f docker-compose.optimized.yml down

# 查看 GPU 使用
docker exec vibevoice-realtime-opt nvidia-smi

# 进入容器
docker exec -it vibevoice-realtime-opt bash
```

## 📈 性能参数

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| steps | 5 | 最快，适合实时 |
| steps | 10 | 平衡质量和速度 |
| steps | 20 | 最高质量 |
| cfg | 1.5 | 推荐值 |
| cfg | 2.0-3.0 | 更清晰 |

## 🐛 故障排查

```bash
# 检查服务健康
curl http://localhost:8765/health

# 查看错误日志
docker logs vibevoice-realtime-opt 2>&1 | grep -i error

# 检查 GPU
docker exec vibevoice-realtime-opt nvidia-smi

# 重启服务
docker-compose -f docker-compose.optimized.yml restart
```

## 📝 WebSocket 示例

```javascript
const ws = new WebSocket('ws://localhost:8765/stream?text=Hello&cfg=1.5&steps=5&voice=en-Carter_man');

ws.onmessage = (event) => {
  const audioData = new Int16Array(event.data);
  // 播放音频...
};
```

## 📚 文档链接

- [优化指南](OPTIMIZATION_GUIDE.md)
- [部署报告](DEPLOYMENT_REPORT.md)
- [LLM 集成](LLM_STREAMING_INTEGRATION.md)
