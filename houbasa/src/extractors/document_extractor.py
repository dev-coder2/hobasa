"""
Document extraction utilities for various formats.
"""
import re
from pathlib import Path
from typing import List, Dict, Optional
import pdfplumber
from docx import Document as DocxDocument


class DocumentExtractor:
    """Base class for document extraction"""
    
    def extract_text(self, file_path: Path) -> str:
        """Extract text from document"""
        raise NotImplementedError
    
    def extract_with_metadata(self, file_path: Path) -> Dict:
        """Extract text with metadata (pages, positions, etc.)"""
        raise NotImplementedError


class PDFExtractor(DocumentExtractor):
    """Extract text from PDF documents"""
    
    def extract_text(self, file_path: Path) -> str:
        """Extract plain text from PDF"""
        text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return "\n\n".join(text)
    
    def extract_with_metadata(self, file_path: Path) -> Dict:
        """Extract text with page information"""
        pages_data = []
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    pages_data.append({
                        "page": page_num,
                        "text": page_text,
                        "lines": page_text.split("\n")
                    })
        
        return {
            "pages": pages_data,
            "total_pages": len(pages_data),
            "full_text": "\n\n".join(p["text"] for p in pages_data)
        }


class DOCXExtractor(DocumentExtractor):
    """Extract text from DOCX documents"""
    
    def extract_text(self, file_path: Path) -> str:
        """Extract plain text from DOCX"""
        doc = DocxDocument(file_path)
        return "\n\n".join([para.text for para in doc.paragraphs if para.text.strip()])
    
    def extract_with_metadata(self, file_path: Path) -> Dict:
        """Extract text with paragraph information"""
        doc = DocxDocument(file_path)
        paragraphs_data = []
        
        for idx, para in enumerate(doc.paragraphs):
            if para.text.strip():
                paragraphs_data.append({
                    "index": idx,
                    "text": para.text,
                    "style": para.style.name if para.style else None
                })
        
        return {
            "paragraphs": paragraphs_data,
            "total_paragraphs": len(paragraphs_data),
            "full_text": "\n\n".join(p["text"] for p in paragraphs_data)
        }


class TXTExtractor(DocumentExtractor):
    """Extract text from plain text documents"""
    
    def extract_text(self, file_path: Path) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    def extract_with_metadata(self, file_path: Path) -> Dict:
        """Extract text with line information"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
            lines = text.split("\n")
        
        return {
            "lines": [{"line_num": i+1, "text": line} for i, line in enumerate(lines)],
            "total_lines": len(lines),
            "full_text": text
        }


def get_extractor(file_path: Path) -> DocumentExtractor:
    """Get appropriate extractor based on file extension"""
    suffix = file_path.suffix.lower()
    
    extractors = {
        '.pdf': PDFExtractor,
        '.docx': DOCXExtractor,
        '.doc': DOCXExtractor,
        '.txt': TXTExtractor,
    }
    
    extractor_class = extractors.get(suffix, TXTExtractor)
    return extractor_class()


def extract_all_documents(data_dir: Path) -> List[Dict]:
    """Extract text from all documents in data directory"""
    results = []
    
    for file_path in data_dir.glob("*"):
        if file_path.is_file() and file_path.suffix.lower() in ['.pdf', '.docx', '.doc', '.txt']:
            try:
                extractor = get_extractor(file_path)
                doc_data = extractor.extract_with_metadata(file_path)
                doc_data['filename'] = file_path.name
                doc_data['filepath'] = str(file_path)
                results.append(doc_data)
            except Exception as e:
                print(f"Error extracting {file_path.name}: {e}")
    
    return results
