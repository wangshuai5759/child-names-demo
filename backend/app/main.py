from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from .routes import newspaper

# 创建FastAPI应用实例
app = FastAPI(
    title="儿童识字小报生成系统",
    description="一个基于AI的儿童识字小报生成系统",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册API路由
app.include_router(newspaper.router, prefix="/api/v1", tags=["newspaper"])

# 挂载静态文件（用于服务前端）
# 注意：放在API路由之后，避免覆盖API路由
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend"))
print(f"Frontend path: {frontend_path}")
print(f"Frontend exists: {os.path.exists(frontend_path)}")
if os.path.exists(frontend_path):
    # 创建一个新的StaticFiles实例，不覆盖根路径
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/")
    async def read_index():
        """Serve index.html"""
        from fastapi.responses import FileResponse
        return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)