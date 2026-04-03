# 🔗 sdt_bridge

> WeChat bridge plugin for sdt_assistant - search and upload memes directly in WeChat!

## 📖 Overview

This project is a WeChat plugin for [sdt_assistant](https://github.com/ruijieball/sdt_assistant), powered by WeChat ClawBot plugin:

- 🔍 **Keyword Search** - Send text descriptions to find related memes
- 📤 **Image Upload** - Send images to automatically identify and save to the library
- 💬 **Instant Response** - Use directly in WeChat chats without switching apps

## 🏗️ How It Works

```
WeChat ClawBot Message → sdt_bridge → sdt_assistant API → Return Results
                            ↑
                       wechatbot-sdk
```

## 🚀 Quick Start

### Requirements

- Python 3.10+
- A running [sdt_assistant](https://github.com/ruijieball/sdt_assistant) service
- WeChat with ClawBot plugin enabled

### Install Dependencies

```bash
# Install httpx
pip install httpx

# Install wechatbot-sdk (pip version is outdated, recommend installing from source)
git clone https://github.com/ruijieball/wechatbot-sdk.git
cd wechatbot-sdk/python
pip install -e .
```

### Configuration

1. The script will look for WeChat credential files in `data/` directory with `xxx.json` format
2. Modify configurations in `run_wechatbot.py` as needed:

| Config | Description | Default |
|--------|-------------|---------|
| `SDT_ASSISTANT_URL` | sdt_assistant service URL | `http://127.0.0.1:8283/` |
| `SEARCH_DISTANCE` | Filter low similarity results; only returns images with similarity >= (1-SEARCH_DISTANCE)×100%. E.g., 0.6 means returns results with similarity >= 40% | `0.6` |
| `HELLO_MESSAGE` | Bot help message | See source code |

### Run

```bash
# Foreground run (recommended for first run to scan QR code for login)
python run_wechatbot.py your_credential.json

# Background run (Linux only, Mac untested, Windows not supported)
nohup python run_wechatbot.py your_credential.json >/dev/null 2>&1 &
```

> Credential file path: `data/your_credential.json`
> Log file path: `data/your_credential.json.log`

## 💡 Usage

After the WeChat bot is online, send messages in chat:

| Action | Description |
|--------|-------------|
| Send text | Search related memes (returns results with similarity >40%) |
| Send image | Upload and auto-identify the meme |
| Send `/hello` | View usage instructions |

## 📁 Project Structure

```
sdt_bridge/
├── run_wechatbot.py    # Main script
├── requirements.txt    # Dependencies
├── data/               # Data directory
│   ├── xxx.json        # WeChat credential files
│   └── xxx.json.log    # Runtime logs
└── README.md
```

## ⚠️ Notes

- Ensure sdt_assistant service is running and accessible
- Keep WeChat credential files secure and do not share them
- Currently only supports single image identification and saving, multi-image upload from sdt_assistant is not supported
- Currently supports sdt_assistant's upload and search features; other features (e.g., second-chance, delete, prune) are not yet supported

## 🔗 Related Projects

- [sdt_assistant](https://github.com/ruijieball/sdt_assistant) - Meme Assistant
- [wechatbot](https://github.com/corespeed-io/wechatbot) - WeChat iLink Bot SDK for OpenClaw/AI Agent

## Screenshot

![screenshot01](screenshot/screenshot01.jpg)

## 📄 License

MIT License