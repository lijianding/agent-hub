from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 导入路由
from src.api.endpoints import views, stored_procedures, validation, upload, query, dict as dict_endpoint

app = FastAPI(
    title="MCP Server - SQL Server View Generator",
    description="Automatically generate SQL Server views and stored procedures based on interface documents and data dictionaries",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(views.router, prefix="/api/views", tags=["views"])
app.include_router(stored_procedures.router, prefix="/api/stored-procedures", tags=["stored-procedures"])
app.include_router(validation.router, prefix="/api/validation", tags=["validation"])
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(query.router, prefix="/api/query", tags=["query"])
app.include_router(dict_endpoint.router)

@app.get("/")
async def root():
    return {"message": "Welcome to MCP Server", "version": "1.0.0", "docs": "/docs"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)