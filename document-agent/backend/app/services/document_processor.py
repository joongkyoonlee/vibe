import PyPDF2
from docx import Document as DocxDocument
from openpyxl import load_workbook
from typing import Optional


class DocumentProcessor:
    """Document text extraction service"""
    
    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text content from various document types"""
        if file_type == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_type == '.docx':
            return self._extract_from_docx(file_path)
        elif file_type == '.txt':
            return self._extract_from_txt(file_path)
        elif file_type == '.xlsx':
            return self._extract_from_xlsx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        doc = DocxDocument(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read().strip()
    
    def _extract_from_xlsx(self, file_path: str) -> str:
        """Extract text from XLSX"""
        workbook = load_workbook(file_path)
        text = ""
        for sheet in workbook.worksheets:
            text += f"\n=== Sheet: {sheet.title} ===\n"
            for row in sheet.iter_rows(values_only=True):
                row_text = "\t".join([str(cell) if cell is not None else "" for cell in row])
                text += row_text + "\n"
        return text.strip()
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
        """Split text into chunks for processing"""
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        
        return chunks
