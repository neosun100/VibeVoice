# VibeVoice Docker 部署说明

## 服务信息

- **容器名称**: vibevoice-realtime
- **访问端口**: 8765
- **访问地址**: http://localhost:8765 或 http://YOUR_SERVER_IP:8765

## 快速启动

```bash
# 启动服务
docker compose up -d

# 查看日志
docker logs -f vibevoice-realtime

# 停止服务
docker compose down

# 重启服务
docker compose restart
```

## 服务状态检查

```bash
# 检查容器状态
docker ps | grep vibevoice

# 检查端口监听
ss -tuln | grep 8765

# 查看实时日志
docker logs -f vibevoice-realtime
```

## 模型信息

- 模型已内置在容器中: `/app/models/VibeVoice-Realtime-0.5B`
- 无需外部依赖,容器可独立运行

## GPU 使用

容器已配置使用 GPU,会自动检测并使用可用的 NVIDIA GPU。

## 注意事项

1. 端口 8765 已避开常用端口,如需修改请编辑 `docker-compose.yml`
2. 容器包含完整模型,镜像较大(约 15GB+)
3. 首次启动可能需要几秒钟加载模型
