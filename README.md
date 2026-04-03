# 🔗 sdt_bridge

> sdt_assistant 的微信桥接插件，让你在微信中直接搜索和上传沙雕图！

## 📖 项目简介

本项目是 [sdt_assistant](https://github.com/ruijieball/sdt_assistant) 的微信插件，通过微信 ClawBot 插件实现：

- 🔍 **关键词搜索** - 发送文字描述，返回相关沙雕图
- 📤 **图片上传** - 发送图片，自动识别内容并保存到素材库
- 💬 **即时响应** - 微信聊天中直接使用，无需打开其他应用

## 🏗️ 工作原理

```
微信ClawBot消息 → sdt_bridge → sdt_assistant API → 返回结果
                    ↑
                wechatbot-sdk
```

## 🚀 快速开始

### 系统要求

- Python 3.10+
- 已部署运行的 [sdt_assistant](https://github.com/ruijieball/sdt_assistant) 服务
- 微信开启 ClawBot 插件

### 安装依赖

```bash
# 安装 httpx
pip install httpx

# 安装 wechatbot-sdk（pip版本较旧，建议从源码安装最新版）
git clone https://github.com/ruijieball/wechatbot-sdk.git
cd wechatbot-sdk/python
pip install -e .
```

### 配置

1. 脚本会在 `data/` 目录下创建微信凭证文件，格式为 `xxx.json`
2. 根据需要修改 `run_wechatbot.py` 中的配置：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `SDT_ASSISTANT_URL` | sdt_assistant 服务地址 | `http://127.0.0.1:8283/` |
| `SEARCH_DISTANCE` | 搜索过滤相似度过低的素材，只返回图片的相似度在 (1-SEARCH_DISTANCE) * 100% 以上的素材， | 0.6 |
| `HELLO_MESSAGE` | 机器人帮助信息 | 见源码 |

### 运行

```bash
# 前台运行（首次运行推荐，用于扫码登录）
python run_wechatbot.py your_credential.json

# 后台运行（仅支持 Linux，Mac 未测试，Windows 不支持）
nohup python run_wechatbot.py your_credential.json >/dev/null 2>&1 &
```

> 凭证文件路径：`data/your_credential.json`
> 日志文件路径：`data/your_credential.log`

## 💡 使用说明

微信机器人上线后，在聊天中发送：

| 操作 | 说明 |
|------|------|
| 发送文字 | 搜索相关沙雕图（相似度 >40% 返回） |
| 发送图片 | 上传并自动识别沙雕图 |
| 发送 `/hello` | 查看使用说明 |

## 📁 项目结构

```
sdt_bridge/
├── run_wechatbot.py    # 主运行脚本
├── requirements.txt    # 依赖列表
├── data/               # 数据目录
│   ├── xxx.json        # 微信凭证文件
│   └── xxx.log         # 运行日志
└── README.md
```

## ⚠️ 注意事项

- 请确保 sdt_assistant 服务已启动并可访问
- 微信凭证文件请妥善保管，不要泄露
- 目前仅支持单张沙雕图识别和保存，不支持sdt_assistant的组图上传识别和保存
- 目前支持sdt_assistant的上传素材和搜索素材功能，其他功能（例如second-chance、delete、prune）暂不支持

## 🔗 相关项目

- [sdt_assistant](https://github.com/ruijieball/sdt_assistant) - 沙雕图小助理
- [wechatbot](https://github.com/corespeed-io/wechatbot) - 微信 iLink Bot SDK for OpenClaw/AI Agent

## 截图

![screenshot01](screenshot/screenshot01.jpg)

## 📄 许可证

MIT License