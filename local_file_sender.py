#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扫描本地磁盘沙雕图，上传至沙雕图小助手
"""

import os
import logging
import shutil
from pathlib import Path
import httpx
from urllib.parse import urljoin

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "data", "local_file_sender.log")
LOCAL_SDT_FOLDER = os.path.join(BASE_DIR, "data", "local_sdt")
os.makedirs(LOCAL_SDT_FOLDER, exist_ok=True)

# 沙雕图小助理URL
API_BASE_URL = "http://localhost:8283"
# 沙雕图小助理上传超时时间
ADD_TIMEOUT = 300

# Supported image formats
SUPPORTED_FORMATS = {
    ".bmp", ".jpeg", ".jpg", ".png", 
    ".tiff", ".tif", ".webp", ".heic"
}
MIME_TYPES = {
    ".bmp": "image/bmp",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".tiff": "image/tiff",
    ".tif": "image/tiff",
    ".webp": "image/webp",
    ".heic": "image/heic"
}

logger = logging.getLogger(__name__)


def _ensure_logging_configured(log_file) -> None:
    """确保 logging 已配置，如果没有则使用默认配置"""
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(stream_handler)
        root_logger.addHandler(file_handler)


def check_api_status() -> bool:
    """检查API状态，访问/status接口确认服务可用
    
    Returns:
        bool: True表示服务可用，False表示不可用
    """
    try:
        response = httpx.get(
            urljoin(API_BASE_URL, "/status"),
            timeout=10.0
        )
        if response.status_code == 200:
            logger.info("API status check successful")
            return True
        else:
            logger.error(f"API status check failed with status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        logger.error(f"API status check failed with exception: {e}")
        return False

def is_supported_format(file_path: str) -> bool:
    """检查文件是否为支持的格式"""
    ext = Path(file_path).suffix.lower()
    return ext in SUPPORTED_FORMATS


def list_channel() -> list[str]:
    """列出所有渠道目录"""
    channels = []
    try:
        for item in os.listdir(LOCAL_SDT_FOLDER):
            item_path = os.path.join(LOCAL_SDT_FOLDER, item)
            if os.path.isdir(item_path) and item != "failure":
                channels.append(item)
    except FileNotFoundError:
        logger.warning(f"Local SDT folder not found: {LOCAL_SDT_FOLDER}")
    return channels


def get_items_to_process(channel: str) -> list[str]:
    """获取需要处理的项目列表（文件或目录），忽略failure目录"""
    channel_path = os.path.join(LOCAL_SDT_FOLDER, channel)
    items_to_process = []
    
    # 如果是failure目录， skip it
    if channel == "failure":
        return items_to_process
        
    try:
        for item in os.listdir(channel_path):
            item_path = os.path.join(channel_path, item)
            
            # 跳过failure目录
            if os.path.isdir(item_path) and item == "failure":
                continue
                
            items_to_process.append(item_path)
    except FileNotFoundError:
        logger.warning(f"Channel directory not found: {channel_path}")
        
    return items_to_process


def collect_valid_files_from_directory(dir_path: str) -> tuple[bool, list[str]]:
    """从目录中收集文件并验证是否全部为支持格式
    
    Returns:
        tuple[is_valid: bool, files_list: list[str]]
        - is_valid为True表示目录内所有文件都是支持格式
        - is_valid为False表示存在不支持格式的文件
    """
    all_files = []
    unsupported_files = []
    
    for root, _, files in os.walk(dir_path):
        for file in files:
            file_path = os.path.join(root, file)
            all_files.append(file_path)
            if not is_supported_format(file_path):
                unsupported_files.append(file_path)
    
    if unsupported_files:
        logger.warning(f"Directory {dir_path} contains unsupported format files: {unsupported_files}")
        return False, []
    else:
        return True, all_files


def create_failure_dir(channel: str) -> str:
    """创建failure目录并返回路径"""
    channel_path = os.path.join(LOCAL_SDT_FOLDER, channel)
    failure_dir = os.path.join(channel_path, "failure")
    os.makedirs(failure_dir, exist_ok=True)
    return failure_dir


def upload_files_to_api(file_paths: list[str]) -> tuple[bool, str, dict]:
    """
    上传文件列表到API（一次上传多个文件作为一组）
    
    Returns:
        tuple[success: bool, add_id: str, response_data: dict]
    """
    if not file_paths:
        return False, "", {"error": "No files to upload"}
        
    files_to_close = []
    try:
        files = []
        for file_path in file_paths:
            file_handle = open(file_path, "rb")
            files_to_close.append(file_handle)
            # 获取文件扩展名并映射到MIME类型
            ext = Path(file_path).suffix.lower()
            mime_type = MIME_TYPES.get(ext, "image/jpeg")
            
            files.append(("user_files", (os.path.basename(file_path), file_handle, mime_type)))
        
        response = httpx.post(
            urljoin(API_BASE_URL, "/add"),
            files=files,
            timeout=ADD_TIMEOUT
        )
            
        if response.status_code == 200:
            response_data = response.json()
            add_id = response_data.get("add_id", "")
            return True, add_id, response_data
        else:
            logger.error(f"Upload failed with status {response.status_code}: {response.text}")
            return False, "", {"status_code": response.status_code, "text": response.text}
            
    except Exception as e:
        logger.error(f"Exception during upload: {e}")
        return False, "", {"exception": str(e)}
    finally:
        # 确保所有文件句柄都被关闭
        for file_handle in files_to_close:
            try:
                file_handle.close()
            except:
                pass


def update_metadata(add_id: str, channel: str) -> bool:
    """更新素材的metadata，添加source信息"""
    try:
        metadata_payload = {
            "id": add_id,
            "metadata_name": "source",
            "metadata_value": channel
        }
        response = httpx.post(
            urljoin(API_BASE_URL, "/update-metadata"),
            json=metadata_payload,
            timeout=10.0
        )
        
        if response.status_code == 200:
            return True
        else:
            logger.error(f"Metadata update failed with status {response.status_code}: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Exception during metadata update: {e}")
        return False


def del_success_sdt(item_path: str) -> bool:
    """删除成功处理的文件或目录"""
    try:
        if os.path.isfile(item_path):
            os.remove(item_path)
            logger.info(f"Deleted successfully processed file: {item_path}")
        elif os.path.isdir(item_path):
            shutil.rmtree(item_path)
            logger.info(f"Deleted successfully processed directory: {item_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to delete {item_path}: {e}")
        return False


def move_failure_sdt(item_path: str, channel: str) -> bool:
    """移动处理失败的文件到failure目录"""
    try:
        failure_dir = create_failure_dir(channel)
        filename = os.path.basename(item_path)
        destination = os.path.join(failure_dir, filename)
        
        # Handle filename conflicts
        counter = 1
        original_destination = destination
        while os.path.exists(destination):
            if os.path.isdir(original_destination):
                destination = f"{original_destination}_{counter}"
            else:
                name, ext = os.path.splitext(original_destination)
                destination = f"{name}_{counter}{ext}"
            counter += 1
            
        if os.path.isfile(item_path):
            shutil.move(item_path, destination)
        elif os.path.isdir(item_path):
            shutil.move(item_path, destination)
            
        logger.info(f"Moved failed file to: {destination}")
        return True
    except Exception as e:
        logger.error(f"Failed to move {item_path} to failure directory: {e}")
        return False


def process_item(item_path: str, channel: str) -> tuple[bool, bool]:
    """处理单个项目（文件或目录）
    
    Returns:
        tuple[success: bool, is_failure: bool]
        - success: 是否成功处理
        - is_failure: 是否需要计入failure统计（服务器错误才计入）
    """
    if os.path.isfile(item_path):
        # 处理单个文件
        if not is_supported_format(item_path):
            logger.warning(f"Unsupported file format, deleting: {item_path}")
            del_success_sdt(item_path)
            return True, False  # 成功清理，不算failure
        
        # 上传单个文件
        success, add_id, response_data = upload_files_to_api([item_path])
        
    elif os.path.isdir(item_path):
        # 处理目录
        is_valid, valid_files = collect_valid_files_from_directory(item_path)
        if not is_valid:
            # 目录包含不支持格式，按客户端错误处理
            logger.warning(f"Directory contains unsupported formats, deleting: {item_path}")
            del_success_sdt(item_path)
            return True, False  # 成功清理，不算failure
        
        if not valid_files:
            # 目录为空
            logger.warning(f"Empty directory, deleting: {item_path}")
            del_success_sdt(item_path)
            return True, False
        
        # 上传目录内所有文件作为一组
        success, add_id, response_data = upload_files_to_api(valid_files)
        
    else:
        # 非文件非目录，跳过
        logger.warning(f"Unexpected item type, skipping: {item_path}")
        return True, False
    
    # 处理上传结果
    if success:
        # 更新metadata
        metadata_success = update_metadata(add_id, channel)
        if not metadata_success:
            logger.warning(f"Metadata update failed for {add_id}, but files were uploaded successfully")
        
        # 删除原始文件/目录
        del_success_sdt(item_path)
        logger.info(f"Successfully processed: {item_path} -> ID: {add_id}")
        return True, False
        
    else:
        # 处理不同类型的错误
        status_code = response_data.get("status_code")
        if status_code in [400, 413, 422]:
            # 客户端错误 - 删除文件
            logger.warning(f"Client error ({status_code}), deleting item: {item_path}")
            del_success_sdt(item_path)
            return True, False  # 成功清理，不算failure
        elif status_code in [502, 504]:
            # 服务器错误 - 移动到failure目录
            logger.warning(f"Server error ({status_code}), moving to failure: {item_path}")
            move_failure_sdt(item_path, channel)
            return False, True  # 失败且需要计入failure
        else:
            # 其他错误 - 移动到failure目录
            logger.error(f"Unexpected error processing {item_path}: {response_data}")
            move_failure_sdt(item_path, channel)
            return False, True  # 失败且需要计入failure


def upload_sdt(channel: str) -> tuple[int, int]:
    """
    上传指定渠道的素材
    
    Returns:
        tuple[success_count, failure_count]
    """
    success_count = 0
    failure_count = 0
    
    items_to_process = get_items_to_process(channel)
    logger.info(f"{channel}中发现{len(items_to_process)}个待处理素材")
    
    for item_path in items_to_process:
        # Check if item exists (might have been processed already)
        if not os.path.exists(item_path):
            continue
        logger.info(f"正在处理{item_path}")
        success, is_failure = process_item(item_path, channel)
        if success:
            success_count += 1
        if is_failure:
            failure_count += 1
                
    return success_count, failure_count


def main():
    # 首先检查API状态
    if not check_api_status():
        logger.error("未检测到沙雕图小助理，退出执行")
        return
    channels = list_channel()
    if not channels:
        logger.info("No channels found to process")
        return
        
    for channel in channels:
        logger.info(f"正在处理{channel}中的素材")
        success, failure = upload_sdt(channel)
        logger.warning(f"成功上传{success}个素材;{failure}个上传失败素材已移入failed文件夹")

if __name__ == "__main__":
    _ensure_logging_configured(LOG_FILE)
    main()