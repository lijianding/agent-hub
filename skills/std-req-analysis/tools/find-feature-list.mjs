#!/usr/bin/env node
/**
 * 功能清单查找工具
 * std-req-analysis 技能专用
 *
 * 功能：按优先级在多个位置查找功能清单文件
 *
 * 用法: node find-feature-list.mjs <产品名称> [项目名称]
 *
 * 输出 (JSON):
 *   {
 *     "found": true,
 *     "path": "功能清单/WiNEX-Outpatient.md",
 *     "source": "项目本地",
 *     "productName": "WiNEX-Outpatient"
 *   }
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import os from 'os';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/**
 * 获取技能包的 projects 目录路径
 * 支持多个客户端：Claude Code、CodeBuddy、Trae 等
 */
function getSkillProjectsDir() {
  const possiblePaths = [
    path.resolve(__dirname, '../projects'),
    path.resolve(__dirname, '../../std-req-analysis/projects'),
    path.resolve(__dirname, '../../feature-list-generator/projects'),
    // Claude Code
    path.resolve(os.homedir(), '.claude/skills/std-req-analysis/projects'),
    path.resolve(os.homedir(), '.claude/skills/feature-list-generator/projects'),
    // CodeBuddy
    path.resolve(os.homedir(), '.codebuddy/skills/std-req-analysis/projects'),
    path.resolve(os.homedir(), '.codebuddy/skills/feature-list-generator/projects'),
    // Trae
    path.resolve(os.homedir(), '.trae/skills/std-req-analysis/projects'),
    path.resolve(os.homedir(), '.trae/skills/feature-list-generator/projects'),
  ];

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return p;
    }
  }
  return possiblePaths[0];
}

/**
 * 查找功能清单文件（支持产品名称和模块名称模糊匹配）
 */
function findFeatureList(productName, moduleName = null) {
  if (!productName) {
    return { found: false, error: '产品名称不能为空' };
  }

  // 清理产品名称中的空格和特殊字符
  const cleanProductName = productName.trim().replace(/\s+/g, '');

  // 生成可能的文件名模式（基于产品名称）
  const productPatterns = [
    `${cleanProductName}.md`,
    `${cleanProductName}功能清单.md`,
    `${cleanProductName}-功能清单.md`,
    `${cleanProductName}_功能清单.md`,
    `${cleanProductName.toLowerCase()}.md`,
    `${cleanProductName.toLowerCase()}功能清单.md`,
    `${cleanProductName.toLowerCase()}-功能清单.md`,
    `${cleanProductName.toLowerCase()}_功能清单.md`,
  ];

  // 如果有模块名称，添加模块相关的文件名模式
  const modulePatterns = [];
  if (moduleName) {
    const cleanModuleName = moduleName.trim().replace(/\s+/g, '');
    modulePatterns.push(
      `${cleanProductName}${cleanModuleName}.md`,
      `${cleanProductName}${cleanModuleName}功能清单.md`,
      `${cleanProductName}${cleanModuleName}_功能清单.md`,
      `${cleanProductName}-${cleanModuleName}功能清单.md`,
      `${cleanProductName}_${cleanModuleName}_功能清单.md`,
      `${cleanProductName}-${cleanModuleName}_功能清单_`,
      `${cleanProductName}_${cleanModuleName}_功能清单_`
    );
  }

  // 合并所有可能的文件名
  const allPossibleNames = [...productPatterns, ...modulePatterns];

  // 按优先级搜索的目录
  const searchPaths = [
    { path: path.join(process.cwd(), '功能清单'), source: '项目本地-功能清单目录' },
    { path: path.join(process.cwd(), 'docs'), source: '项目本地-docs目录' },
    { path: process.cwd(), source: '项目本地-根目录' },
    { path: getSkillProjectsDir(), source: '技能包内置' },
  ];

  // 遍历搜索目录
  for (const { path: searchPath, source } of searchPaths) {
    if (!fs.existsSync(searchPath)) continue;

    // 先尝试精确匹配
    for (const fileName of allPossibleNames) {
      const filePath = path.join(searchPath, fileName);
      if (fs.existsSync(filePath)) {
        return {
          found: true,
          path: filePath,
          source: source,
          productName: productName,
          moduleName: moduleName,
          matchType: 'exact'
        };
      }
    }

    // 如果精确匹配未找到，尝试模糊匹配（Glob 方式）
    try {
      const fs = require('fs');
      const files = fs.readdirSync(searchPath);

      for (const file of files) {
        if (!file.endsWith('.md')) continue;

        const fileName = file.toLowerCase();
        const productLower = cleanProductName.toLowerCase();
        const moduleLower = moduleName ? moduleName.toLowerCase() : '';

        // 检查文件名是否包含产品名称（或其简化形式）
        let productMatch = false;

        // 移除常见前缀后的产品名匹配
        const simplifiedProductName = productLower.replace(/^(winex|医务管理|医务)/g, '');
        const simplifiedFileName = fileName.replace(/^(winex|医务管理|医务)/g, '').replace(/功能清单/g, '').replace(/_/g, '').replace(/-/g, '');

        if (fileName.includes(productLower) ||
            simplifiedFileName.includes(simplifiedProductName) ||
            productLower.includes(fileName.replace(/功能清单|_/g, ''))) {
          productMatch = true;
        }

        // 如果有模块名称，也需要匹配模块
        let moduleMatch = true;
        if (moduleName) {
          const simplifiedModuleName = moduleLower.replace(/^(管理|模块)/g, '');
          moduleMatch = fileName.includes(moduleLower) ||
                     simplifiedFileName.includes(simplifiedModuleName);
        }

        if (productMatch && moduleMatch) {
          return {
            found: true,
            path: path.join(searchPath, file),
            source: source,
            productName: productName,
            moduleName: moduleName,
            matchType: 'fuzzy',
            matchedFile: file
          };
        }
      }
    } catch (e) {
      // 读取目录失败，继续
    }
  }

  // 未找到，返回查找信息
  return {
    found: false,
    productName: productName,
    moduleName: moduleName,
    searchedPaths: searchPaths.map(sp => ({ path: sp.path, source: sp.source })),
    possibleNames: allPossibleNames.slice(0, 5) // 返回前5个可能的文件名
  };
}

/**
 * 主函数
 */
async function main() {
  const productName = process.argv[2];
  const projectName = process.argv[3] || null;

  if (!productName) {
    console.error('用法: node find-feature-list.mjs <产品名称> [项目名称]');
    console.error('');
    console.error('示例:');
    console.error('  node find-feature-list.mjs WiNEX-Outpatient');
    console.error('  node find-feature-list.mjs "WiNEX-门诊" WiNEX-Outpatient');
    process.exit(1);
  }

  const result = findFeatureList(productName, projectName);
  console.log(JSON.stringify(result, null, 2));

  // 如果未找到，返回非0退出码
  if (!result.found) {
    process.exit(1);
  }
}

main();
