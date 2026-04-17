# 🔗 sdt_bridge

> 本项目是 [sdt_assistant](https://github.com/ruijieball/sdt_assistant) 的附加组件

## 📖 项目简介

本项目包含两个独立功能：

### 1. 微信机器人（run_wechatbot.py）
通过微信 ClawBot 插件实现：
- 🔍 **关键词搜索** - 发送文字描述，返回相关沙雕图
- 📤 **图片上传** - 发送图片，自动识别内容并保存到素材库
- 💬 **即时响应** - 微信聊天中直接使用，无需打开其他应用

### 2. 本地上传器（local_file_sender.py）
批量上传本地沙雕图到 sdt_assistant：
- 💾 **批量处理** - 扫描本地文件夹批量上传
- 🏷️ **自动分类** - 按渠道（channel）自动分类管理
- 🔄 **失败处理** - 上传失败自动移至failure目录

## 微信机器人

### 🏗️ 工作原理

```
微信ClawBot消息 → sdt_bridge → sdt_assistant API → 返回结果
                    ↑
                wechatbot-sdk
```

### 🚀 快速开始

#### 系统要求

- Python 3.10+
- 已部署运行的 [sdt_assistant](https://github.com/ruijieball/sdt_assistant) 服务
- 微信开启 ClawBot 插件

#### 安装依赖

```bash
pip install httpx wechatbot-sdk
```

#### 配置

1. 脚本会在 `data/` 目录下创建微信凭证文件，格式为 `xxx.json`
2. 根据需要修改 `run_wechatbot.py` 中的配置：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `SDT_ASSISTANT_URL` | sdt_assistant 服务地址 | `http://127.0.0.1:8283/` |
| `SEARCH_DISTANCE` | 搜索过滤相似度过低的素材，只返回图片的相似度在 (1-SEARCH_DISTANCE) * 100% 以上的素材， | 0.6 |
| `HELLO_MESSAGE` | 机器人帮助信息 | 见源码 |

#### 运行

```bash
# 前台运行（首次运行推荐，用于扫码登录）
python run_wechatbot.py your_credential.json

# 后台运行（仅支持 Linux，Mac 未测试，Windows 不支持）
nohup python run_wechatbot.py your_credential.json >/dev/null 2>&1 &
```

> 凭证文件路径：`data/your_credential.json`
> 日志文件路径：`data/your_credential.log`

### 💡 使用说明

微信机器人上线后，在聊天中发送：

| 操作 | 说明 |
|------|------|
| 发送文字 | 搜索相关沙雕图（相似度 >40% 返回） |
| 发送图片 | 上传并自动识别沙雕图 |
| 发送 `/hello` | 查看使用说明 |

## 本地上传器：

### 功能说明
扫描本地目录，批量上传沙雕图到 sdt_assistant，支持按渠道（channel）自动分类。

### 要求
- Python 3.10+
- 已运行的 sdt_assistant 服务
- 安装依赖：`pip install httpx`

### 配置
在 `local_file_sender.py` 中配置：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `API_BASE_URL` | sdt_assistant API 地址 | `http://localhost:8283` |
| `ADD_TIMEOUT` | 上传超时时间（秒） | `300` |

### 输入目录
将图片或图片文件夹放入 `data/local_sdt/{渠道名}/` 目录
- 单张图片：直接放入 `{渠道名}/` 目录
- 图片组：放入 `{渠道名}/{文件夹名}/` 目录（会上传为一组）

### 运行
```bash
python local_file_sender.py
```

### 输出
- 日志文件路径：`data/local_file_sender.log`
- 成功上传的文件会被自动删除
- 上传失败的文件会移至 `data/local_sdt/{渠道名}/failure/` 目录

### 处理流程
1. 检查 sdt_assistant API 是否可用
2. 扫描 `data/local_sdt/` 下所有渠道目录
3. 上传前检查文件格式是否支持
4. 上传成功后自动删除本地文件
5. 上传失败根据错误类型处理：
   - 客户端错误（格式不支持等）：删除文件
   - 服务器错误（502/504等）：移至 failure 目录

### 支持的格式
BMP、JPEG、PNG、TIFF、WebP、HEIC


## 📁 项目结构

```
sdt_bridge/
├── run_wechatbot.py        # 微信机器人主脚本
├── local_file_sender.py    # 本地上传器
├── requirements.txt        # 依赖列表
├── data/                   # 数据目录
│   ├── xxx.json            # 微信凭证文件
│   ├── xxx.json.log        # 微信机器人日志
│   ├── local_file_sender.log # 本地上传器日志
│   └── local_sdt/          # 本地沙雕图存储
│       └── {频道名}/
│           ├── xxx.jpg     # 单张图片
│           └── xxx/        # 图片组文件夹
│               ├── 1.jpg
│               └── 2.jpg
└── README.md
```

## ⚠️ 注意事项

### 微信机器人
- 请确保 sdt_assistant 服务已启动并可访问
- 微信凭证文件请妥善保管，不要泄露
- 目前仅支持单张沙雕图识别和保存
- 上传沙雕图AI识别需调用大模型（需要消耗配额）

### 本地上传器
- 确保 sdt_assistant 服务正在运行
- 服务器错误时素材自动移至failure目录

## 🔗 相关项目

- [sdt_assistant](https://github.com/ruijieball/sdt_assistant) - 沙雕图小助理
- [wechatbot](https://github.com/corespeed-io/wechatbot) - 微信 iLink Bot SDK for OpenClaw/AI Agent

## 截图

![screenshot01](screenshot/screenshot01.jpg)

## 📄 许可证

MIT License