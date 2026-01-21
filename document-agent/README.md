# Document Agent - AI 문서 처리 시스템

공공·기업 내부 문서를 업로드하면, 요약·비교·질문응답·보고서 초안까지 자동으로 생성하는 AI 에이전트

## 주요 기능

### 🤖 AI 기능
- **자동 요약**: 긴 문서를 핵심 내용만 추출
- **문서 비교**: 두 문서의 차이점과 공통점 분석
- **질문 응답**: 문서 내용 기반 Q&A
- **보고서 생성**: 여러 문서를 분석하여 보고서 초안 작성

### 📄 지원 파일 형식
- PDF (.pdf)
- Word 문서 (.docx)
- 텍스트 파일 (.txt)
- Excel 파일 (.xlsx)

### 🔐 보안
- JWT 기반 인증
- 사용자별 문서 격리
- 안전한 파일 저장

## 기술 스택

### Backend
- **FastAPI**: 고성능 Python 웹 프레임워크
- **SQLAlchemy**: ORM 및 데이터베이스 관리
- **Chroma**: 벡터 데이터베이스 (로컬)
- **OpenAI/Anthropic**: LLM 통합
- **PyPDF2, python-docx**: 문서 처리

### Frontend
- **React**: UI 프레임워크
- **Vite**: 빌드 도구
- **TailwindCSS**: 스타일링
- **React Router**: 라우팅
- **Axios**: API 통신

## 설치 및 실행

### Backend 설정

1. 가상환경 생성 및 활성화:
```bash
cd backend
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
```

`.env` 파일을 열고 다음 항목 설정:
- `SECRET_KEY`: JWT 토큰 시크릿 키
- `OPENAI_API_KEY` 또는 `ANTHROPIC_API_KEY`: LLM API 키

4. 서버 실행:
```bash
python -m app.main
```

백엔드 API: http://localhost:8000
API 문서: http://localhost:8000/docs

### Frontend 설정

1. 패키지 설치:
```bash
cd frontend
npm install
```

2. 개발 서버 실행:
```bash
npm run dev
```

프론트엔드: http://localhost:3000

## 프로젝트 구조

```
document-agent/
├── backend/
│   ├── app/
│   │   ├── api/          # API 엔드포인트
│   │   ├── core/         # 핵심 설정 (DB, 보안)
│   │   ├── models/       # 데이터베이스 모델
│   │   ├── services/     # 비즈니스 로직
│   │   └── main.py       # FastAPI 앱
│   ├── uploads/          # 업로드된 파일
│   ├── chroma_db/        # 벡터 DB 저장소
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── pages/        # React 페이지
    │   ├── contexts/     # Context API
    │   ├── api.js        # API 클라이언트
    │   └── App.jsx
    └── package.json
```

## 사용 방법

1. **회원가입/로그인**: 계정 생성 후 로그인
2. **문서 업로드**: 드래그 앤 드롭으로 문서 업로드
3. **문서 요약**: 업로드된 문서의 요약 버튼 클릭
4. **질문하기**: 문서 선택 후 질문 입력
5. **보고서 생성**: 여러 문서 선택 후 보고서 타입 선택

## API 엔드포인트

### 인증
- `POST /api/auth/register` - 회원가입
- `POST /api/auth/login` - 로그인
- `GET /api/auth/me` - 현재 사용자 정보

### 문서
- `POST /api/documents/upload` - 문서 업로드
- `GET /api/documents/` - 문서 목록
- `GET /api/documents/{id}` - 문서 상세
- `DELETE /api/documents/{id}` - 문서 삭제

### AI 기능
- `POST /api/documents/summarize` - 문서 요약
- `POST /api/documents/compare` - 문서 비교
- `POST /api/documents/question` - 질문 답변
- `POST /api/documents/generate-report` - 보고서 생성

## 라이선스

MIT License
