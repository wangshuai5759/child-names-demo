from pydantic import BaseModel
from typing import Optional, Dict, Any
from enum import Enum
import uuid

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class GenerateRequest(BaseModel):
    theme: str
    title: str
    api_key: str

class TaskInfo(BaseModel):
    task_id: str
    status: TaskStatus
    progress: int = 0
    message: str = ""
    result_url: Optional[str] = None
    error_message: Optional[str] = None

class GenerateResponse(BaseModel):
    success: bool
    task_id: Optional[str] = None
    message: str

# 内存存储任务状态（生产环境应使用数据库）
task_storage: Dict[str, TaskInfo] = {}