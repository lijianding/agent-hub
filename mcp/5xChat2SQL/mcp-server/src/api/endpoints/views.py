from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from src.services.view_generator import ViewGenerator
from src.services.db_service import DatabaseService

router = APIRouter()

class ViewGenerationRequest(BaseModel):
    interface_document_id: str
    data_dictionary_id: str
    table_names: List[str]
    view_name: str
    description: Optional[str] = None

class ViewGenerationResponse(BaseModel):
    view_name: str
    sql: str
    status: str
    message: str

class ViewExecutionRequest(BaseModel):
    view_name: str
    limit: Optional[int] = 100

class ViewExecutionResponse(BaseModel):
    view_name: str
    rows: List[dict]
    count: int
    status: str

@router.post("/generate", response_model=ViewGenerationResponse)
def generate_view(request: ViewGenerationRequest):
    """根据接口文档和数据字典生成 SQL Server 视图"""
    try:
        view_generator = ViewGenerator()
        db_service = DatabaseService()
        
        result = view_generator.generate_view(
            interface_document_id=request.interface_document_id,
            data_dictionary_id=request.data_dictionary_id,
            table_names=request.table_names,
            view_name=request.view_name,
            description=request.description
        )
        
        return ViewGenerationResponse(
            view_name=result["view_name"],
            sql=result["sql"],
            status="success",
            message="View generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute", response_model=ViewExecutionResponse)
def execute_view(request: ViewExecutionRequest):
    """执行 SQL Server 视图"""
    try:
        db_service = DatabaseService()
        rows = db_service.execute_query(f"SELECT TOP ({request.limit}) * FROM {request.view_name}")

        return ViewExecutionResponse(
            view_name=request.view_name,
            rows=rows,
            count=len(rows),
            status="success"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
def list_views():
    """列出所有视图"""
    try:
        db_service = DatabaseService()
        
        query = """
        SELECT name 
        FROM sys.views 
        WHERE schema_id = SCHEMA_ID('dbo')
        """
        
        views = db_service.execute_query(query)
        
        return {"views": [view["name"] for view in views], "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
