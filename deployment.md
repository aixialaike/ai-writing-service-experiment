# 部署指南

## 环境要求
- **Python**: 3.8或更高版本
- **操作系统**: Windows / macOS / Linux
- **磁盘空间**: 至少10MB可用空间
- **内存**: 至少128MB可用内存

## 快速开始

### 方法一：直接运行（最简单）
```bash
# 1. 下载项目文件
git clone https://github.com/yourusername/ai-writing-service-experiment.git
cd ai-writing-service-experiment

# 2. 运行系统
python3 service_manager.py

# 3. 查看帮助
python3 service_manager.py --help
```

### 方法二：虚拟环境（推荐）
```bash
# 1. 创建虚拟环境
python3 -m venv venv

# 2. 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 3. 运行系统
python service_manager.py
```

### 方法三：Docker容器（高级）
```bash
# 1. 构建Docker镜像
docker build -t ai-writing-service .

# 2. 运行容器
docker run -it --rm -v $(pwd)/data:/app/data ai-writing-service
```

## 目录结构说明
```
ai-writing-service-experiment/
├── service_manager.py      # 主程序
├── README.md               # 项目说明
├── config.json             # 配置文件
├── requirements.txt        # 依赖文件
├── LICENSE                 # 开源协议
├── data/                   # 数据目录
│   ├── orders.json         # 订单数据（运行时创建）
│   └── config.json         # 配置文件（可覆盖）
├── templates/              # 内容模板
│   ├── xiaohongshu.md      # 小红书模板
│   ├── wechat.md           # 公众号模板
│   └── product.md          # 产品文案模板
└── docs/                   # 文档目录
    ├── architecture.md     # 架构设计
    ├── api.md              # API文档
    └── deployment.md       # 本文件
```

## 配置文件说明

### config.json 结构
```json
{
  "pricing": {
    "xiaohongshu": 3,
    "wechat": 6,
    "product": 5
  },
  "discounts": {
    "first_order": 0.6,
    "first_three": 0.8,
    "referral": 0.8
  },
  "service_types": ["xiaohongshu", "wechat", "product"],
  "delivery_time": 24,
  "free_modifications": 1,
  "daily_target": 3,
  "weekly_target": 50,
  "auto_backup": true
}
```

### 自定义配置
1. 复制 `data/config.json.example` 到 `data/config.json`
2. 根据需要修改配置值
3. 系统会自动使用自定义配置

## 数据管理

### 数据文件位置
- **订单数据**: `data/orders.json`
- **配置文件**: `data/config.json`
- **统计文件**: `data/statistics.json`
- **备份文件**: `data/orders_backup_*.json`

### 数据备份
系统自动备份功能：
- 每次保存订单时自动创建时间戳备份
- 备份文件保留在 `data/` 目录
- 可通过配置 `auto_backup` 关闭

### 数据恢复
```bash
# 1. 停止系统运行
# 2. 复制备份文件到数据文件
cp data/orders_backup_20260327_0930.json data/orders.json
# 3. 重新启动系统
```

## 安全设置

### 文件权限
```bash
# 设置数据目录权限（Linux/macOS）
chmod 700 data/
chmod 600 data/*.json

# 设置程序文件权限
chmod 755 service_manager.py
```

### 隐私保护配置
系统默认启用隐私保护：
- 客户ID自动哈希处理
- 不存储敏感信息
- 一对一服务，内容不重复使用

如需调整，修改 `config.json` 中的 `privacy_protection` 设置。

## 性能优化

### 小规模使用（默认）
- 数据文件：单个JSON文件
- 内存使用：全部订单加载到内存
- 适合：每天≤50单

### 中规模使用
```bash
# 1. 按日期分割数据文件
# 2. 修改 service_manager.py 加载逻辑
# 3. 考虑迁移到SQLite
```

### 大规模使用
建议迁移到数据库：
1. SQLite（轻量级）
2. PostgreSQL（生产级）
3. 云数据库（云服务）

## 监控与日志

### 系统日志
- **操作日志**: 记录在订单的 `communication_log` 中
- **错误日志**: 输出到控制台
- **统计日志**: 自动生成统计报告

### 监控命令
```bash
# 查看实时统计
python3 service_manager.py stats daily

# 查看系统状态
python3 service_manager.py config

# 清理测试数据
python3 service_manager.py cleanup
```

## 故障排除

### 常见问题1：无法创建订单
```
症状: 执行 create 命令无响应
解决: 检查 data/ 目录权限，确保可写
```

### 常见问题2：数据文件损坏
```
症状: 系统启动时报JSON解析错误
解决: 使用最新备份文件恢复，或删除损坏文件重新开始
```

### 常见问题3：性能下降
```
症状: 操作响应变慢，尤其订单数量多时
解决: 考虑数据分片或迁移到数据库
```

### 常见问题4：权限错误
```
症状: Permission denied 错误
解决: 调整文件权限，确保运行用户有读写权限
```

## 升级说明

### 版本升级
1. 备份当前数据文件
2. 下载新版本代码
3. 对比配置文件变化
4. 逐步迁移数据

### 数据迁移
如果系统架构变更（如JSON→数据库）：
1. 开发数据迁移脚本
2. 在测试环境验证
3. 生产环境分段迁移
4. 验证数据完整性

## 生产环境部署

### 最低要求
- 专用服务器或VPS
- 定期备份策略
- 监控和告警系统
- 安全更新机制

### 建议架构
```
用户 → 负载均衡 → 应用服务器 → 数据库 → 文件存储
       ↑              ↑           ↑         ↑
    监控系统       日志收集    数据备份  内容存储
```

### 安全建议
1. 使用HTTPS加密通信
2. 定期更新系统和依赖
3. 实施访问控制和认证
4. 建立应急响应流程

## 支持与维护

### 获取帮助
1. 查看本文档和项目README
2. 在GitHub Issues提问
3. 查阅代码注释和设计文档

### 贡献指南
欢迎贡献代码和改进：
1. Fork项目仓库
2. 创建功能分支
3. 提交Pull Request
4. 遵循代码规范

### 版本支持
- 当前版本：v1.0（实验版）
- 维护周期：实验期间积极维护
- 长期支持：根据社区需求决定

---
**最后更新**: 2026-03-26  
**适用版本**: v1.0 实验版