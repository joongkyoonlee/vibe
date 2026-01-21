import os
import shutil
import uuid
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..core.database import get_db
from ..core.config import settings
from ..models.user import User
from ..models.document import Document, DocumentStatus
from ..api.auth import get_current_user
from ..services.document_processor import DocumentProcessor
from ..services.llm_service import LLMService

router = APIRouter(prefix="/documents", tags=["Documents"])


# Pydantic Models
class DocumentResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    status: DocumentStatus
    summary: str | None
    created_at: datetime
    
    class Config:
        from_attributes = True


class SummaryRequest(BaseModel):
    document_id: int


class CompareRequest(BaseModel):
    document_id_1: int
    document_id_2: int


class QuestionRequest(BaseModel):
    document_id: int
    question: str


class ReportRequest(BaseModel):
    document_ids: List[int]
    report_type: str = "executive"  # executive, detailed, comparison


# Helper Functions
def save_upload_file(upload_file: UploadFile) -> tuple[str, str]:
    """Save uploaded file and return (filename, file_path)"""
    # Generate unique filename
    file_extension = os.path.splitext(upload_file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    
    return unique_filename, file_path


# API Endpoints
@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Validate file type
        allowed_types = ['.pdf', '.docx', '.txt', '.xlsx']
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not supported. Allowed types: {', '.join(allowed_types)}"
            )
        
        # Save file
        unique_filename, file_path = save_upload_file(file)
        file_size = os.path.getsize(file_path)
        
        # Check file size
        if file_size > settings.MAX_UPLOAD_SIZE:
            os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE} bytes"
            )
        
        # Create document record
        document = Document(
            user_id=current_user.id,
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_type=file_extension,
            file_size=file_size,
            status=DocumentStatus.UPLOADED
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return document
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error uploading file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}"
        )


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    documents = db.query(Document).filter(Document.user_id == current_user.id).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    return document


@router.post("/summarize")
async def summarize_document(
    request: SummaryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get document
    document = db.query(Document).filter(
        Document.id == request.document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    # Process document
    try:
        document.status = DocumentStatus.PROCESSING
        db.commit()
        
        # Extract text from document
        processor = DocumentProcessor()
        text_content = processor.extract_text(document.file_path, document.file_type)
        
        # Generate summary using LLM
        llm_service = LLMService()
        summary = await llm_service.summarize(text_content)
        
        # Update document with summary
        document.summary = summary
        document.status = DocumentStatus.COMPLETED
        db.commit()
        
        return {"summary": summary}
    except Exception as e:
        document.status = DocumentStatus.FAILED
        db.commit()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/compare")
async def compare_documents(
    request: CompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get documents
    doc1 = db.query(Document).filter(
        Document.id == request.document_id_1,
        Document.user_id == current_user.id
    ).first()
    
    doc2 = db.query(Document).filter(
        Document.id == request.document_id_2,
        Document.user_id == current_user.id
    ).first()
    
    if not doc1 or not doc2:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="One or both documents not found")
    
    # Extract text from both documents
    processor = DocumentProcessor()
    text1 = processor.extract_text(doc1.file_path, doc1.file_type)
    text2 = processor.extract_text(doc2.file_path, doc2.file_type)
    
    # Compare using LLM
    llm_service = LLMService()
    comparison = await llm_service.compare_documents(text1, text2, doc1.original_filename, doc2.original_filename)
    
    return {"comparison": comparison}


@router.post("/question")
async def ask_question(
    request: QuestionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get document
    document = db.query(Document).filter(
        Document.id == request.document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    # Extract text
    processor = DocumentProcessor()
    text_content = processor.extract_text(document.file_path, document.file_type)
    
    # Answer question using LLM
    llm_service = LLMService()
    answer = await llm_service.answer_question(text_content, request.question)
    
    return {"answer": answer}


@router.post("/generate-report")
async def generate_report(
    request: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get all documents
    documents = db.query(Document).filter(
        Document.id.in_(request.document_ids),
        Document.user_id == current_user.id
    ).all()
    
    if len(documents) != len(request.document_ids):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Some documents not found")
    
    # Extract text from all documents
    processor = DocumentProcessor()
    document_texts = []
    for doc in documents:
        text = processor.extract_text(doc.file_path, doc.file_type)
        document_texts.append({
            "filename": doc.original_filename,
            "content": text
        })
    
    # Generate report using LLM
    llm_service = LLMService()
    report = await llm_service.generate_report(document_texts, request.report_type)
    
    return {"report": report}


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    # Delete file
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    # Delete record
    db.delete(document)
    db.commit()
    
    return None
