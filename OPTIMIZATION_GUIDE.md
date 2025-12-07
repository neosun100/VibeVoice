# VibeVoice TTS 优化指南

## 🚀 优化内容

### 1. 健康检查和监控
- **`/health`** - 健康检查端点
  - 模型加载状态
  - GPU 可用性
  - GPU 内存使用情况
  - 活跃连接数

- **`/metrics`** - 性能指标端点
  - 服务指标：总请求数、活跃连接、生成 token 数、平均速度
  - GPU 指标：利用率、显存使用
  - 系统指标：CPU、内存使用

### 2. 性能优化
- ✅ 模型预热（启动时自动执行）
- ✅ GPU 优化环境变量
  - `OPTIMIZE_FOR_SPEED=1` - 启用 APEX FusedRMSNorm
  - `CUDA_LAUNCH_BLOCKING=0` - 异步 CUDA 操作
  - `TORCH_CUDNN_V8_API_ENABLED=1` - 启用 cuDNN v8
- ✅ 多线程优化
  - `OMP_NUM_THREADS=4`
  - `MKL_NUM_THREADS=4`

### 3. 日志和追踪
- 结构化日志输出
- 请求参数记录
- 性能指标追踪
- 错误详细信息

### 4. Docker 优化
- Health check 配置
- 资源限制
- 自动重启策略
- 只读挂载优化

## 📊 使用方法

### 启动优化版本

```bash
cd /home/neo/upload/VibeVoice

# 构建并启动
docker-compose -f docker-compose.optimized.yml up -d --build

# 查看日志
docker-compose -f docker-compose.optimized.yml logs -f

# 查看健康状态
curl http://localhost:8765/health | jq

# 查看性能指标
curl http://localhost:8765/metrics | jq
```

### 停止服务

```bash
docker-compose -f docker-compose.optimized.yml down
```

## 📈 性能监控

### 健康检查示例

```bash
curl http://localhost:8765/health
```

响应示例：
```json
{
  "status": "healthy",
  "model_loaded": true,
  "gpu_available": true,
  "gpu_info": {
    "gpu_name": "NVIDIA L40S",
    "gpu_memory_allocated": "2.40 GB",
    "gpu_memory_reserved": "2.56 GB"
  },
  "active_connections": 0,
  "timestamp": "2025-12-06 13:30:00.123"
}
```

### 性能指标示例

```bash
curl http://localhost:8765/metrics
```

响应示例：
```json
{
  "service_metrics": {
    "total_requests": 150,
    "active_connections": 2,
    "total_tokens_generated": 45000,
    "avg_tokens_per_second": 85.5,
    "total_inference_time_seconds": 526.3
  },
  "gpu_metrics": {
    "gpu_utilization": "75%",
    "gpu_memory_used": 2.4,
    "gpu_memory_total": 46.0,
    "gpu_memory_percent": 5.2
  },
  "system_metrics": {
    "cpu_percent": 12.5,
    "memory_percent": 8.3,
    "memory_used_gb": 6.7,
    "memory_total_gb": 80.0
  },
  "timestamp": "2025-12-06 13:30:00.123"
}
```

## 🔧 性能调优建议

### 1. 推理步数（steps）
- **5 steps**: 最快，适合实时对话（推荐）
- **10 steps**: 平衡质量和速度
- **20 steps**: 最高质量，较慢

### 2. CFG Scale
- **1.0-2.0**: 更自然，速度快
- **2.0-3.0**: 更清晰，稍慢
- **3.0+**: 最清晰，最慢

### 3. GPU 优化
确保以下环境变量已设置：
```bash
OPTIMIZE_FOR_SPEED=1
CUDA_LAUNCH_BLOCKING=0
TORCH_CUDNN_V8_API_ENABLED=1
```

### 4. 批处理优化
对于多个请求，考虑：
- 使用连接池
- 实现请求队列
- 批量处理相似请求

## 🐛 故障排查

### 推理速度慢（< 50 it/s）

1. 检查 GPU 是否被正确使用：
```bash
docker exec vibevoice-realtime-opt nvidia-smi
```

2. 检查环境变量：
```bash
docker exec vibevoice-realtime-opt env | grep OPTIMIZE
```

3. 查看日志中的警告：
```bash
docker logs vibevoice-realtime-opt 2>&1 | grep -i warning
```

### 内存不足

1. 检查 GPU 内存：
```bash
curl http://localhost:8765/health | jq '.gpu_info'
```

2. 减少并发连接数
3. 降低 inference steps

### 连接超时

1. 检查健康状态：
```bash
curl http://localhost:8765/health
```

2. 增加 timeout 设置
3. 检查网络连接

## 📝 与原版对比

| 特性 | 原版 | 优化版 |
|------|------|--------|
| 健康检查 | ❌ | ✅ |
| 性能监控 | ❌ | ✅ |
| 模型预热 | ❌ | ✅ |
| 结构化日志 | ❌ | ✅ |
| GPU 优化 | 部分 | 完整 |
| Docker Health Check | ❌ | ✅ |
| 性能指标追踪 | ❌ | ✅ |
| 错误处理 | 基础 | 增强 |

## 🎯 预期性能提升

- **推理速度**: 16-35 it/s → 50-100+ it/s
- **首字节延迟**: ~300ms（保持）
- **GPU 利用率**: 提升 30-50%
- **稳定性**: 显著提升
- **可观测性**: 从无到有

## 📚 相关文档

- [LLM 流式集成指南](LLM_STREAMING_INTEGRATION.md)
- [Docker 部署文档](README_DOCKER.md)
- [官方文档](docs/vibevoice-realtime-0.5b.md)
