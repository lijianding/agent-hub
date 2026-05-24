# CHANGELOG

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added - 2026-03-04

#### std-req-analysis
- **SKILL.md**: 阶段1集成 `/std-req-eval` 技能，采用五维评估框架（5分制）
- **SKILL.md**: 新增技能调用失败处理机制（强制终止流程）
- **SKILL.md**: 新增阶段1评估标准参考文档章节（8个文档链接）
- **references/templates.md**: 新增TFS分析文档警告（禁止事项清单）
- **tools/setup-viewer-path.mjs**: 支持多客户端配置路径查找（Claude Code, CodeBuddy, Trae）
- **CLAUDE.md**: 新增Claude Code工作指南文件

#### std-req-eval
- **SKILL.md**: 新增审慎评估功能（可选）
  - 为个性化需求提供支撑依据、风险提示、替代方案、沟通话术
  - S级需求保护机制（不推荐拒绝合规/安全需求）
- **tools/upload-eval-to-tfs.mjs**: 优化上传逻辑
- **CLAUDE.md**: 新增Claude Code工作指南文件

#### tfs2018-integration
- **SKILL.md**: 新增多集合支持（4个TFS集合）
  - WINNING-6.0 (30个项目)
  - WN_HIS (60个项目)
  - WN_TJ (10个项目)
  - WN_Data_Platform (仅VTE项目)
- **SKILL.md**: 新增集合切换说明

#### std-req-conscheck
- **SKILL.md**: 新增输出目录规范说明（当前工作目录）
- **tools/upload-conscheck-to-tfs.mjs**: 优化上传逻辑
- **CLAUDE.md**: 新增Claude Code工作指南文件
- **CHANGELOG.md**: 新增变更日志文件

---

## Changed - 2026-03-04

### std-req-analysis
- **SKILL.md**: 工作流表格更新，标注阶段1调用外部技能
- **SKILL.md**: 输出文件路径说明增强（"当前工作目录下"）
- **SKILL.md**: 参考文档章节结构调整
- **tools/find-feature-list.mjs**: 代码优化
- **tools/add-work-item-tag.mjs**: 代码优化

### tfs2018-integration
- **config/tfs-config.json**: 配置示例更新

---

## Breaking Changes - 2026-03-04

### std-req-analysis
- **阶段1依赖变化**: 现在必须安装 `/std-req-eval` 技才能进行需求评估
  - 如果技能未安装或调用失败，流程将强制终止
  - 不再支持内置的125分制评估方式

---

## Deprecated - 2026-03-04

### std-req-analysis
- 内置125分制评估（四维度）已被调用 `/std-req-eval` 技能替代

---

## Technical Details

### Files Modified Summary

| Skill | Files Modified | Lines Changed |
|-------|----------------|---------------|
| std-req-analysis | 5 | +194/-194 |
| std-req-eval | 2 | +294 |
| tfs2018-integration | 2 | +112 |
| std-req-conscheck | 2 | +120 |
| **Total** | **15** | **+784/-280** |

### Dependency Changes

| Skill | Before | After |
|-------|--------|-------|
| std-req-analysis | 无外部依赖 | **必须依赖** `/std-req-eval` |

---

## Migration Guide

### For Users of std-req-analysis

1. **安装 /std-req-eval 技能**:
   ```bash
   # 方式1: 通过技能市场安装
   # 打开 Claude Code -> 技能市场 -> 搜索 "std-req-eval"

   # 方式2: 手动安装
   mkdir -p ~/.claude/skills/std-req-eval
   # 将技能文件复制到上述目录
   ```

2. **确认功能清单目录**:
   - 功能清单应放在项目根目录的 `功能清单/` 或 `docs/` 目录
   - 如未找到，系统会要求您手动指定

3. **TFS集合切换**（如需要）:
   ```bash
   # 编辑配置文件
   vi ~/.claude/skills/tfs2018-integration/config/tfs-config.json

   # 修改 serverUrl 中的集合名称
   ```

---

## Contributors

- AI Assistant (Claude Opus 4.6)

---

[Unreleased]: https://github.com/your-org/your-repo/compare/v1.0.0...HEAD
