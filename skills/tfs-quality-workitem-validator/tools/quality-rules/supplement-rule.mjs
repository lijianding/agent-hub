import { QualityRule } from './base-rule.mjs';
import { findStaffMatch, buildDomainAccount } from '../staff-matcher.mjs';
import { SUPPLEMENT_CONFIG, RegexBuilder } from './supplement-config.mjs';

/**
 * 补单规则（三个场景）
 *
 * 场景一：补单但未指定人员 → 关闭操作
 * 场景二：补单或转派，且指定了已知人员 → 转派操作（无评论）
 * 场景三：补单或转派，但指定的人员未知 → 记录未知职工，停止后续
 */
export class SupplementRule extends QualityRule {
  constructor(config = {}) {
    super(config);
    this.ruleName = '补单';
    this.staffList = config.staffList || [];
    this.unknownStaffList = config.unknownStaffList || [];

    // 使用配置化排除词
    this.fullPhraseExcludes = SUPPLEMENT_CONFIG.FULL_PHRASE_EXCLUDES;

    // 构建三模式正则
    // 模式1：分隔符模式（明确分隔符，准确度高）
    this.separatorPattern = RegexBuilder.buildSeparatorPattern();

    // 模式2：边界模式（前缀 + 姓名，排除业务词汇）
    this.boundaryPattern = RegexBuilder.buildBoundaryPattern();

    // 模式3：括号模式
    this.bracketPattern = RegexBuilder.buildBracketPattern();
  }

  /**
   * 检查姓名是否应该被排除（业务词汇）
   * @param {string} name - 提取的姓名
   * @returns {boolean} - 是否应该排除
   */
  shouldExcludeName(name) {
    // 检查是否是业务词汇
    if (RegexBuilder.isBusinessTerm(name)) {
      return true;
    }
    return false;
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

    // 过滤系统操作日志后，合并标题和描述进行匹配
    const filteredDescription = this.filterSystemLogs(description);
    const text = title + '\n' + filteredDescription;

    // 检查是否包含补单关键词
    // 支持 to 前缀（英文格式，空格可选，不区分大小写）
    const hasKeyword = /补单|转派|指派给|转给|\bto\b/i.test(text);
    // 检查括号内是否有已知的职工姓名（避免误识别业务术语）
    const bracketNamePattern = /(?:【|『|\[|\(|（)([\u4e00-\u9fa5]{2,4})(?:】|』|\]|\)|\】)/g;
    let hasBracketName = false;
    let bracketMatch;
    while ((bracketMatch = bracketNamePattern.exec(text)) !== null) {
      const bracketContent = bracketMatch[1];
      // 只有当括号内容在职工映射表中存在时，才认为有括号格式的姓名
      const match = findStaffMatch(bracketContent, this.staffList, ['name']);
      if (match) {
        hasBracketName = true;
        break;
      }
    }
    // 检查后缀模式：姓名处理（李海波处理、李海波(9640)处理）
    // 只有当提取的姓名在职工映射表中存在时，才认为有后缀格式的姓名
    const suffixNamePattern = /([\u4e00-\u9fa5]{2,3})(?:\(\d{3,6}\))?(处理|跟进|负责)/g;
    let hasSuffixName = false;
    let suffixMatch;
    while ((suffixMatch = suffixNamePattern.exec(text)) !== null) {
      const suffixContent = suffixMatch[1];  // 姓名部分
      // 只有当姓名在职工映射表中存在时，才认为有后缀格式的姓名
      const match = findStaffMatch(suffixContent, this.staffList, ['name']);
      if (match) {
        hasSuffixName = true;
        break;
      }
    }

    if (!hasKeyword && !hasBracketName && !hasSuffixName) {
      return { matched: false };
    }

    // 检查是否包含排除的完整短语
    // 但如果检测到括号内是已知职工（hasBracketName=true）或后缀格式已知职工（hasSuffixName=true），则跳过此检查
    // 优先处理明确的转派需求，如【王鹏】、【彭杰】、李海波处理等
    if (!hasBracketName && !hasSuffixName && this.fullPhraseExcludes) {
      for (const exclude of this.fullPhraseExcludes) {
        if (text.includes(exclude)) {
          return { matched: false };
        }
      }
    }

    // 提取姓名
    const names = this.extractNames(text);

    if (names.length === 0) {
      // 场景一：补单但未指定人员 → 关闭操作
      return this.handleCloseIncomplete(workItem, submitterName);
    }

    // 场景二/三：尝试匹配第一个提取的姓名
    const detectedName = names[0];
    const match = findStaffMatch(detectedName, this.staffList, ['name']);

    if (match) {
      // 场景二：指定了已知人员 → 转派操作（无评论）
      return this.handleAssign(workItem, match.staff);
    } else {
      // 场景三：指定了未知人员 → 记录未知职工
      if (this.unknownStaffList) {
        this.unknownStaffList.push({
          workItemId: workItem.id,
          detectedName,
          title: workItem.fields?.['System.Title'] || ''
        });
      }
      return {
        matched: true,
        ruleName: '补单转派-未知职工',
        stopPropagation: true,
        operation: 'none',
        fields: {},
        tags: [],
        comment: ''
      };
    }
  }

  /**
   * 提取文本中的姓名（三模式设计）
   *
   * 优先级：
   * 1. 分隔符模式（准确度高）- 补单给XXX、补给XXX、转给XXX
   * 2. 边界模式（补充模式）- 补XXX、转XXX（排除业务词）
   * 3. 括号模式（独立模式）- 【XXX】、[XXX]、（XXX）
   *
   * 支持格式：补单给XXX、补给XXX、补：XXX、转给XXX、补XXX、转XXX、(xxx)、（xxx）、[xxx]、【xxx】、『xxx』等
   */
  extractNames(text) {
    const names = [];
    let match;

    // 模式1：分隔符模式（准确度高，优先）
    // 匹配：补单给XXX、补给XXX、补：XXX、转给XXX、指派给XXX
    this.separatorPattern.lastIndex = 0;
    while ((match = this.separatorPattern.exec(text)) !== null) {
      const name = match[1];
      if (/^[\u4e00-\u9fa5]{2,3}$/.test(name) && !this.shouldExcludeName(name)) {
        names.push(name);
      }
    }

    // 模式2：边界模式（作为补充，仅匹配已知职工）
    // 匹配：补XXX、转XXX（但排除补单、转科等业务词）
    this.boundaryPattern.lastIndex = 0;
    while ((match = this.boundaryPattern.exec(text)) !== null) {
      const name = match[1];
      // 只提取在职工映射表中存在的姓名（避免误识别业务术语）
      const staffMatch = findStaffMatch(name, this.staffList, ['name']);
      if (staffMatch && /^[\u4e00-\u9fa5]{2,3}$/.test(name) && !this.shouldExcludeName(name)) {
        names.push(name);
      }
    }

    // 模式3：括号模式（仅匹配已知职工，避免误识别业务术语）
    // 匹配：【XXX】、[XXX]、（XXX）、(XXX)、『XXX』
    this.bracketPattern.lastIndex = 0;
    while ((match = this.bracketPattern.exec(text)) !== null) {
      const name = match[1];
      // 只提取在职工映射表中存在的姓名
      const staffMatch = findStaffMatch(name, this.staffList, ['name']);
      if (staffMatch && /^[\u4e00-\u9fa5]{2,4}$/.test(name)) {
        names.push(name);
      }
    }

    // 模式4：后缀模式（姓名处理、姓名(工号)处理）
    // 匹配：李海波处理、李海波(9640)处理、王鹏跟进
    const suffixPattern = /([\u4e00-\u9fa5]{2,3})(?:\((\d{3,6})\))?(处理|跟进|负责)/g;
    suffixPattern.lastIndex = 0;
    while ((match = suffixPattern.exec(text)) !== null) {
      const name = match[1];        // 姓名
      const employeeId = match[2];  // 工号（可选）

      let matchedStaff = null;

      if (employeeId) {
        // 优先通过工号匹配（更精确）
        matchedStaff = this.staffList.find(s => s.employeeId === employeeId);
      }

      if (!matchedStaff) {
        // 工号不匹配或无工号，通过姓名匹配
        const staffMatch = findStaffMatch(name, this.staffList, ['name']);
        if (staffMatch) {
          matchedStaff = staffMatch.staff;
        }
      }

      if (matchedStaff) {
        names.push(matchedStaff.name);
      }
    }

    // 去重后返回
    return [...new Set(names)];
  }

  /**
   * 处理转派操作（场景二，无评论）
   */
  handleAssign(workItem, staff) {
    const domainAccount = buildDomainAccount(staff);
    return {
      matched: true,
      ruleName: '补单转派',
      stopPropagation: true,
      operation: 'assign',
      fields: {
        'System.AssignedTo': domainAccount
      },
      tags: ['Ai-QA-转派'],
      comment: '' // 场景二不加评论
    };
  }

  /**
   * 处理补单信息不完整（场景一，关闭操作）
   */
  handleCloseIncomplete(workItem, submitterName) {
    return {
      matched: true,
      ruleName: '补单信息不完整',
      stopPropagation: true,
      operation: 'close',
      fields: {
        'System.State': '已关闭',
        'System.Reason': '需求描述不清（需求没有描述或描述过于简单，根本看不懂需求要实现什么功能）',
        'Microsoft.VSTS.CMMI.Blocked': '是',
        'Winning.Blocked.Reason': '02-描述不清晰'
      },
      tags: ['Ai-QA-关闭'],
      comment: `${this.generateMention(submitterName)} Ai质检自动关闭：<br>- 识别为后补单，但未识别出补给谁的，请补充后重新激活单子。`
    };
  }
}
