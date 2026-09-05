from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from src.services.validation_service import ValidationService

router = APIRouter()

class ValidationRequest(BaseModel):
    view_name: str
    validation_rules: List[Dict[str, Any]]

class ValidationResponse(BaseModel):
    view_name: str
    validation_results: List[Dict[str, Any]]
    overall_status: str
    message: str

@router.post("/validate", response_model=ValidationResponse)
def validate_data(request: ValidationRequest):
    """验证数据准确性、完整性和一致性"""
    try:
        validation_service = ValidationService()
        
        results = validation_service.validate_view(
            view_name=request.view_name,
            validation_rules=request.validation_rules
        )
        
        # 计算整体状态
        passed = all(result["status"] == "pass" for result in results)
        overall_status = "success" if passed else "warning"
        message = "All validations passed" if passed else "Some validations failed"
        
        return ValidationResponse(
            view_name=request.view_name,
            validation_results=results,
            overall_status=overall_status,
            message=message
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
