"""数据字典查询 API"""

from fastapi import APIRouter, Query
from typing import Optional, List
from src.services.dict_service import DictService

router = APIRouter(prefix="/api/dict", tags=["data-dictionary"])


@router.get("/search")
def search_dict(
    keyword: str = Query(..., description="搜索关键词"),
    top_n: int = Query(10, description="返回结果数量上限", ge=1, le=50),
):
    """搜索数据字典，返回匹配的表和字段"""
    service = DictService()
    result = service.search_dict(keyword, top_n=top_n)
    return {
        "status": "success",
        "keyword": keyword,
        "tables": result["tables"],
        "columns": result["columns"],
    }


@router.get("/table/{table_name}")
def get_table_definition(
    table_name: str,
    db_name: Optional[str] = Query(None, description="数据库名筛选"),
):
    """获取指定表的完整定义（字段、类型、说明）"""
    service = DictService()
    info = service.get_table_info(table_name, db_name)
    if not info:
        return {"status": "not_found", "table_name": table_name}
    return {"status": "success", **info}


@router.get("/related/{table_name}")
def get_related_tables(table_name: str):
    """获取指定表的关联表及关系说明"""
    service = DictService()
    rels = service.get_related_tables(table_name)
    return {"status": "success", "table_name": table_name, "relationships": rels}


@router.get("/field-rules")
def get_field_rules(
    category: Optional[str] = Query(None, description="分类筛选"),
):
    """获取通用字段命名规则"""
    service = DictService()
    rules = service.get_field_rules(category)
    return {"status": "success", "count": len(rules), "rules": rules}


@router.get("/templates")
def get_query_templates(
    module: Optional[str] = Query(None, description="模块筛选"),
):
    """获取查询模板"""
    service = DictService()
    templates = service.get_query_templates(module)
    return {"status": "success", "count": len(templates), "templates": templates}
