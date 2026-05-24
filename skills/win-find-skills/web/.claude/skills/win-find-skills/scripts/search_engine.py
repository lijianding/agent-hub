# -*- coding: utf-8 -*-
"""搜索引擎"""

from typing import List, Dict, Optional
from skill_parser import SkillParser


class SearchEngine:
    """搜索引擎"""

    def __init__(self, skills: List[Dict]):
        """
        初始化搜索引擎

        Args:
            skills: 技能信息列表
        """
        self.skills = skills

    def search(self, keyword: str) -> List[Dict]:
        """
        关键词搜索

        匹配 name 或 description

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的技能列表
        """
        if not keyword:
            return self.skills[:]

        keyword_lower = keyword.lower()
        results = []

        for skill in self.skills:
            # 搜索 name
            if keyword_lower in skill["name"].lower():
                results.append(skill)
                continue

            # 搜索 description
            if keyword_lower in skill["description"].lower():
                results.append(skill)
                continue

        return results

    def filter_by_tags(self, tags: List[str]) -> List[Dict]:
        """
        标签过滤（OR 逻辑，任一标签匹配即可）

        Args:
            tags: 标签列表

        Returns:
            匹配的技能列表
        """
        if not tags:
            return self.skills[:]

        tags_lower = [t.lower() for t in tags]
        results = []

        for skill in self.skills:
            skill_tags = skill.get("tags", [])
            # 任一标签匹配
            if any(tag in skill_tags for tag in tags_lower):
                results.append(skill)

        return results

    def get_by_name(self, name: str) -> Optional[Dict]:
        """
        按名称获取技能

        Args:
            name: 技能名称

        Returns:
            技能信息，不存在返回 None
        """
        for skill in self.skills:
            if skill["name"] == name:
                return skill
        return None

    def get_by_names(self, names: List[str]) -> List[Dict]:
        """
        按名称列表获取技能

        Args:
            names: 技能名称列表

        Returns:
            技能信息列表
        """
        result = []
        for name in names:
            skill = self.get_by_name(name)
            if skill:
                result.append(skill)
        return result

    def list_all(self) -> List[Dict]:
        """
        列出所有技能

        Returns:
            所有技能列表
        """
        return self.skills[:]

