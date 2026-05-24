# -*- coding: utf-8 -*-
# scripts/skill_validator.py
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List


@dataclass
class ValidationResult:
    """校验结果"""
    valid: bool
    errors: List[str]


class SkillValidator:
    """技能校验器"""

    REQUIRED_FIELDS = ["name", "description", "tags"]

    @staticmethod
    def validate_frontmatter(content: str) -> ValidationResult:
        """校验 SKILL.md 的 YAML frontmatter"""
        errors = []

        # 提取 frontmatter
        match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not match:
            return ValidationResult(False, ["缺少 YAML frontmatter"])

        # 简单解析检查必填字段
        yaml_content = match.group(1)
        for field in SkillValidator.REQUIRED_FIELDS:
            if field not in yaml_content:
                errors.append(f"缺少必填字段: {field}")

        return ValidationResult(len(errors) == 0, errors)

    @staticmethod
    def validate_structure(skill_path: Path) -> ValidationResult:
        """校验基本文件结构"""
        errors = []

        # 必需文件
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            errors.append("缺少必需文件: SKILL.md")

        # 推荐文件（仅警告）
        readme_md = skill_path / "README.md"
        if not readme_md.exists():
            # 不算错误，只记录
            pass

        return ValidationResult(len(errors) == 0, errors)

    @staticmethod
    def validate(skill_path: Path) -> ValidationResult:
        """完整校验"""
        # 结构校验
        structure_result = SkillValidator.validate_structure(skill_path)
        if not structure_result.valid:
            return structure_result

        # 内容校验
        skill_md = skill_path / "SKILL.md"
        content = skill_md.read_text(encoding="utf-8")
        return SkillValidator.validate_frontmatter(content)

