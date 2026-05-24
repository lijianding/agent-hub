# -*- coding: utf-8 -*-
"""SKILL.md 解析器"""

import re
from pathlib import Path
from typing import Dict, List, Optional


class SkillParser:
    """SKILL.md 解析器"""

    @staticmethod
    def parse(skill_dir: Path) -> Optional[Dict]:
        """
        解析技能的 SKILL.md

        Args:
            skill_dir: 技能目录路径

        Returns:
            技能信息字典，解析失败返回 None
        """
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            return None

        content = skill_file.read_text(encoding="utf-8")
        frontmatter = SkillParser.extract_frontmatter(content)
        if not frontmatter:
            return None

        return {
            "name": frontmatter.get("name", skill_dir.name),
            "description": frontmatter.get("description", ""),
            "tags": SkillParser._parse_tags(frontmatter.get("tags", [])),
            "path": str(skill_dir),
        }

    @staticmethod
    def extract_frontmatter(content: str) -> Optional[Dict]:
        """
        提取 YAML frontmatter

        Args:
            content: 文件内容

        Returns:
            frontmatter 字典，没有 frontmatter 返回 None
        """
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not match:
            return None

        return SkillParser._parse_yaml_frontmatter(match.group(1))

    @staticmethod
    def _parse_yaml_frontmatter(text: str) -> Dict:
        """
        简单的 YAML 解析（避免依赖 pyyaml）

        Args:
            text: frontmatter 文本

        Returns:
            解析后的字典
        """
        result = {}
        for line in text.split("\n"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip()
                value = value.strip()

                # 处理列表格式的 tags
                if key == "tags" and value.startswith("[") and value.endswith("]"):
                    value = [tag.strip().strip('"\'') for tag in value[1:-1].split(",")]

                result[key] = value

        return result

    @staticmethod
    def _parse_tags(tags) -> List[str]:
        """
        标准化标签列表

        Args:
            tags: 可能是列表或字符串

        Returns:
            标签列表
        """
        if isinstance(tags, list):
            return [t.strip().lower() for t in tags if t.strip()]
        if isinstance(tags, str):
            stripped = tags.strip().lower()
            return [stripped] if stripped else []
        return []

    @staticmethod
    def parse_all(skills_dir: Path) -> List[Dict]:
        """
        解析所有技能

        Args:
            skills_dir: skills 目录路径

        Returns:
            技能信息列表
        """
        skills = []

        for skill_dir in skills_dir.iterdir():
            if not skill_dir.is_dir() or skill_dir.name.startswith("."):
                continue

            skill_info = SkillParser.parse(skill_dir)
            if skill_info:
                skills.append(skill_info)

        return skills

