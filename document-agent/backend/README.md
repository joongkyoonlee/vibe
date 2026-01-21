"""
Document Agent API - 시작 가이드
====================================

## 설치

1. 가상환경 생성 및 활성화:
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

2. 패키지 설치:
```bash
pip install -r requirements.txt
```

3. 환경 변수 설정:
```bash
cp .env.example .env
# .env 파일을 열고 필요한 값 수정
```

## 실행

```bash
cd backend
python -m app.main
```

또는:
```bash
uvicorn app.main:app --reload
```

API 문서: http://localhost:8000/docs

## 주요 기능

### 1. 인증 (Authentication)
- POST /api/auth/register - 회원가입
- POST /api/auth/login - 로그인
- GET /api/auth/me - 내 정보 조회

### 2. 문서 처리 (Documents)
- POST /api/documents/upload - 문서 업로드
- GET /api/documents/ - 문서 목록
- GET /api/documents/{id} - 문서 상세
- DELETE /api/documents/{id} - 문서 삭제

### 3. AI 기능
- POST /api/documents/summarize - 문서 요약
- POST /api/documents/compare - 문서 비교
- POST /api/documents/question - 질문 답변
- POST /api/documents/generate-report - 보고서 생성

## 지원 파일 형식

- PDF (.pdf)
- Word (.docx)
- Text (.txt)
- Excel (.xlsx)

## 필수 설정

.env 파일에 다음 항목 설정 필요:
- OPENAI_API_KEY 또는 ANTHROPIC_API_KEY (LLM 사용)
- SECRET_KEY (JWT 토큰 생성)
- DATABASE_URL (데이터베이스 연결)
"""
