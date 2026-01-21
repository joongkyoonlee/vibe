from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .core.database import engine, Base
from .core.config import settings
from .api import auth, documents
import os

# 필수 디렉토리 생성
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.CHROMA_DB_DIR, exist_ok=True)

# 데이터베이스 테이블 생성
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Document Agent API",
    description="공공·기업 내부 문서 처리 AI 에이전트",
    version="1.0.0"
)

# CORS 설정 (반드시 라우터 등록 전에)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=7200,
)

# 라우터 등록
app.include_router(auth.router, prefix="/api")
app.include_router(documents.router, prefix="/api")

# Explicit OPTIONS handlers
@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    return JSONResponse(status_code=200)

@app.get("/")
def root():
    return {"message": "Document Agent API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
