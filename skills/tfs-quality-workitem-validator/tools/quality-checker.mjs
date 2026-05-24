import { DuplicateRule } from './quality-rules/duplicate-rule.mjs';
import { SupplementRule } from './quality-rules/supplement-rule.mjs';
import { UnclearDescriptionRule } from './quality-rules/unclear-description-rule.mjs';

/**
 * 质量检查器（责任链模式）
 */
export class QualityChecker {
  constructor(config = {}) {
    this.config = config;
    this.unknownStaffList = []; // 收集未知职工
    this.rules = this.loadRules(config);
  }

  /**
   * 加载规则（按执行顺序）
   */
  loadRules(config) {
    return [
      new DuplicateRule({ client: config.client }),
      new SupplementRule({
        client: config.client,
        staffList: config.staffList || [],
        unknownStaffList: this.unknownStaffList
      }),
      new UnclearDescriptionRule({ client: config.client })
    ];
  }

  /**
   * 批量检查重复工作项
   */
  async batchCheckDuplicates(workItems) {
    const duplicateRule = this.rules.find(r => r instanceof DuplicateRule);
    if (!duplicateRule) return [];

    const duplicateGroups = await duplicateRule.batchCheck(workItems);
    const results = [];

    for (const [fingerprint, group] of duplicateGroups.entries()) {
      const closeItems = await duplicateRule.processDuplicateGroup(group);
      results.push(...closeItems);
    }

    return results;
  }

  /**
   * 检查单个工作项（责任链模式）
   */
  async checkWorkItem(workItem) {
    for (const rule of this.rules) {
      // 跳过 DuplicateRule（批量处理）
      if (rule instanceof DuplicateRule) continue;

      const result = rule.check(workItem);
      if (result.matched) {
        return result;
      }
    }
    return null;
  }

  /**
   * 批量检查工作项
   */
  /**
   * 批量检查工作项（并行处理）
   */
  async batchCheck(workItems) {
    const results = new Map();

    // 并行检查所有工作项
    const checkResults = await Promise.all(
      workItems.map(async workItem => {
        const result = await this.checkWorkItem(workItem);
        if (result) {
          const id = workItem.id;
          if (!id) return null;
          return [String(id), {
            workItemId: id,
            title: workItem.fields?.['System.Title'] || '',
            ...result
          }];
        }
        return null;
      })
    );

    // 将结果存入 Map
    for (const result of checkResults) {
      if (result) {
        const [key, value] = result;
        if (key && value) {
          results.set(key, value);
        }
      }
    }

    return results;
  }

  /**
   * 获取未知职工列表
   */
  getUnknownStaff() {
    return this.unknownStaffList;
  }
}
