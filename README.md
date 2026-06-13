# Mini-OpenClaw

基于文件系统记忆的轻量级 AI Agent 系统。

## 快速开始

### 后端

```bash
cd backend
cp .env.example .env
# 编辑 .env 填入你的 DeepSeek API Key
pip install -r requirements.txt
python app.py
```

后端运行在 http://localhost:8002

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:3000

## 项目结构

```
mini-openclaw/
├── backend/          # FastAPI + LangGraph Agent
│   ├── app.py        # 入口
│   ├── tools/        # 5 个核心工具
│   ├── graph/        # Agent 编排
│   ├── skills/       # Agent Skills
│   ├── memory/       # 长期记忆
│   ├── workspace/    # System Prompts
│   └── routers/      # API 路由
├── frontend/         # Next.js 14 前端
│   └── src/
│       ├── components/
│       ├── lib/
│       └── types/
└── README.md
```

## API 文档

启动后端后访问 http://localhost:8002/docs 查看 Swagger 文档。
