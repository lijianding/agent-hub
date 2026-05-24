---
name: |
  akso-framework-guide
description: |
  AKSO Framework Usage Guide - 工程约定与最佳实践指南
---

# akso-framework-guide

AKSO Framework Usage Guide - 工程约定与最佳实践指南

## CLI Commands

```bash
# Add user content
skill-creator add-skill --pwd "/Users/myron/.claude/skills/akso-framework-guide" [--title "Title" --content "Content"]|[--file=*.md]

# Search documentation
skill-creator search-skill --pwd "/Users/myron/.claude/skills/akso-framework-guide" "query" [--mode=auto|chroma|fuzzy]

# Download Context7 docs
skill-creator download-context7 --pwd "/Users/myron/.claude/skills/akso-framework-guide" <context7_library_id>

# Update Context7 docs
skill-creator download-context7 --pwd "/Users/myron/.claude/skills/akso-framework-guide" --force [<context7_library_id>]

# List all Context7 projects
skill-creator list-context7 --pwd "/Users/myron/.claude/skills/akso-framework-guide"

# Remove Context7 project
skill-creator remove-context7 --pwd "/Users/myron/.claude/skills/akso-framework-guide" <context7_library_id>
```

## User Skills

<user-skills baseDir="assets/references/user">
- content.md
</user-skills>

## Context7 Documentation

<!-- Context7 projects will be listed here automatically -->
