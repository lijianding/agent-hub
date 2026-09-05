from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

from src.services.stored_procedure_generator import StoredProcedureGenerator
from src.services.db_service import DatabaseService

router = APIRouter()

class StoredProcedureGenerationRequest(BaseModel):
    interface_document_id: Optional[str] = None
    data_dictionary_id: Optional[str] = None
    procedure_name: str
    parameters: List[Dict[str, Any]] = Field(default_factory=list)
    description: Optional[str] = None
    sql_logic: Optional[str] = None

class StoredProcedureGenerationResponse(BaseModel):
    procedure_name: str
    sql: str
    status: str
    message: str

class StoredProcedureExecutionRequest(BaseModel):
    procedure_name: str
    parameters: Dict[str, Any]

class StoredProcedureExecutionResponse(BaseModel):
    procedure_name: str
    rows: List[dict]
    count: int
    status: str

@router.post("/generate", response_model=StoredProcedureGenerationResponse)
def generate_stored_procedure(request: StoredProcedureGenerationRequest):
    """根据接口文档和数据字典生成存储过程"""
    try:
        sp_generator = StoredProcedureGenerator()
        
        result = sp_generator.generate_stored_procedure(
            interface_document_id=request.interface_document_id,
            data_dictionary_id=request.data_dictionary_id,
            procedure_name=request.procedure_name,
            parameters=request.parameters,
            description=request.description,
            sql_logic=request.sql_logic
        )
        
        return StoredProcedureGenerationResponse(
            procedure_name=result["procedure_name"],
            sql=result["sql"],
            status="success",
            message="Stored procedure generated successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute", response_model=StoredProcedureExecutionResponse)
def execute_stored_procedure(request: StoredProcedureExecutionRequest):
    """执行存储过程"""
    try:
        db_service = DatabaseService()
        
        # 构建参数列表
        param_str = ", ".join([f"@{k} = ?" for k in request.parameters.keys()])
        query = f"EXEC {request.procedure_name} {param_str}"
        
        rows = db_service.execute_query(query, list(request.parameters.values()))
        
        return StoredProcedureExecutionResponse(
            procedure_name=request.procedure_name,
            rows=rows,
            count=len(rows),
            status="success"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
def list_stored_procedures():
    """列出所有存储过程"""
    try:
        db_service = DatabaseService()
        
        query = """
        SELECT name 
        FROM sys.procedures 
        WHERE schema_id = SCHEMA_ID('dbo')
        """
        
        procedures = db_service.execute_query(query)
        
        return {"stored_procedures": [proc["name"] for proc in procedures], "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
