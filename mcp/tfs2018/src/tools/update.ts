/**
 * 工作项更新工具
 */

import { getTFSClient, loadConfig, makeHttpRequest } from '../utils/tfs-client.js';
import { marked } from 'marked';

/**
 * TFS 富文本字段集合 —— 这些字段存储 HTML，需要对 Markdown 做转换
 */
const RICH_TEXT_FIELDS = new Set([
  'System.Description',
  'Microsoft.VSTS.Common.AcceptanceCriteria',
  'Microsoft.VSTS.TCM.ReproSteps',
  'System.History',
]);

/**
 * 判断值是否包含 Markdown 语法特征
 */
function looksLikeMarkdown(text: string): boolean {
  if (typeof text !== 'string') return false;
  // 包含常见 Markdown 语法模式
  return /(?:^|\n)\s{0,3}#{1,6}\s/.test(text)      // 标题 # ## ###
    || /\*\*[^*]+\*\*/.test(text)                    // 加粗 **bold**
    || /__[^_]+__/.test(text)                        // 加粗 __bold__
    || /(?<!\*)\*[^*]+\*(?!\*)/.test(text)           // 斜体 *italic*
    || /\n\s*[-*+]\s/.test(text)                     // 无序列表 - * +
    || /\n\s*\d+\.\s/.test(text)                     // 有序列表 1. 2.
    || /\n{2,}/.test(text)                           // 多空行（段落分隔）
    || /\[.+\]\(.+\)/.test(text)                     // 链接 [text](url)
    || /`[^`]+`/.test(text)                          // 行内代码 `code`
    || /\n\s*>\s/.test(text)                         // 引用 > text
    || /\n\s*---+\s*$/.test(text)                    // 分隔线 ---
    || /\|.+\|/.test(text)                           // 表格 | a | b |
  ;
}

/**
 * 将 Markdown 转换为 TFS 兼容的 HTML
 */
function markdownToHtml(md: string): string {
  // marked 配置：生成干净的 HTML 片段
  return marked.parse(md, { async: false }) as string;
}

/**
 * 如果字段是富文本字段且值包含 Markdown，则转换为 HTML
 */
function convertIfNeeded(fieldPath: string, value: any): any {
  if (typeof value !== 'string') return value;
  if (!RICH_TEXT_FIELDS.has(fieldPath) && !looksLikeMarkdown(value)) return value;
  // 对富文本字段，始终尝试转换 Markdown
  if (RICH_TEXT_FIELDS.has(fieldPath) || looksLikeMarkdown(value)) {
    return markdownToHtml(value);
  }
  return value;
}

/**
 * 解析标签字符串为数组
 */
function parseTags(tagsStr: string): string[] {
  if (!tagsStr || typeof tagsStr !== 'string') return [];
  return tagsStr
    .split(';')
    .map(tag => tag.trim())
    .filter(tag => tag.length > 0);
}

/**
 * 合并标签，去除重复
 */
function mergeTags(existingTags: string[], newTags: string[]): string {
  const existingSet = new Set(existingTags.map(tag => tag.toLowerCase()));
  const uniqueNewTags = newTags.filter(tag => !existingSet.has(tag.toLowerCase()));
  return [...existingTags, ...uniqueNewTags].join(';');
}

/**
 * 更新工作项
 */
export async function updateWorkItem(
  workItemId: number,
  updates: Record<string, any>,
  comment?: string
): Promise<any> {
  const client = getTFSClient();
  const document: any[] = [];
  const processedUpdates = { ...updates };

  // 处理标签字段：以附加形式添加，避免覆盖现有标签
  if ('System.Tags' in updates) {
    const workItem = await client.getWorkItem(workItemId);
    const existingTagsStr = workItem.fields?.['System.Tags'] || '';
    const existingTags = parseTags(existingTagsStr);
    const newTags = parseTags(updates['System.Tags']);
    processedUpdates['System.Tags'] = mergeTags(existingTags, newTags);
  }

  // 构建 JSON Patch 文档
  // 注意：TFS API 使用 'replace' 操作来更新字段（包括新增和修改）
  // 对富文本字段自动将 Markdown 转换为 HTML
  for (const [fieldPath, value] of Object.entries(processedUpdates)) {
    document.push({
      op: 'replace',
      path: `/fields/${fieldPath}`,
      value: convertIfNeeded(fieldPath, value)
    });
  }

  // 添加历史记录注释（Markdown 转 HTML）
  if (comment) {
    document.push({
      op: 'add',
      path: '/fields/System.History',
      value: convertIfNeeded('System.History', comment)
    });
  }

  // 发送更新请求
  // 添加 bypassRules=true 以绕过某些字段验证规则
  const config = await loadConfig();
  const updateUrl = `${config.serverUrl}/_apis/wit/workitems/${workItemId}?api-version=4.1&bypassRules=true`;

  const updateResponse = await makeHttpRequest(
    updateUrl,
    'PATCH',
    JSON.stringify(document),
    { 'Content-Type': 'application/json-patch+json' }
  );

  if (updateResponse.statusCode !== 200) {
    throw new Error(`更新工作项失败: HTTP ${updateResponse.statusCode}\n${updateResponse.body}`);
  }

  const updatedWorkItem = JSON.parse(updateResponse.body);

  return {
    success: true,
    workItemId,
    updatedFields: Object.keys(updates),
    revision: updatedWorkItem.rev,
    message: `成功更新工作项 ${workItemId}`,
    workItem: {
      id: updatedWorkItem.id,
      title: updatedWorkItem.fields?.['System.Title'] || '',
      state: updatedWorkItem.fields?.['System.State'] || '',
      type: updatedWorkItem.fields?.['System.WorkItemType'] || ''
    }
  };
}

/**
 * 添加标签到工作项
 */
export async function addTags(
  workItemId: number,
  tags: string
): Promise<any> {
  const tagsStr = Array.isArray(tags) ? tags.join(';') : tags;
  return await updateWorkItem(workItemId, { 'System.Tags': tagsStr });
}

/**
 * 更改工作项状态
 */
export async function changeState(
  workItemId: number,
  newState: string,
  reason?: string
): Promise<any> {
  const updates: Record<string, any> = { 'System.State': newState };
  if (reason) {
    updates['System.Reason'] = reason;
  }
  return await updateWorkItem(workItemId, updates);
}

/**
 * 指派工作项
 */
export async function assignTo(
  workItemId: number,
  assignedTo: string
): Promise<any> {
  return await updateWorkItem(workItemId, { 'System.AssignedTo': assignedTo });
}

/**
 * 添加评论
 */
export async function addComment(
  workItemId: number,
  comment: string
): Promise<any> {
  return await updateWorkItem(workItemId, {}, comment);
}
