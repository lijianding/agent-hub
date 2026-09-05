from typing import List, Dict, Any

from src.services.db_service import DatabaseService

class ValidationService:
    def __init__(self):
        self.db_service = DatabaseService()

    def validate_view(self, view_name: str, validation_rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """验证视图数据"""
        results = []
        
        try:
            # 获取视图数据
            data = self.db_service.execute_query(f"SELECT * FROM {view_name}")
            
            for rule in validation_rules:
                rule_name = rule.get("name")
                rule_type = rule.get("type")
                rule_config = rule.get("config", {})
                
                if rule_type == "not_null":
                    result = self._validate_not_null(data, rule_config.get("columns", []))
                elif rule_type == "unique":
                    result = self._validate_unique(data, rule_config.get("columns", []))
                elif rule_type == "range":
                    result = self._validate_range(data, rule_config.get("column"), 
                                               rule_config.get("min"), rule_config.get("max"))
                elif rule_type == "pattern":
                    result = self._validate_pattern(data, rule_config.get("column"), 
                                                 rule_config.get("pattern"))
                else:
                    result = {
                        "rule": rule_name,
                        "status": "error",
                        "message": f"Unknown validation rule type: {rule_type}"
                    }
                
                results.append(result)
            
        except Exception as e:
            results.append({
                "rule": "general",
                "status": "error",
                "message": f"Validation failed: {str(e)}"
            })
        
        return results

    def _validate_not_null(self, data: List[Dict], columns: List[str]) -> Dict[str, Any]:
        """验证非空"""
        for column in columns:
            for row in data:
                if row.get(column) is None or row.get(column) == "":
                    return {
                        "rule": "not_null",
                        "status": "fail",
                        "message": f"Column {column} contains null values"
                    }
        return {
            "rule": "not_null",
            "status": "pass",
            "message": "All columns have non-null values"
        }

    def _validate_unique(self, data: List[Dict], columns: List[str]) -> Dict[str, Any]:
        """验证唯一性"""
        seen_values = set()
        for row in data:
            value = tuple(row.get(col) for col in columns)
            if value in seen_values:
                return {
                    "rule": "unique",
                    "status": "fail",
                    "message": f"Duplicate values found in columns {', '.join(columns)}"
                }
            seen_values.add(value)
        return {
            "rule": "unique",
            "status": "pass",
            "message": "All values are unique"
        }

    def _validate_range(self, data: List[Dict], column: str, min_value: Any, max_value: Any) -> Dict[str, Any]:
        """验证范围"""
        for row in data:
            value = row.get(column)
            if value is not None:
                if (min_value is not None and value < min_value) or \
                   (max_value is not None and value > max_value):
                    return {
                        "rule": "range",
                        "status": "fail",
                        "message": f"Value {value} in column {column} is out of range [{min_value}, {max_value}]"
                    }
        return {
            "rule": "range",
            "status": "pass",
            "message": "All values are within range"
        }

    def _validate_pattern(self, data: List[Dict], column: str, pattern: str) -> Dict[str, Any]:
        """验证模式"""
        import re
        for row in data:
            value = row.get(column)
            if value is not None and not re.match(pattern, str(value)):
                return {
                    "rule": "pattern",
                    "status": "fail",
                    "message": f"Value {value} in column {column} does not match pattern {pattern}"
                }
        return {
            "rule": "pattern",
            "status": "pass",
            "message": "All values match the pattern"
        }
