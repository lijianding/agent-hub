#!/usr/bin/env node
/**
 * 批量为 TFS 工作项添加标签
 * 用法: node batch-add-tag.mjs <workItemIds> <tag>
 * 示例: node batch-add-tag.mjs "1046230,1063558" "已合并260330"
 */

import { fileURLToPath } from 'url';
import path from 'path';
import fs from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// 查找 tfs2018-integration 技能目录
function findTfsIntegrationPath() {
  const possiblePaths = [
    path.resolve(__dirname, '../../tfs2018-integration/tools/tfs-client.mjs'),
    path.resolve(__dirname, '../../../tfs2018-integration/tools/tfs-client.mjs'),
    path.resolve(process.env.HOME || process.env.USERPROFILE, '.claude/skills/tfs2018-integration/tools/tfs-client.mjs'),
  ];

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return pathToFileURL(p).href;
    }
  }

  throw new Error(`无法找到 tfs-client.mjs`);
}

function pathToFileURL(filePath) {
  const absolutePath = path.resolve(filePath);
  if (process.platform === 'win32') {
    return new URL(`file:///${absolutePath.replace(/\\/g, '/')}`);
  }
  return new URL(`file://${absolutePath}`);
}

async function importTFSClient() {
  try {
    const tfsModuleUrl = findTfsIntegrationPath();
    const TFSClientModule = await import(tfsModuleUrl);
    return TFSClientModule.default;
  } catch (error) {
    console.error('无法导入 TFS 客户端:', error.message);
    process.exit(2);
  }
}

async function main() {
  const args = process.argv.slice(2);

  if (args.length < 2) {
    console.error('用法: node batch-add-tag.mjs <workItemIds> <tag>');
    console.error('示例: node batch-add-tag.mjs "1046230,1063558" "已合并260330"');
    process.exit(1);
  }

  const TFSClient = await importTFSClient();
  const idsStr = args[0];
  const tag = args[1];

  const workItemIds = idsStr.split(',').map(id => id.trim()).filter(id => id);

  console.log(`准备为 ${workItemIds.length} 个工作项添加标签 "${tag}"...`);
  console.log('');

  const results = { success: [], failed: [], skipped: [] };

  for (const id of workItemIds) {
    try {
      const client = new TFSClient();
      const witApi = await client.getWorkItemApi();

      const currentWorkItem = await witApi.getWorkItem(id);
      const currentTags = currentWorkItem.fields['System.Tags'] || '';
      const existingTagList = currentTags
        ? currentTags.split(';').map(t => t.trim()).filter(t => t)
        : [];

      if (existingTagList.includes(tag)) {
        console.log(`[${id}] ⊘ 标签已存在，跳过`);
        results.skipped.push({ id });
      } else {
        const finalTagList = [...new Set([...existingTagList, tag])];
        const finalTags = finalTagList.join('; ');

        const document = [{
          op: 'replace',
          path: '/fields/System.Tags',
          value: finalTags
        }];

        await witApi.updateWorkItem(null, document, id);
        console.log(`[${id}] ✓ 标签添加成功`);
        results.success.push({ id });
      }
    } catch (error) {
      console.log(`[${id}] ✗ 失败: ${error.message}`);
      results.failed.push({ id, error: error.message });
    }

    // 避免请求过快
    await new Promise(resolve => setTimeout(resolve, 100));
  }

  console.log('');
  console.log('=== 批量操作完成 ===');
  console.log(`成功: ${results.success.length}`);
  console.log(`跳过(已存在): ${results.skipped.length}`);
  console.log(`失败: ${results.failed.length}`);

  if (results.failed.length > 0) {
    console.log('\n失败列表:');
    results.failed.forEach(f => console.log(`  [${f.id}] ${f.error}`));
  }

  process.exit(results.failed.length > 0 ? 1 : 0);
}

main();
