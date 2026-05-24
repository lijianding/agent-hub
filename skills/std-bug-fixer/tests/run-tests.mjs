#!/usr/bin/env node
/**
 * 测试运行器
 * 运行 std-bug-fixer 的所有单元测试
 */

import { execSync } from 'child_process';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const testsDir = __dirname;

console.log('╔═══════════════════════════════════════════════════════════════╗');
console.log('║           std-bug-fixer 单元测试套件                          ║');
console.log('╚═══════════════════════════════════════════════════════════════╝\n');

const args = process.argv.slice(2);
const verbose = args.includes('--verbose') || args.includes('-v');
const watch = args.includes('--watch') || args.includes('-w');

let command = 'node --test';
const nodeArgs = [];

if (verbose) {
  nodeArgs.push('--verbose');
}

if (watch) {
  nodeArgs.push('--watch');
}

if (nodeArgs.length > 0) {
  command += ` ${nodeArgs.join(' ')}`;
}

command += ` "${testsDir}"`;

console.log(`运行命令: ${command}\n`);

try {
  const startTime = Date.now();
  const output = execSync(command, {
    cwd: path.dirname(testsDir),
    encoding: 'utf-8',
    stdio: 'inherit'
  });
  const duration = ((Date.now() - startTime) / 1000).toFixed(2);

  console.log(`\n✅ 测试完成 (耗时: ${duration}秒)`);
  process.exit(0);
} catch (error) {
  console.error(`\n❌ 测试失败: ${error.message}`);
  process.exit(1);
}
