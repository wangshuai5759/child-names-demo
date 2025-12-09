import asyncio
import httpx
from typing import Optional, Dict, Any
import json
import logging

logger = logging.getLogger(__name__)

class NanoBananaProClient:
    """Nano Banana Pro API客户端"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.kie.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    async def create_task(self, prompt: str, aspect_ratio: str = "2:3", resolution: str = "4K", output_format: str = "png") -> Optional[str]:
        """
        创建图片生成任务

        Args:
            prompt: 生成提示词
            aspect_ratio: 图片宽高比，默认"2:3"（A4竖版）
            resolution: 分辨率，默认"4K"
            output_format: 输出格式，默认"png"

        Returns:
            任务ID，失败返回None
        """
        url = f"{self.base_url}/jobs/createTask"

        payload = {
            "model": "nano-banana-pro",
            "input": {
                "prompt": prompt,
                "aspect_ratio": aspect_ratio,
                "resolution": resolution,
                "output_format": output_format,
                "image_input": []
            }
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=self.headers)
                response.raise_for_status()

                data = response.json()
                if data.get("code") == 200:
                    task_id = data.get("data", {}).get("taskId")
                    logger.info(f"Task created successfully: {task_id}")
                    return task_id
                else:
                    logger.error(f"Failed to create task: {data.get('msg')}")
                    return None

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error creating task: {e}")
            return None
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return None

    async def check_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        查询任务状态

        Args:
            task_id: 任务ID

        Returns:
            任务状态信息，失败返回None
        """
        url = f"{self.base_url}/jobs/recordInfo"
        params = {"taskId": task_id}

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params, headers=self.headers)
                response.raise_for_status()

                data = response.json()
                if data.get("code") == 200:
                    return data.get("data", {})
                else:
                    logger.error(f"Failed to check status: {data.get('msg')}")
                    return None

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error checking status: {e}")
            return None
        except Exception as e:
            logger.error(f"Error checking status: {e}")
            return None

    async def wait_for_completion(self, task_id: str, timeout: int = 600, poll_interval: int = 5) -> Optional[str]:
        """
        等待任务完成并返回结果URL

        Args:
            task_id: 任务ID
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）

        Returns:
            图片URL，失败返回None
        """
        start_time = asyncio.get_event_loop().time()

        while True:
            # 检查超时
            current_time = asyncio.get_event_loop().time()
            if current_time - start_time > timeout:
                logger.error(f"Task {task_id} timeout after {timeout} seconds")
                return None

            # 查询状态
            status_info = await self.check_status(task_id)
            if not status_info:
                return None

            state = status_info.get("state", "unknown")
            logger.info(f"Task {task_id} status: {state}")

            if state == "success":
                # 解析结果
                result_json = status_info.get("resultJson", "{}")
                try:
                    result = json.loads(result_json)
                    result_urls = result.get("resultUrls", [])
                    if result_urls:
                        logger.info(f"Task {task_id} completed, result URL: {result_urls[0]}")
                        return result_urls[0]
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse result JSON for task {task_id}")
                    return None

            elif state == "fail":
                fail_msg = status_info.get("failMsg", "Unknown error")
                logger.error(f"Task {task_id} failed: {fail_msg}")
                return None

            # 等待后继续轮询
            await asyncio.sleep(poll_interval)

    async def generate_image(self, prompt: str, aspect_ratio: str = "2:3", resolution: str = "4K") -> Optional[str]:
        """
        生成图片的完整流程

        Args:
            prompt: 生成提示词
            aspect_ratio: 图片宽高比
            resolution: 分辨率

        Returns:
            图片URL，失败返回None
        """
        # 创建任务
        task_id = await self.create_task(prompt, aspect_ratio, resolution)
        if not task_id:
            return None

        # 等待完成
        image_url = await self.wait_for_completion(task_id)
        return image_url