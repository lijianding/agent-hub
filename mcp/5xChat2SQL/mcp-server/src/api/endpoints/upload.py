from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Dict
import os

from src.config.settings import settings

router = APIRouter()

# 确保上传目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/document")
async def upload_document(file: UploadFile = File(...)) -> Dict[str, str]:
    """上传接口文档"""
    try:
        file_path = os.path.join(settings.UPLOAD_DIR, f"document_{file.filename}")
        
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        
        return {
            "status": "success",
            "message": "Document uploaded successfully",
            "file_path": file_path,
            "document_id": f"document_{file.filename}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/dictionary")
async def upload_dictionary(file: UploadFile = File(...)) -> Dict[str, str]:
    """上传数据字典"""
    try:
        file_path = os.path.join(settings.UPLOAD_DIR, f"dictionary_{file.filename}")
        
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        
        return {
            "status": "success",
            "message": "Dictionary uploaded successfully",
            "file_path": file_path,
            "dictionary_id": f"dictionary_{file.filename}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
