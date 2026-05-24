#!/usr/bin/env node
/**
 * 功能清单查找工具
 * std-req-eval 技能专用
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
 */
function getSkillProjectsDir() {
  const possiblePaths = [
    path.resolve(__dirname, '../projects'),
    path.resolve(__dirname, '../../std-req-eval/projects'),
    path.resolve(os.homedir(), '.claude/skills/std-req-eval/projects'),
  ];

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return p;
    }
  }
  return possiblePaths[0];
}

/**
 * 查找功能清单文件
 */
function findFeatureList(productName, projectName = null) {
  if (!productName) {
    return { found: false, error: '产品名称不能为空' };
  }

  // 可能的文件名
  const possibleNames = [
    `${productName}.md`,
    `${productName}功能清单.md`,
    `${productName}-功能清单.md`,
    `${productName.toLowerCase()}.md`,
    `${productName.toLowerCase()}功能清单.md`,
  ];

  if (projectName) {
    possibleNames.push(
      `${projectName}.md`,
      `${projectName}功能清单.md`,
      `${projectName}-功能清单.md`,
      `${projectName.toLowerCase()}.md`,
      `${projectName.toLowerCase()}功能清单.md`
    );
  }

  // 按优先级搜索的目录
  const searchPaths = [
    { path: path.join(process.cwd(), '功能清单'), source: '项目本地-功能清单目录' },
    { path: path.join(process.cwd(), 'docs'), source: '项目本地-docs目录' },
    { path: process.cwd(), source: '项目本地-根目录' },
    { path: getSkillProjectsDir(), source: '技能包内置' },
  ];

  // 遍历搜索
  for (const { path: searchPath, source } of searchPaths) {
    if (!fs.existsSync(searchPath)) continue;

    for (const fileName of possibleNames) {
      const filePath = path.join(searchPath, fileName);
      if (fs.existsSync(filePath)) {
        return {
          found: true,
          path: filePath,
          source: source,
          productName: productName,
          projectName: projectName
        };
      }
    }
  }

  // 未找到，返回查找信息
  return {
    found: false,
    productName: productName,
    projectName: projectName,
    searchedPaths: searchPaths.map(sp => ({ path: sp.path, source: sp.source })),
    possibleNames: possibleNames.slice(0, 5) // 只返回前5个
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
