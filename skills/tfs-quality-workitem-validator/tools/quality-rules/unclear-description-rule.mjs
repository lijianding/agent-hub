import { QualityRule } from './base-rule.mjs';

/**
 * 问题描述不清晰规则
 *
 * 规则一：有效描述为空
 * 规则二：有效描述 < 30字符 && 无附件 && 无具体信息
 */
export class UnclearDescriptionRule extends QualityRule {
  constructor(config = {}) {
    super(config);
    this.ruleName = '问题描述不清晰';
    this.blockReason = '02-描述不清晰';
    this.minValidChars = config.minValidChars || 30;
  }

  /**
   * 检查工作项
   */
  check(workItem) {
    const title = workItem.fields?.['System.Title'] || '';
    const description = workItem.fields?.['System.Description'] || '';
    const currentState = workItem.fields?.['System.State'] || '';
    const submitterName = workItem.fields?.['Pmis.User.Name'] || '提单人';

    // 已关闭的工作项跳过
    if (currentState === 'Closed' || currentState === '已关闭' || currentState === '已验证') {
      return { matched: false };
    }

    // 提取有效描述
    const effectiveDesc = this.extractEffectiveDescription(description);

    // 规则一：有效描述为空
    if (!effectiveDesc) {
      return this.handleClose(workItem, submitterName, '规则一：有效描述为空');
    }

    // 规则二：需全部满足以下条件
    const validCharCount = this.countValidCharacters(effectiveDesc);
    const hasAttachments = this.hasAttachmentLinks(description) || this.hasAttachmentRelations(workItem);
    const hasSpecificInfo = this.hasSpecificInfo(effectiveDesc);

    if (validCharCount < this.minValidChars && !hasAttachments && !hasSpecificInfo) {
      return this.handleClose(workItem, submitterName, `规则二：有效描述仅${validCharCount}字符（少于${this.minValidChars}），无附件，无具体信息`);
    }

    return { matched: false };
  }

  /**
   * 处理关闭操作
   */
  handleClose(workItem, submitterName, reason) {
    return {
      matched: true,
      ruleName: this.ruleName,
      stopPropagation: true,
      operation: 'close',
      fields: {
        'System.State': '已关闭',
        'System.Reason': '需求描述不清（需求没有描述或描述过于简单，根本看不懂需求要实现什么功能）',
        'Microsoft.VSTS.CMMI.Blocked': '是',
        'Winning.Blocked.Reason': this.blockReason
      },
      tags: ['Ai-QA-关闭'],
      comment: `${this.generateMention(submitterName)} Ai质检自动关闭：<br>1、问题描述不清晰，请详细补充问题描述（如：做了什么升级、做什么操作出现了什么问题、复现步骤、错误截图、日志等）；<br>2、如是补单给后端研发条线人员的，请说明是补给谁的。`
    };
  }
}
