# 儿童识字小报生成系统

一个基于AI的儿童识字小报生成系统，专为5-9岁儿童设计，帮助他们通过有趣的图片和标签学习中文汉字。

## 功能特点

- 🎨 **AI生成图片**：使用Nano Banana Pro模型生成高质量的儿童友好插图
- 📚 **智能识字**：自动生成15-20个与主题相关的中文词汇，包含拼音标注
- 🎯 **场景丰富**：支持超市、医院、公园、学校、动物园等多种主题
- 🖼️ **A4竖版**：生成的图片适合打印和使用
- 🔒 **本地存储**：API密钥安全存储在浏览器本地

## 技术架构

- **后端**：Python FastAPI
- **前端**：纯HTML/CSS/JavaScript（无框架）
- **API**：Nano Banana Pro (Kie AI)

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 获取API密钥

访问 [Kie AI API密钥管理](https://kie.ai/api-key) 获取您的API密钥。

### 3. 启动后端服务

```bash
cd backend
uvicorn app.main:app --reload
```

服务将在 `http://localhost:8000` 启动。

### 4. 访问前端

打开浏览器访问 `http://localhost:8000`。

## 使用说明

1. **首次使用**：输入您的Nano Banana Pro API密钥
2. **选择主题**：从下拉菜单选择或输入自定义主题
3. **输入标题**：为识字小报起一个有趣的标题
4. **点击生成**：等待AI生成识字小报（通常需要30秒-2分钟）
5. **下载使用**：生成完成后可以下载PNG格式的图片

## 项目结构

```
names-pictures/
├── backend/               # 后端代码
│   ├── app/
│   │   ├── main.py       # FastAPI应用入口
│   │   ├── models.py     # 数据模型
│   │   ├── services/     # 业务逻辑
│   │   │   ├── prompt_generator.py  # 提示词生成
│   │   │   └── nano_banana_client.py # API客户端
│   │   └── routes/       # API路由
│   │       └── newspaper.py
│   └── requirements.txt  # Python依赖
├── frontend/             # 前端代码
│   ├── index.html       # 主页面
│   ├── css/
│   │   └── style.css    # 样式文件
│   └── js/
│       └── app.js       # 前端逻辑
├── ai-docs/             # AI文档
│   ├── prompt.md        # 提示词模板
│   └── api-nona-bana-pro.md  # API文档
└── README.md
```

## API说明

### 生成识字小报

```http
POST /api/v1/generate
Content-Type: application/json

{
    "theme": "超市",
    "title": "快乐的超市",
    "api_key": "YOUR_API_KEY"
}
```

返回：
```json
{
    "success": true,
    "task_id": "uuid",
    "message": "任务已开始"
}
```

### 查询任务状态

```http
GET /api/v1/status/{task_id}
```

返回：
```json
{
    "task_id": "uuid",
    "status": "completed",
    "progress": 100,
    "message": "生成完成！",
    "result_url": "https://..."
}
```

## 开发说明

### 添加新主题

在 `backend/app/services/prompt_generator.py` 的 `theme_vocabulary` 字典中添加新主题：

```python
"新主题": {
    "characters": [("pinyin", "汉字"), ...],
    "facilities": [("pinyin", "汉字"), ...],
    "items": [("pinyin", "汉字"), ...],
    "environment": [("pinyin", "汉字"), ...]
}
```

### 自定义提示词模板

修改 `ai-docs/prompt.md` 文件来调整生成图片的风格和内容。

## 部署建议

### Docker部署

```dockerfile
FROM python:3.9

WORKDIR /app

# 安装后端依赖
COPY backend/requirements.txt .
RUN pip install -r requirements.txt

# 复制代码
COPY . .

# 启动服务
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 生产环境注意事项

1. 使用HTTPS
2. 设置适当的CORS策略
3. 添加速率限制
4. 使用数据库替换内存存储
5. 实现用户认证（如需要）

## 注意事项

1. **生成时间**：图片生成可能需要30秒到2分钟，请耐心等待
2. **API限制**：注意API调用频率和配额限制
3. **内容审核**：生成的内容由AI产生，使用前请审核内容是否适合儿童
4. **网络要求**：需要稳定的网络连接调用API

## 许可证

本项目仅供学习和个人使用。

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请通过Issue联系我们。