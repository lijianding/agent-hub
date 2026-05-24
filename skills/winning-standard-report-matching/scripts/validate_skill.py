#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill验证脚本
验证Skill是否符合agentskills.io规范和公司标准
"""

import os
import sys
import yaml
import json
from pathlib import Path


class SkillValidator:
    """Skill验证器"""
    
    def __init__(self, skill_path: str):
        """
        初始化验证器
        
        Args:
            skill_path: Skill根目录路径
        """
        self.skill_path = Path(skill_path)
        self.errors = []
        self.warnings = []
        self.passed = []
        
    def validate_all(self) -> bool:
        """
        执行所有验证
        
        Returns:
            验证是否通过
        """
        print("=" * 60)
        print("开始验证Skill...")
        print("=" * 60)
        
        self.validate_directory_structure()
        self.validate_skill_md()
        self.validate_yaml_frontmatter()
        self.validate_company_standards()
        self.validate_code_quality()
        
        self.print_results()
        
        return len(self.errors) == 0
    
    def validate_directory_structure(self):
        """验证目录结构"""
        print("\n【目录结构检查】")
        
        required_dirs = ['scripts', 'references', 'tests', 'input', 'output']
        optional_dirs = ['assets']
        
        for dir_name in required_dirs:
            dir_path = self.skill_path / dir_name
            if dir_path.exists() and dir_path.is_dir():
                self.passed.append(f"✓ 目录存在: {dir_name}/")
            else:
                self.errors.append(f"✗ 缺少必需目录: {dir_name}/")
        
        for dir_name in optional_dirs:
            dir_path = self.skill_path / dir_name
            if dir_path.exists() and dir_path.is_dir():
                self.passed.append(f"✓ 可选目录存在: {dir_name}/")
            else:
                self.warnings.append(f"⚠ 缺少可选目录: {dir_name}/")
    
    def validate_skill_md(self):
        """验证SKILL.md文件"""
        print("\n【SKILL.md文件检查】")
        
        skill_md_path = self.skill_path / 'SKILL.md'
        
        if not skill_md_path.exists():
            self.errors.append("✗ SKILL.md文件不存在")
            return
        
        self.passed.append("✓ SKILL.md文件存在")
        
        try:
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            if len(lines) > 500:
                self.warnings.append(f"⚠ SKILL.md内容过长({len(lines)}行)，建议<500行")
            else:
                self.passed.append(f"✓ SKILL.md内容长度合理({len(lines)}行)")
            
            if '##' in content:
                self.passed.append("✓ SKILL.md包含章节结构")
            else:
                self.warnings.append("⚠ SKILL.md缺少章节结构")
                
        except Exception as e:
            self.errors.append(f"✗ 读取SKILL.md失败: {e}")
    
    def validate_yaml_frontmatter(self):
        """验证YAML Frontmatter"""
        print("\n【YAML Frontmatter检查】")
        
        skill_md_path = self.skill_path / 'SKILL.md'
        
        if not skill_md_path.exists():
            return
        
        try:
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.startswith('---'):
                self.errors.append("✗ SKILL.md缺少YAML frontmatter起始标记(---)")
                return
            
            parts = content.split('---', 2)
            if len(parts) < 3:
                self.errors.append("✗ YAML frontmatter格式错误")
                return
            
            yaml_content = parts[1].strip()
            frontmatter = yaml.safe_load(yaml_content)
            
            self.passed.append("✓ YAML frontmatter格式正确")
            
            required_fields = ['name', 'description']
            for field in required_fields:
                if field in frontmatter:
                    self.passed.append(f"✓ 包含必需字段: {field}")
                else:
                    self.errors.append(f"✗ 缺少必需字段: {field}")
            
            if 'name' in frontmatter:
                name = frontmatter['name']
                if not name.startswith('winning-'):
                    self.errors.append(f"✗ Skill名称必须以'winning-'开头，当前: {name}")
                else:
                    self.passed.append(f"✓ Skill名称格式正确: {name}")
                
                if len(name) > 64:
                    self.errors.append(f"✗ Skill名称过长({len(name)}字符)，应≤64字符")
                else:
                    self.passed.append(f"✓ Skill名称长度合理({len(name)}字符)")
            
            if 'description' in frontmatter:
                desc = frontmatter['description']
                if len(desc) > 1024:
                    self.errors.append(f"✗ 描述过长({len(desc)}字符)，应≤1024字符")
                else:
                    self.passed.append(f"✓ 描述长度合理({len(desc)}字符)")
            
            optional_fields = ['author', 'version', 'category', 'tags']
            for field in optional_fields:
                if field in frontmatter:
                    self.passed.append(f"✓ 包含可选字段: {field}")
                else:
                    self.warnings.append(f"⚠ 缺少可选字段: {field}")
                    
        except yaml.YAMLError as e:
            self.errors.append(f"✗ YAML解析错误: {e}")
        except Exception as e:
            self.errors.append(f"✗ 验证YAML frontmatter失败: {e}")
    
    def validate_company_standards(self):
        """验证公司规范"""
        print("\n【公司规范检查】")
        
        skill_md_path = self.skill_path / 'SKILL.md'
        if skill_md_path.exists():
            try:
                with open(skill_md_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    yaml_content = parts[1].strip()
                    frontmatter = yaml.safe_load(yaml_content)
                    
                    if 'name' in frontmatter:
                        name = frontmatter['name']
                        if name.startswith('winning-'):
                            self.passed.append("✓ Skill名称符合公司规范(winning-前缀)")
                        else:
                            self.errors.append("✗ Skill名称不符合公司规范(缺少winning-前缀)")
            except:
                pass
        
        input_dir = self.skill_path / 'input'
        output_dir = self.skill_path / 'output'
        
        if input_dir.exists():
            self.passed.append("✓ input目录存在")
        else:
            self.errors.append("✗ 缺少input目录")
        
        if output_dir.exists():
            self.passed.append("✓ output目录存在")
        else:
            self.errors.append("✗ 缺少output目录")
        
        usage_md = self.skill_path / 'references' / 'USAGE.md'
        if usage_md.exists():
            self.passed.append("✓ USAGE.md文档存在")
        else:
            self.warnings.append("⚠ 缺少USAGE.md文档")
        
        tests_dir = self.skill_path / 'tests'
        if tests_dir.exists() and any(tests_dir.iterdir()):
            self.passed.append("✓ tests目录存在且包含测试文件")
        else:
            self.warnings.append("⚠ tests目录为空或不存在")
    
    def validate_code_quality(self):
        """验证代码质量"""
        print("\n【代码质量检查】")
        
        scripts_dir = self.skill_path / 'scripts'
        
        if not scripts_dir.exists():
            self.errors.append("✗ scripts目录不存在")
            return
        
        python_files = list(scripts_dir.glob('*.py'))
        
        if not python_files:
            self.warnings.append("⚠ scripts目录中没有Python文件")
            return
        
        self.passed.append(f"✓ scripts目录包含 {len(python_files)} 个Python文件")
        
        for py_file in python_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if content.startswith('#!/usr/bin/env python3'):
                    self.passed.append(f"✓ {py_file.name} 包含shebang")
                else:
                    self.warnings.append(f"⚠ {py_file.name} 缺少shebang")
                
                if '# -*- coding: utf-8 -*-' in content or 'coding: utf-8' in content:
                    self.passed.append(f"✓ {py_file.name} 包含编码声明")
                else:
                    self.warnings.append(f"⚠ {py_file.name} 缺少编码声明")
                
                if '"""' in content or "'''" in content:
                    self.passed.append(f"✓ {py_file.name} 包含文档字符串")
                else:
                    self.warnings.append(f"⚠ {py_file.name} 缺少文档字符串")
                
                if 'try:' in content and 'except' in content:
                    self.passed.append(f"✓ {py_file.name} 包含错误处理")
                else:
                    self.warnings.append(f"⚠ {py_file.name} 缺少错误处理")
                    
            except Exception as e:
                self.errors.append(f"✗ 检查 {py_file.name} 失败: {e}")
        
        requirements_file = scripts_dir / 'requirements.txt'
        if requirements_file.exists():
            self.passed.append("✓ requirements.txt存在")
        else:
            self.warnings.append("⚠ 缺少requirements.txt")
    
    def print_results(self):
        """打印验证结果"""
        print("\n" + "=" * 60)
        print("验证结果汇总")
        print("=" * 60)
        
        if self.passed:
            print(f"\n✅ 通过项 ({len(self.passed)}):")
            for item in self.passed:
                print(f"  {item}")
        
        if self.warnings:
            print(f"\n⚠️  警告项 ({len(self.warnings)}):")
            for item in self.warnings:
                print(f"  {item}")
        
        if self.errors:
            print(f"\n❌ 错误项 ({len(self.errors)}):")
            for item in self.errors:
                print(f"  {item}")
        
        print("\n" + "=" * 60)
        if not self.errors:
            print("✅ 验证通过！Skill符合agentskills.io规范和公司标准。")
        else:
            print("❌ 验证失败！请修复上述错误项。")
        print("=" * 60)


def main():
    """主函数"""
    script_path = os.path.dirname(os.path.abspath(__file__))
    skill_path = os.path.dirname(script_path)
    
    validator = SkillValidator(skill_path)
    success = validator.validate_all()
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
