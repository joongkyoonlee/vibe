from typing import List, Dict, Optional
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from ..core.config import settings


class LLMService:
    """LLM Integration Service for document processing tasks"""
    
    def __init__(self, provider: str = "openai"):
        self.provider = provider
        if provider == "openai" and settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = "gpt-4-turbo-preview"
        elif provider == "anthropic" and settings.ANTHROPIC_API_KEY:
            self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
            self.model = "claude-3-sonnet-20240229"
        else:
            self.client = None
            self.model = None
    
    async def summarize(self, text: str) -> str:
        """Generate a summary of the document"""
        if not self.client:
            return "LLM service not configured. Please set API keys in .env file."
        
        prompt = f"""다음 문서를 요약해주세요. 핵심 내용을 간결하고 명확하게 정리해주세요.

문서 내용:
{text[:4000]}  # Limit text length

요약:"""
        
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "당신은 문서 요약 전문가입니다. 핵심 내용을 간결하게 요약합니다."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            return response.content[0].text
    
    async def compare_documents(self, text1: str, text2: str, filename1: str, filename2: str) -> str:
        """Compare two documents and highlight differences"""
        if not self.client:
            return "LLM service not configured. Please set API keys in .env file."
        
        prompt = f"""다음 두 문서를 비교하고 차이점을 분석해주세요.

[문서 1: {filename1}]
{text1[:3000]}

[문서 2: {filename2}]
{text2[:3000]}

다음 항목을 포함하여 비교 분석을 제공해주세요:
1. 주요 차이점
2. 공통점
3. 각 문서의 고유한 내용
4. 종합 의견

비교 분석:"""
        
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "당신은 문서 비교 분석 전문가입니다."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            return response.content[0].text
    
    async def answer_question(self, text: str, question: str) -> str:
        """Answer a question based on document content"""
        if not self.client:
            return "LLM service not configured. Please set API keys in .env file."
        
        prompt = f"""다음 문서를 참고하여 질문에 답변해주세요.

문서 내용:
{text[:4000]}

질문: {question}

답변:"""
        
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "당신은 문서 기반 질문 답변 전문가입니다. 문서의 내용을 바탕으로 정확하게 답변합니다."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            return response.content[0].text
    
    async def generate_report(self, documents: List[Dict], report_type: str = "executive") -> str:
        """Generate a report from multiple documents"""
        if not self.client:
            return "LLM service not configured. Please set API keys in .env file."
        
        # Prepare document summaries
        doc_contents = ""
        for i, doc in enumerate(documents, 1):
            doc_contents += f"\n[문서 {i}: {doc['filename']}]\n{doc['content'][:2000]}\n"
        
        report_instructions = {
            "executive": "경영진을 위한 요약 보고서를 작성해주세요. 핵심 내용과 주요 발견사항을 중심으로 작성합니다.",
            "detailed": "상세 분석 보고서를 작성해주세요. 모든 문서의 내용을 종합적으로 분석하고 세부사항을 포함합니다.",
            "comparison": "비교 분석 보고서를 작성해주세요. 각 문서의 차이점과 공통점을 중심으로 분석합니다."
        }
        
        instruction = report_instructions.get(report_type, report_instructions["executive"])
        
        prompt = f"""{instruction}

문서 목록:
{doc_contents}

다음 구조로 보고서를 작성해주세요:
1. 개요 (Executive Summary)
2. 주요 내용 분석
3. 핵심 발견사항
4. 결론 및 제언

보고서:"""
        
        if self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "당신은 전문 보고서 작성자입니다. 문서를 분석하여 체계적인 보고서를 작성합니다."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=3000,
                temperature=0.3
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            return response.content[0].text
