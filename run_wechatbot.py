#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import logging
import sys
from wechatbot import WeChatBot
import httpx

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data")
SDT_ASSISTANT_URL = "http://127.0.0.1:8283/"
SDT_ASSISTANT_ADD_URL = SDT_ASSISTANT_URL + "add"
SDT_ASSISTANT_SEARCH_URL = SDT_ASSISTANT_URL + "search"
SDT_ASSISTANT_UPDATE_METADATA_URL = SDT_ASSISTANT_URL + "update-metadata"
# 搜索过滤相似度过低的素材，只返回图片的相似度在 (1-SEARCH_DISTANCE) * 100% 以上的素材，
# 若设定为0.6，则返回相似度在40%以上的素材，含40%相似度
SEARCH_DISTANCE = 0.6
HELLO_MESSAGE = """使用说明
1. 向机器人发送关键词或语句，返回相关沙雕图
2. 向机器人发送单张沙雕图，自动识别沙雕图内容并保存，供下次搜索用
3. 发送 /hello 查询使用说明和测试机器人是否在线。若无回复则是机器人离线
4. 偶尔会有ai识别失败导致沙雕图无法上传，请重试，若多次重试都失败请联系管理员修复
5. 关键词搜索沙雕图通常在5秒内返回结果，上传沙雕图ai识别需要2-3分钟完成
6. 关键词搜索沙雕图免费，上传沙雕图ai识别需调用大模型（要钱），请大家精选沙雕图后再上传"""

logger = logging.getLogger(__name__)

os.makedirs(DATA_PATH, exist_ok=True)



def run_wechatbot(cred_file: str):

    bot = WeChatBot(cred_path = cred_file)


    async def sdt_search(text: str) -> tuple[list, int]:

        # 发起search请求
        try:
            params = {"text": text}
            
            async with httpx.AsyncClient() as client:
                response_search = await client.get(SDT_ASSISTANT_SEARCH_URL, params = params)
            
            logger.info(f"sdt_search返回状态码: {response_search.status_code}")
            logger.debug(f"sdt_search返回内容: {response_search.text}")
        except Exception as e:
            logger.warning("发起search请求出错")
            logger.debug(e)

            return [], -1

        # 解析服务端返回json
        try:
            response_result = json.loads(response_search.text)
        except Exception as e:
            logger.warning("json解析出错")
            logger.debug(e)
            return [], -1
        
        # 获取distances<=SEARCH_DISTANCE的文件列表
        # chromadb返回的结果的每一项(ids/distances/metadatas等)结果为list[list[ids]]的二维数组，需要特殊处理二维数组
        file_url_list= []
        try:
            for i in range(0, len(response_result["ids"][0])):
                if response_result["distances"][0][i] <= SEARCH_DISTANCE:
                    # url路径示例: /uploads/{id}/{filename}
                    for file_name in response_result["metadatas"][0][i]["file_names"]:
                        file_url = f"{SDT_ASSISTANT_URL}uploads/{response_result['ids'][0][i]}/{file_name}"
                        file_url_list.append(file_url)
        except Exception as e:
            logger.warning("获取url列表出错")
            logger.debug(f"response_result: \n{response_result}")
            logger.debug(e)
            return [], -1

        # 下载文件bytes至内存
        result = []
        try:
            for url in file_url_list:
                response_img = httpx.get(url)
                result.append(response_img.content)
        except Exception as e:
            logger.warning("下载文件bytes至内存出错")
            logger.debug(e)
            return[], -1

        return result, 0


    async def sdt_add(file_bytes: list[bytes], file_names: list[str | None], formats: list[str | None]) -> int:

        if len(file_bytes) == 0:
            return -1

        files = []

        for i in range(0,len(file_bytes)):
            if file_names[i] == None:
                file_names[i] = "unknow"
            if formats[i] == None:
                # 随便写一个格式，后端会再检查的
                formats[i] = "image/jpeg"
            files.append(("user_files", (file_names[i], file_bytes[i], formats[i])))

        try:
            async with httpx.AsyncClient() as client1:
                response_add = await client1.post(SDT_ASSISTANT_ADD_URL, files = files, timeout = 310)

            logger.info(f"sdt_add返回状态码: {response_add.status_code}")
            logger.debug(f"sdt_add返回内容: {response_add.text}")

            if response_add.status_code == 200:
                # 为刚添加的素材补充添加source数据
                source = os.path.basename(cred_file).split(".json")[0]
                response_add_json = json.loads(response_add.text)
                if response_add_json.get("add_id", "") != "":
                    payload = {"id": response_add_json["add_id"], "metadata_name": "source", "metadata_value": source}
                    logger.debug(f"update-metadata请求payload: {payload}")
                    async with httpx.AsyncClient() as client2:
                        await client2.post(SDT_ASSISTANT_UPDATE_METADATA_URL, json = payload)
                err_code = 0
                
            else:
                err_code = -1

        except Exception as e:

            logger.warning("发起add请求出错")
            logger.debug(e)
            err_code = -1

        return err_code


    @bot.on_message
    async def handle(msg):
        if msg.type == "text" and msg.text == "/hello":
            await bot.reply(msg, HELLO_MESSAGE)
            return 
        if msg.type == "text":
            logger.info("收到文本消息")
            await bot.send_typing(msg.user_id)
            img_bytes_list, err_code = await sdt_search(msg.text)
            await bot.stop_typing(msg.user_id)
            if img_bytes_list != [] and err_code == 0:
                await bot.reply(msg, "搜到以下相似度高于40%的图片")
                for img_bytes in img_bytes_list:
                    await bot.reply_media(msg, {"image": img_bytes})
                await bot.reply(msg, "搜索结果发送完成")
            elif err_code == 0:
                await bot.reply(msg, "未找到相关图片")
            else:
                await bot.reply(msg, "查询错误请联系管理员")
        elif msg.type == "image":
            logger.info("收到图片消息")
            await bot.send_typing(msg.user_id)
            media = await bot.download(msg)
            err_code = -1
            if media:
                err_code = await sdt_add([media.data], [media.file_name], [media.format])
            await bot.stop_typing(msg.user_id)
            if err_code == 0:
                await bot.reply(msg, "添加成功")
            else:
                await bot.reply(msg, "添加失败请重试或联系管理员")
        else:
            await bot.reply(msg, "暂不支持此格式")


    bot.run()


def _ensure_logging_configured(log_file) -> None:
    """确保 logging 已配置，如果没有则使用默认配置"""
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(stream_handler)
        root_logger.addHandler(file_handler)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        exit()
    cred_json = sys.argv[1]
    log_file = os.path.join(DATA_PATH, cred_json + ".log")
    _ensure_logging_configured(log_file)
    cred_file = os.path.join(DATA_PATH, cred_json)
    run_wechatbot(cred_file)
