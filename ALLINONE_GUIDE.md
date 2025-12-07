# VibeVoice All-in-One Docker 部署指南

## 🎯 设计理念

**All-in-One**: 所有内容（代码、模型、依赖）全部打包在 Docker 镜像中，无需外部挂载。

## 📦 镜像内容

### 完整包含
- ✅ VibeVoice 应用代码
- ✅ VibeVoice-Realtime-0.5B 模型（~1.2GB）
- ✅ 所有 Python 依赖
- ✅ 7 个预置 voice 文件
- ✅ GPU 优化配置

### 优势
1. **独立部署** - 不依赖外部文件或挂载
2. **版本锁定** - 模型和代码版本固定
3. **快速启动** - 无需下载模型
4. **易于分发** - 一个镜像包含所有内容

## 🚀 快速部署

### 1. 构建镜像
```bash
cd /home/neo/upload/VibeVoice
docker-compose -f docker-compose.allinone.yml build
```

**注意**: 首次构建会下载模型，需要 5-10 分钟。

### 2. 启动服务
```bash
docker-compose -f docker-compose.allinone.yml up -d
```

### 3. 验证服务
```bash
# 检查容器状态
docker ps | grep vibevoice

# 访问 Web 界面
curl http://localhost:8765/

# 检查可用 voices
curl http://localhost:8765/config
```

## 📊 性能优化

### GPU 优化
```bash
OPTIMIZE_FOR_SPEED=1              # APEX FusedRMSNorm
CUDA_LAUNCH_BLOCKING=0            # 异步 CUDA
TORCH_CUDNN_V8_API_ENABLED=1      # cuDNN v8
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True  # 内存碎片优化
```

### 多线程优化
```bash
OMP_NUM_THREADS=4                 # OpenMP
MKL_NUM_THREADS=4                 # Intel MKL
```

## 🔧 配置说明

### 环境变量
| 变量 | 默认值 | 说明 |
|------|--------|------|
| MODEL_PATH | /app/models/VibeVoice-Realtime-0.5B | 模型路径 |
| MODEL_DEVICE | cuda | 设备类型 |
| OPTIMIZE_FOR_SPEED | 1 | GPU 优化 |

### 端口
- **8765**: Web 界面和 WebSocket 服务

### GPU 要求
- **最低**: 2GB 显存
- **推荐**: 4GB+ 显存
- **支持**: NVIDIA GPU with CUDA

## 📈 镜像大小

| 组件 | 大小 |
|------|------|
| 基础镜像 (PyTorch) | ~8GB |
| 模型文件 | ~1.2GB |
| 依赖和代码 | ~500MB |
| **总计** | **~10GB** |

## 🎯 使用场景

### 适合
- ✅ 生产环境部署
- ✅ 离线环境
- ✅ 版本锁定需求
- ✅ 快速分发

### 不适合
- ❌ 频繁更新代码（需重新构建）
- ❌ 多模型切换（每个模型需单独镜像）
- ❌ 开发调试（建议使用挂载）

## 🔄 更新流程

### 更新代码或模型
```bash
# 1. 修改代码或 Dockerfile
# 2. 重新构建
docker-compose -f docker-compose.allinone.yml build --no-cache

# 3. 重启服务
docker-compose -f docker-compose.allinone.yml up -d
```

## 🌐 访问方式

### 本地访问
```bash
# Web 界面
http://localhost:8765/

# WebSocket
ws://localhost:8765/stream?text=Hello&cfg=1.5&steps=5&voice=en-Carter_man

# 配置信息
http://localhost:8765/config
```

### 外部访问
通过 Nginx 反向代理：
```nginx
location / {
    proxy_pass http://localhost:8765;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

## 🐛 故障排查

### 镜像构建失败
```bash
# 检查网络连接
ping huggingface.co

# 使用代理
docker build --build-arg HTTP_PROXY=http://proxy:port ...
```

### 容器启动失败
```bash
# 查看日志
docker logs vibevoice-tts

# 检查 GPU
docker exec vibevoice-tts nvidia-smi
```

### 显存不足
```bash
# 检查其他进程
nvidia-smi

# 清理显存
docker restart vibevoice-tts
```

## 📝 最佳实践

### 1. 镜像管理
```bash
# 标记版本
docker tag vibevoice-allinone:latest vibevoice-allinone:v1.0

# 导出镜像
docker save vibevoice-allinone:latest | gzip > vibevoice-allinone.tar.gz

# 导入镜像
docker load < vibevoice-allinone.tar.gz
```

### 2. 资源限制
```yaml
deploy:
  resources:
    limits:
      memory: 16G
    reservations:
      memory: 8G
```

### 3. 日志管理
```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

## 🎉 总结

All-in-One 镜像提供了：
- ✅ 完整独立的部署包
- ✅ 快速启动（无需下载）
- ✅ 版本一致性
- ✅ 易于分发和部署

**推荐用于生产环境和离线部署场景。**

---

**创建时间**: 2025-12-06  
**镜像大小**: ~10GB  
**启动时间**: ~15秒
