from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
import asyncio
import uuid
import logging

from ..models import GenerateRequest, GenerateResponse, TaskInfo, TaskStatus, task_storage
from ..services.prompt_generator import PromptGenerator
from ..services.nano_banana_client import NanoBananaProClient

logger = logging.getLogger(__name__)
router = APIRouter()

# 初始化提示词生成器
prompt_generator = PromptGenerator()

@router.post("/generate", response_model=GenerateResponse)
async def generate_newspaper(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    生成儿童识字小报
    """
    try:
        # 生成任务ID
        task_id = str(uuid.uuid4())

        # 初始化任务状态
        task_storage[task_id] = TaskInfo(
            task_id=task_id,
            status=TaskStatus.PENDING,
            message="任务已创建，准备生成提示词..."
        )

        # 添加后台任务
        background_tasks.add_task(
            generate_newspaper_background,
            task_id,
            request.theme,
            request.title,
            request.api_key
        )

        return GenerateResponse(
            success=True,
            task_id=task_id,
            message="任务已开始，请使用task_id查询进度"
        )

    except Exception as e:
        logger.error(f"Error generating newspaper: {e}")
        raise HTTPException(status_code=500, detail="生成失败")

async def generate_newspaper_background(task_id: str, theme: str, title: str, api_key: str):
    """
    后台任务：生成识字小报
    """
    try:
        # 更新状态：生成提示词
        task_storage[task_id].status = TaskStatus.PROCESSING
        task_storage[task_id].progress = 10
        task_storage[task_id].message = "正在生成AI绘画提示词..."

        # 生成提示词
        prompt = prompt_generator.fill_template(theme, title)
        logger.info(f"Generated prompt for task {task_id}")

        # 更新状态：准备生成图片
        task_storage[task_id].progress = 30
        task_storage[task_id].message = "提示词生成完成，正在创建图片生成任务..."

        # 创建API客户端
        client = NanoBananaProClient(api_key)

        # 创建图片生成任务
        api_task_id = await client.create_task(
            prompt=prompt,
            aspect_ratio="2:3",  # A4竖版
            resolution="4K"
        )

        if not api_task_id:
            task_storage[task_id].status = TaskStatus.FAILED
            task_storage[task_id].error_message = "创建图片生成任务失败，请检查API密钥"
            return

        # 更新状态：等待生成
        task_storage[task_id].progress = 50
        task_storage[task_id].message = "图片生成任务已创建，正在等待AI生成..."

        # 等待生成完成
        image_url = await client.wait_for_completion(api_task_id)

        if image_url:
            # 成功
            task_storage[task_id].status = TaskStatus.COMPLETED
            task_storage[task_id].progress = 100
            task_storage[task_id].message = "生成完成！"
            task_storage[task_id].result_url = image_url
            logger.info(f"Task {task_id} completed successfully")
        else:
            # 失败
            task_storage[task_id].status = TaskStatus.FAILED
            task_storage[task_id].error_message = "图片生成失败，请重试"
            logger.error(f"Task {task_id} failed")

    except Exception as e:
        logger.error(f"Error in background task {task_id}: {e}")
        task_storage[task_id].status = TaskStatus.FAILED
        task_storage[task_id].error_message = str(e)

@router.get("/status/{task_id}", response_model=TaskInfo)
async def get_task_status(task_id: str):
    """
    查询任务状态
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="任务不存在")

    return task_storage[task_id]

@router.get("/result/{task_id}")
async def get_task_result(task_id: str):
    """
    获取任务结果
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="任务不存在")

    task = task_storage[task_id]

    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="任务尚未完成")

    if not task.result_url:
        raise HTTPException(status_code=404, detail="结果图片不存在")

    return {
        "task_id": task_id,
        "image_url": task.result_url,
        "theme": task_storage[task_id].get("theme", ""),
        "title": task_storage[task_id].get("title", ""),
    }

@router.delete("/task/{task_id}")
async def delete_task(task_id: str):
    """
    删除任务（清理内存）
    """
    if task_id not in task_storage:
        raise HTTPException(status_code=404, detail="任务不存在")

    del task_storage[task_id]
    return {"success": True, "message": "任务已删除"}

@router.get("/tasks")
async def list_tasks():
    """
    列出所有任务（仅用于调试，生产环境应移除）
    """
    tasks = []
    for task_id, task in task_storage.items():
        tasks.append({
            "task_id": task_id,
            "status": task.status,
            "progress": task.progress,
            "message": task.message
        })
    return {"tasks": tasks}