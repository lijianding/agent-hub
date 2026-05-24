#!/usr/bin/env node
/**
 * 原型查看器路径配置工具
 *
 * 功能：
 * 1. 查找 prototype-viewer 路径（按优先级）
 * 2. 保存用户指定的路径
 * 3. 读取已配置的路径
 */

import fs from 'fs';
import path from 'path';
import os from 'os';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const SKILL_DIR = path.dirname(__dirname);

/**
 * 配置文件路径（支持多个位置查找，优先使用用户主目录）
 *
 * 优先级：
 * 1. 用户主目录/.claude/skills/std-req-analysis/ （Claude Code，推荐）
 * 2. 用户主目录/.codebuddy/skills/std-req-analysis/ （CodeBuddy）
 * 3. 用户主目录/.trae/skills/std-req-analysis/ （Trae）
 * 4. 技能目录/.claude/ （技能级配置，备选）
 */
function getConfigFilePath() {
  const possiblePaths = [
    // Claude Code
    path.join(os.homedir(), '.claude', 'skills', 'std-req-analysis', 'viewer-path.json'),
    // CodeBuddy
    path.join(os.homedir(), '.codebuddy', 'skills', 'std-req-analysis', 'viewer-path.json'),
    // Trae
    path.join(os.homedir(), '.trae', 'skills', 'std-req-analysis', 'viewer-path.json'),
    // 技能级配置（备选）
    path.join(SKILL_DIR, '.claude', 'viewer-path.json'),
  ];
  return possiblePaths;
}

/**
 * 获取已存在的配置文件路径，或返回默认创建路径
 */
function getActiveConfigPath() {
  const possiblePaths = getConfigFilePath();

  // 先检查是否有已存在的配置文件
  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return p;
    }
  }

  // 没有已存在的配置文件，返回默认路径（用户主目录）
  return possiblePaths[0];
}

/**
 * 查找 prototype-viewer 的优先级列表
 */
const SEARCH_PATHS = [
  // 1. 相对于当前工作目录（需求分析项目根目录，优先）
  path.join(process.cwd(), 'prototype-viewer'),

  // 2. 当前技能的父目录（通常与其他技能并列）
  path.join(SKILL_DIR, '..', 'prototype-viewer'),

  // 3. SKILLS 根目录
  path.join(SKILL_DIR, '..', '..', 'prototype-viewer'),

  // 4. 工作区根目录
  path.join(SKILL_DIR, '..', '..', '..', 'prototype-viewer'),

  // 5. 用户主目录下的 .claude/skills
  path.join(os.homedir(), '.claude', 'skills', 'prototype-viewer'),
];

/**
 * 检查路径是否为有效的 prototype-viewer 目录
 */
function isValidViewerDir(dir) {
  const packageJson = path.join(dir, 'package.json');
  if (!fs.existsSync(packageJson)) return false;

  try {
    const pkg = JSON.parse(fs.readFileSync(packageJson, 'utf-8'));
    return pkg.name === 'prototype-viewer';
  } catch {
    return false;
  }
}

/**
 * 自动查找 prototype-viewer 路径
 */
function findViewerPath() {
  for (const searchPath of SEARCH_PATHS) {
    const resolved = path.resolve(searchPath);
    if (isValidViewerDir(resolved)) {
      return resolved;
    }
  }
  return null;
}

/**
 * 读取已配置的路径（从多个可能的位置查找）
 */
function getConfiguredPath() {
  const possiblePaths = getConfigFilePath();

  for (const configPath of possiblePaths) {
    if (fs.existsSync(configPath)) {
      try {
        const config = JSON.parse(fs.readFileSync(configPath, 'utf-8'));
        if (config.viewerPath && isValidViewerDir(config.viewerPath)) {
          return config.viewerPath;
        }
      } catch {
        // 配置文件损坏，继续查找下一个
      }
    }
  }
  return null;
}

/**
 * 保存配置的路径（保存到用户主目录下的默认位置）
 */
function saveConfiguredPath(viewerPath) {
  const configPath = getActiveConfigPath();
  const configDir = path.dirname(configPath);
  if (!fs.existsSync(configDir)) {
    fs.mkdirSync(configDir, { recursive: true });
  }
  fs.writeFileSync(configPath, JSON.stringify({
    viewerPath,
    updatedAt: new Date().toISOString()
  }, null, 2));
}

/**
 * 主函数：获取 prototype-viewer 路径
 */
export function getViewerPath() {
  // 1. 先读取已配置的路径
  const configured = getConfiguredPath();
  if (configured) {
    return { found: true, path: configured, source: 'config' };
  }

  // 2. 自动查找
  const found = findViewerPath();
  if (found) {
    return { found: true, path: found, source: 'auto' };
  }

  // 3. 未找到
  return { found: false, path: null, source: 'none' };
}

/**
 * 设置查看器路径
 */
export function setViewerPath(viewerPath) {
  const resolved = path.resolve(viewerPath);
  if (!isValidViewerDir(resolved)) {
    return { success: false, error: '不是有效的 prototype-viewer 目录' };
  }
  saveConfiguredPath(resolved);
  return { success: true, path: resolved };
}

// CLI 入口
// 检测是否为直接运行（而非被导入）
// normalizePath: 将 Windows 路径转换为 file:// URL 格式
function normalizePath(p) {
  const absolute = path.resolve(p);
  // Windows 路径: D:\path -> /D:/path
  const unixStyle = absolute.replace(/\\/g, '/').replace(/^([A-Z]):/, '/$1:');
  return `file://${unixStyle}`;
}

const isCliDirectRun = process.argv[1] && import.meta.url === normalizePath(process.argv[1]);

if (isCliDirectRun) {
  const command = process.argv[2];

  if (command === 'get' || !command) {
    const result = getViewerPath();
    if (result.found) {
      console.log(JSON.stringify(result, null, 2));
    } else {
      console.log(JSON.stringify({
        found: false,
        error: '未找到 prototype-viewer',
        searchPaths: SEARCH_PATHS.map(p => path.resolve(p))
      }, null, 2));
      process.exit(1);
    }
  } else if (command === 'set') {
    const inputPath = process.argv[3];
    if (!inputPath) {
      console.error('用法: node setup-viewer-path.mjs set <路径>');
      process.exit(1);
    }
    const result = setViewerPath(inputPath);
    if (result.success) {
      console.log(`✅ 原型查看器路径已配置: ${result.path}`);
    } else {
      console.error(`❌ 配置失败: ${result.error}`);
      process.exit(1);
    }
  } else if (command === 'reset') {
    // 删除所有可能的配置文件
    const possiblePaths = getConfigFilePath();
    let deleted = false;
    for (const configPath of possiblePaths) {
      if (fs.existsSync(configPath)) {
        fs.unlinkSync(configPath);
        deleted = true;
      }
    }
    if (deleted) {
      console.log('✅ 配置已重置');
    } else {
      console.log('ℹ️  没有找到配置文件');
    }
  } else if (command === 'search') {
    console.log('搜索路径:');
    SEARCH_PATHS.forEach((p, i) => {
      const resolved = path.resolve(p);
      const valid = isValidViewerDir(resolved);
      console.log(`  ${i + 1}. ${resolved} ${valid ? '✓' : '✗'}`);
    });
  } else {
    console.log(`
用法:
  node setup-viewer-path.mjs           # 获取当前配置的路径
  node setup-viewer-path.mjs set <路径> # 设置查看器路径
  node setup-viewer-path.mjs reset      # 重置配置
  node setup-viewer-path.mjs search     # 显示搜索路径列表
    `);
  }
}
