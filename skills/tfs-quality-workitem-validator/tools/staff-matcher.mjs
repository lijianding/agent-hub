#!/usr/bin/env node
/**
 * Staff Matcher Module
 * 职工匹配模块
 *
 * 使用正则边界匹配，避免误匹配
 * 例如：职工名"王三"不会匹配"第三期修复"中的"三"
 */

/**
 * 从文本中查找匹配的职工
 * @param {string} text - 要搜索的文本（标题或描述）
 * @param {Array} staffList - 职工列表
 * @param {Array} priority - 匹配优先级，如 ["name", "employeeId", "account"]
 * @returns {Object|null} 匹配结果 { staff, matchedBy, matchedValue } 或 null
 */
export function findStaffMatch(text, staffList, priority = ['name', 'employeeId', 'account']) {
  const searchText = text || '';

  // 使用正则边界匹配，避免部分匹配误伤
  // 例如：职工名"王三"不会匹配"第三期修复"中的"三"
  for (const type of priority) {
    for (const staff of staffList) {
      const keyword = staff[type];
      if (!keyword) continue;

      // 判断关键词类型：纯数字（工号）或包含中文/字母（姓名、账号）
      const isNumeric = /^\d+$/.test(keyword);

      let regex;
      if (isNumeric) {
        // 工号：使用 \b 边界（数字边界有效）
        regex = new RegExp(`\\b${keyword}\\b`, 'u');
      } else {
        // 姓名和账号：使用 Unicode 边界（中文、字母、数字）
        // (?<!\w) 确保前面不是单词字符
        // (?!\w) 确保后面不是单词字符
        try {
          regex = new RegExp(`(?<!\\w)${keyword}(?!\\w)`, 'u');
        } catch {
          // 如果不支持 lookbehind/lookahead，使用替代方案
          regex = new RegExp(`(?:^|[^\\w\\d])${keyword}(?:$|[^\\w\\d])`, 'u');
        }
      }

      if (regex.test(searchText)) {
        return {
          staff,
          matchedBy: type,
          matchedValue: keyword
        };
      }
    }
  }

  return null;
}

/**
 * 从工作项中查找匹配的职工
 * @param {Object} workItem - TFS 工作项对象
 * @param {Array} staffList - 职工列表
 * @param {Array} priority - 匹配优先级
 * @returns {Object|null} 匹配结果或null
 */
export function findStaffInWorkItem(workItem, staffList, priority) {
  const title = workItem.fields?.['System.Title'] || '';
  const description = workItem.fields?.['System.Description'] || '';

  // 先在标题中查找
  let match = findStaffMatch(title, staffList, priority);
  if (match) {
    return { ...match, source: 'title' };
  }

  // 再在描述中查找
  match = findStaffMatch(description, staffList, priority);
  if (match) {
    return { ...match, source: 'description' };
  }

  return null;
}

/**
 * 批量匹配工作项
 * @param {Array} workItems - TFS 工作项数组
 * @param {Array} staffList - 职工列表
 * @param {Array} priority - 匹配优先级
 * @returns {Map} 工作项ID -> 匹配结果的映射
 */
export function batchMatchWorkItems(workItems, staffList, priority) {
  const results = new Map();

  for (const workItem of workItems) {
    const match = findStaffInWorkItem(workItem, staffList, priority);
    if (match) {
      results.set(String(workItem.id), match);
    }
  }

  return results;
}

/**
 * 域名常量
 */
export const DOMAIN = 'WINNING';

/**
 * 构建完整域账号
 * @param {Object} staff - 职工对象
 * @returns {string} 完整域账号，如 WINNING\xzw1
 */
export function buildDomainAccount(staff) {
  if (!staff || !staff.account) {
    throw new Error('职工对象无效或缺少 account 字段');
  }
  return `${DOMAIN}\\${staff.account}`;
}

// 导出供测试使用
export default {
  findStaffMatch,
  findStaffInWorkItem,
  batchMatchWorkItems,
  buildDomainAccount,
  DOMAIN
};
