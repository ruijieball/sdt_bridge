# 🔗 sdt_bridge

> This project is an add-on for [sdt_assistant](https://github.com/ruijieball/sdt_assistant)

## 📖 Overview

This project contains two independent features:

### 1. WeChat Bot (run_wechatbot.py)
Powered by WeChat ClawBot plugin:
- 🔍 **Keyword Search** - Send text descriptions to find related memes
- 📤 **Image Upload** - Send images to automatically identify and save to the library
- 💬 **Instant Response** - Use directly in WeChat chats without switching apps

### 2. Local File Sender (local_file_sender.py)
Batch upload local memes to sdt_assistant:
- 💾 **Batch Processing** - Scan local folders and batch upload
- 🏷️ **Auto Classification** - Automatically organize by channel
- 🔄 **Failure Handling** - Failed uploads moved to failure directory

## WeChat Bot

### 🏗️ How It Works

```
WeChat ClawBot Message → sdt_bridge → sdt_assistant API → Return Results
                            ↑
                       wechatbot-sdk
```

### 🚀 Quick Start

#### Requirements

- Python 3.10+
- A running [sdt_assistant](https://github.com/ruijieball/sdt_assistant) service
- WeChat with ClawBot plugin enabled

#### Install Dependencies

```bash
pip install httpx wechatbot-sdk
```

#### Configuration

1. The script creates WeChat credential files in `data/` directory with format `xxx.json`
2. Modify configurations in `run_wechatbot.py` as needed:

| Config | Description | Default |
|--------|-------------|---------|
| `SDT_ASSISTANT_URL` | sdt_assistant service URL | `http://127.0.0.1:8283/` |
| `SEARCH_DISTANCE` | Filter low similarity results; only returns images with similarity >= (1-SEARCH_DISTANCE)×100% | `0.6` |
| `HELLO_MESSAGE` | Bot help message | See source code |

#### Run

```bash
# Foreground run (recommended for first run to scan QR code for login)
python run_wechatbot.py your_credential.json

# Background run (Linux only, Mac untested, Windows not supported)
nohup python run_wechatbot.py your_credential.json >/dev/null 2>&1 &
```

> Credential file path: `data/your_credential.json`
> Log file path: `data/your_credential.log`

### 💡 Usage

After the WeChat bot is online, send messages in chat:

| Action | Description |
|--------|-------------|
| Send text | Search related memes (returns results with similarity >40%) |
| Send image | Upload and auto-identify the meme |
| Send `/hello` | View usage instructions |

## Local File Sender

### Feature Description
Scan local directories and batch upload memes to sdt_assistant, with automatic channel-based classification.

### Requirements
- Python 3.10+
- Running sdt_assistant service
- Dependencies: `pip install httpx`

### Configuration
Configure in `local_file_sender.py`:

| Config | Description | Default |
|--------|-------------|---------|
| `API_BASE_URL` | sdt_assistant API URL | `http://localhost:8283` |
| `ADD_TIMEOUT` | Upload timeout in seconds | `300` |

### Input Directory
Place images or image folders in `data/local_sdt/{channel}/` directory:
- Single image: Put directly in `{channel}/` directory
- Image group: Put in `{channel}/{foldername}/` directory (uploaded as a group)

### Run
```bash
python local_file_sender.py
```

### Output
- Log file path: `data/local_file_sender.log`
- Successfully uploaded files are automatically deleted
- Failed files are moved to `data/local_sdt/{channel}/failure/` directory

### Processing Flow
1. Check sdt_assistant API availability
2. Scan all channel directories under `data/local_sdt/`
3. Verify file formats before upload
4. Delete local files after successful upload
5. Handle failures based on error type:
   - Client errors (unsupported format, etc.): delete files
   - Server errors (502/504, etc.): move to failure directory

### Supported Formats
BMP, JPEG, PNG, TIFF, WebP, HEIC


## 📁 Project Structure

```
sdt_bridge/
├── run_wechatbot.py        # WeChat bot main script
├── local_file_sender.py    # Local file uploader
├── requirements.txt        # Dependencies list
├── data/                   # Data directory
│   ├── xxx.json            # WeChat credential files
│   ├── xxx.json.log        # WeChat bot logs
│   ├── local_file_sender.log # Local uploader logs
│   └── local_sdt/          # Local meme storage
│       └── {channel}/
│           ├── xxx.jpg     # Single image
│           └── xxx/        # Image group folder
│               ├── 1.jpg
│               └── 2.jpg
└── README.md
```

## ⚠️ Notes

### WeChat Bot
- Ensure sdt_assistant service is running and accessible
- Keep WeChat credential files secure and do not share them
- Currently only supports single image identification and upload
- Image upload requires AI model calls (consumes quota)

### Local File Sender
- Ensure sdt_assistant service is running
- Failed uploads are automatically moved to failure directory on server errors

## 🔗 Related Projects

- [sdt_assistant](https://github.com/ruijieball/sdt_assistant) - Meme Assistant
- [wechatbot](https://github.com/corespeed-io/wechatbot) - WeChat iLink Bot SDK for OpenClaw/AI Agent

## Screenshot

![screenshot01](screenshot/screenshot01.jpg)

## 📄 License

MIT License