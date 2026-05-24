import { QualityRule } from './base-rule.mjs';

/**
 * 重复工作项规则（批量检查，使用原始描述）
 *
 * 判定：标题 + 原始描述 + 客户名称 完全相同
 * 处理：保留修订次数多的，关闭其他重复项
 */
export class DuplicateRule extends QualityRule {
  constructor(config = {}) {
    super(config);
    this.ruleName = '重复工作项';
    this.blockReason = '03-重复工作项';
  }

  /**
   * 批量检查重复工作项
   * @returns {Map} 内容指纹 -> 工作项列表
   */
  batchCheck(workItems) {
    const duplicateGroups = new Map();

    // 跳过已关闭的工作项
    const openItems = workItems.filter(wi => {
      const state = wi.fields?.['System.State'] || '';
      return state !== 'Closed' && state !== '已关闭';
    });

    // 构建内容指纹（使用原始描述，不提取）
    for (const workItem of openItems) {
      const fingerprint = this.getContentFingerprint(workItem);
      if (!fingerprint) continue;

      if (!duplicateGroups.has(fingerprint)) {
        duplicateGroups.set(fingerprint, []);
      }
      duplicateGroups.get(fingerprint).push(workItem);
    }

    // 返回重复组（数量 > 1）
    const result = new Map();
    for (const [fingerprint, items] of duplicateGroups.entries()) {
      if (items.length > 1) {
        result.set(fingerprint, items);
      }
    }
    return result;
  }

  /**
   * 获取内容指纹（使用原始描述）
   */
  getContentFingerprint(workItem) {
    const title = this.stripHtmlTags(workItem.fields?.['System.Title'] || '');
    const description = this.stripHtmlTags(workItem.fields?.['System.Description'] || '');
    const customerName = workItem.fields?.['Winning.Custom.Name'] || '';

    if (!title && !description) return null;

    return JSON.stringify({ title, description, customerName });
  }

  /**
   * 处理重复组，返回要关闭的工作项列表
   */
  async processDuplicateGroup(duplicateGroup) {
    // 获取修订次数并排序（增加错误处理）
    const itemsWithRevision = await Promise.all(
      duplicateGroup.map(async (wi) => {
        try {
          const revisionCount = await this.client.getWorkItemRevisionCount(wi.id);
          return { workItem: wi, revisionCount };
        } catch (error) {
          // 如果查询失败，使用默认值
          console.warn(`获取工作项 #${wi.id} 修订次数失败: ${error.message}`);
          return { workItem: wi, revisionCount: 0 };
        }
      })
    );

    // 按修订次数降序排序，次数相同则按 ID 升序排序
    itemsWithRevision.sort((a, b) => {
      if (b.revisionCount !== a.revisionCount) {
        return b.revisionCount - a.revisionCount;
      }
      return a.workItem.id - b.workItem.id;
    });

    const keepItem = itemsWithRevision[0];
    const closeItems = itemsWithRevision.slice(1);

    return closeItems.map(item => ({
      workItemId: item.workItem.id,
      operation: 'close',
      fields: {
        'System.State': '已关闭',
        'System.Reason': '需求提交多次（同一家医院同一功能要求提交超过一次）',
        'Microsoft.VSTS.CMMI.Blocked': '是',
        'Winning.Blocked.Reason': this.blockReason
      },
      tags: ['Ai-QA-关闭'],
      comment: `Ai质检自动关闭：重复工作项<br>- 该工作项与 #${keepItem.workItem.id} 重复<br>- 保留工作项 #${keepItem.workItem.id}`,
      stopPropagation: true
    }));
  }

  // 单个检查不使用（批量规则）
  check(workItem) {
    return { matched: false };
  }
}
