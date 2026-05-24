#!/usr/bin/env node
/**
 * 获取 TFS 工作项
 * 调用 tfs2018-integration 技能的 TFSClient
 *
 * 使用方式:
 *   node get-tfs-workitem.mjs <workItemId> [集合提示]
 *
 * 参数说明:
 *   workItemId    - 工作项 ID (必填)
 *   集合提示      - 可选，用于指定集合 (如: 60项目、5.x项目、天津项目、VTE项目、卫数项目)
 *
 * 集合提示示例:
 *   - 60项目 / 5.x项目 / wn_his -> WN_HIS 集合
 *   - 天津项目 / tj -> WN_TJ 集合
 *   - VTE项目 / vte -> WN_Data_Platform 集合
 *   - 卫数项目 / datahis -> WN_DataHis 集合
 *   - 6.0项目 / winning-6.0 -> WINNING-6.0 集合
 *
 * 如果不提供集合提示，将自动跨所有集合搜索工作项
 *
 * 输出格式 (JSON):
 *   {
 *     "id": 1234567,
 *     "title": "需求标题",
 *     "description": "需求描述",
 *     "project": "项目名称",
 *     "collection": "WN_HIS",
 *     "type": "需求",
 *     "state": "已建议",
 *     "assignedTo": "未分配",
 *     "priority": 2,
 *     "url": "http://...",
 *     "fields": {
 *       "System.Title": "...",
 *       "System.Description": "...",
 *       "Winning.Product.Name": "...",
 *       ...
 *     }
 *   }
 */

import path from 'path';
import os from 'os';
import fs from 'fs';

/**
 * 动态查找 TFSClient 路径
 */
function findTFSClientPath() {
  const possiblePaths = [
    // 相对于当前脚本目录的兄弟技能目录
    path.resolve(import.meta.dirname, '../../tfs2018-integration/tools/tfs-client.mjs'),
    // 用户主目录下的 .claude/skills
    path.resolve(os.homedir(), '.claude/skills/tfs2018-integration/tools/tfs-client.mjs'),
    // Windows 特定路径
    path.resolve('C:/Users', os.userInfo().username, '.claude/skills/tfs2018-integration/tools/tfs-client.mjs'),
  ];

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return p;
    }
  }

  return possiblePaths[0]; // 返回默认路径用于错误提示
}

async function main() {
  const workItemId = process.argv[2];
  const collectionHint = process.argv[3]; // 可选：集合提示

  if (!workItemId) {
    console.error('使用方式: node get-tfs-workitem.mjs <workItemId> [集合提示]');
    console.error('');
    console.error('参数:');
    console.error('  workItemId    - 工作项 ID (必填)');
    console.error('  集合提示      - 可选，用于指定集合');
    console.error('');
    console.error('集合提示示例:');
    console.error('  60项目、5.x项目、wn_his      -> WN_HIS 集合');
    console.error('  天津项目、tj                  -> WN_TJ 集合');
    console.error('  VTE项目、vte                  -> WN_Data_Platform 集合');
    console.error('  卫数项目、datahis             -> WN_DataHis 集合');
    console.error('  6.0项目、winning-6.0          -> WINNING-6.0 集合');
    console.error('');
    console.error('如果不提供集合提示，将自动跨所有集合搜索工作项');
    process.exit(1);
  }

  try {
    // 动态导入 TFSClient
    const tfsClientPath = findTFSClientPath();
    const tfsClientModule = await import(`file://${tfsClientPath}`);
    const TFSClient = tfsClientModule.default;
    const { getWorkItemById } = tfsClientModule;

    // 使用便捷静态方法获取工作项
    // 如果提供了集合提示，使用指定集合；否则跨集合搜索
    const workItem = await getWorkItemById(workItemId, collectionHint, !collectionHint);

    // 提取常用字段
    const fields = workItem.fields || {};

    // 尝试从 URL 中提取集合信息
    const collection = extractCollectionFromUrl(workItem.url || '');

    const result = {
      id: workItem.id,
      title: fields['System.Title'] || '',
      description: fields['System.Description'] || '',
      project: fields['System.TeamProject'] || '',
      collection: collection,
      type: fields['System.WorkItemType'] || '',
      state: fields['System.State'] || '',
      assignedTo: fields['System.AssignedTo']?.displayName || '未分配',
      priority: fields['Microsoft.VSTS.Common.Priority'] || null,
      reason: fields['System.Reason'] || '',
      createdDate: fields['System.CreatedDate'] || '',
      changedDate: fields['System.ChangedDate'] || '',
      url: workItem.url || '',
      fields: {
        'System.Title': fields['System.Title'],
        'System.Description': fields['System.Description'],
        'System.TeamProject': fields['System.TeamProject'],
        'System.WorkItemType': fields['System.WorkItemType'],
        'System.State': fields['System.State'],
        'System.AssignedTo': fields['System.AssignedTo']?.displayName || '未分配',
        'Microsoft.VSTS.Common.Priority': fields['Microsoft.VSTS.Common.Priority'],
        'System.Reason': fields['System.Reason'],
        'System.CreatedDate': fields['System.CreatedDate'],
        'System.ChangedDate': fields['System.ChangedDate'],
        'Winning.Product.Name': fields['Winning.Product.Name'] || '',
        'Winning.RDC.Name': fields['Winning.RDC.Name'] || '',
        'Winning.Demand.Analysis': fields['Winning.Demand.Analysis'] || '',
      }
    };

    console.log(JSON.stringify(result, null, 2));

  } catch (error) {
    console.error(JSON.stringify({
      error: error.message,
      statusCode: error.statusCode
    }));
    process.exit(1);
  }
}

/**
 * 从 URL 中提取集合名称
 */
function extractCollectionFromUrl(url) {
  const collections = ['WINNING-6.0', 'WN_HIS', 'WN_TJ', 'WN_Data_Platform', 'WN_DataHis'];
  for (const collection of collections) {
    if (url.includes(`/${collection}`)) {
      return collection;
    }
  }
  return null;
}

main();
