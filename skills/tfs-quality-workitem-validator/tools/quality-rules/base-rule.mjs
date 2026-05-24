/**
 * 质量规则基类
 */
export class QualityRule {
  constructor(config = {}) {
    this.config = config;
    this.name = this.constructor.name;
    this.client = config.client || null;
  }

  /**
   * 检查工作项，返回统一格式
   * @returns {Object} { matched, stopPropagation, operation, fields, tags, comment }
   */
  check(workItem) {
    throw new Error('check() method must be implemented');
  }

  /**
   * 过滤 TFS 系统操作日志
   * 系统日志格式：2026/3/2 18:20:46 x_xh(徐晓晖)执行动作：激活，重新打开需求。
   * @param {string} text - 原始文本
   * @returns {string} 过滤后的文本
   */
  filterSystemLogs(text) {
    if (!text) return '';
    // 系统日志行特征：日期时间 + 账号(姓名) + 执行动作
    const systemLogPattern = /^\d{4}\/\d{1,2}\/\d{1,2}\s+\d{1,2}:\d{2}:\d{2}\s+[a-zA-Z0-9_]+[（\(][^）)]+[）\)]执行动作.*$/gm;
    return text.replace(systemLogPattern, '').trim();
  }

  /**
   * 提取有效描述（用于非重复检测规则）
   * @param {string} description - 原始描述
   * @returns {string} 提取后的有效描述
   */
  extractEffectiveDescription(description) {
    if (!description) return '';

    // 过滤系统操作日志
    let content = this.filterSystemLogs(description);

    // WiNEX 模板：提取【详细调研结果】...【分析者描述】之间内容
    const winexPattern = /【详细调研结果】([\s\S]*?)【分析者描述】/i;
    const winexMatch = winexPattern.exec(content);
    if (winexMatch) {
      return this.stripHtmlTags(winexMatch[1]).trim();
    }

    // 协同平台模板：逐行排除模板文字
    const coopTemplateLines = [
      '(登记来自协同平台)',
      '一、系统描述',
      '1、系统、模块：',
      '2、系统版本（公共版XX版本、单独版）：',
      '二、问题背景',
      '1、问题描述：',
      '2、出现原因(升级或特殊操作、特殊数据)：',
      '3、出现模块：',
      '4、错误日志（前、后台报错日志或截图）：',
      '5、问题产生频率(是否偶发现像)：',
      '三、联系人（姓名、电话、QQ等）：'
    ];

    for (const line of coopTemplateLines) {
      content = content.replace(line, '');
    }
    return this.stripHtmlTags(content).trim();
  }

  /**
   * 清理 HTML 标签
   */
  stripHtmlTags(html) {
    if (!html) return '';
    return html.replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim();
  }

  /**
   * 检查是否有附件链接
   */
  hasAttachmentLinks(description) {
    return /https:\/\/weberp\.winning\.com\.cn\/attachment\//i.test(description);
  }

  /**
   * 检查是否有附件关联
   */
  hasAttachmentRelations(workItem) {
    const relations = workItem.relations || [];
    return relations.some(r => r.rel === 'AttachedFile');
  }

  /**
   * 计算有效字符数（汉字、字母、数字）
   */
  countValidCharacters(text) {
    if (!text) return 0;
    const matches = text.match(/[\u4e00-\u9fa5\u3000-\u303fa-zA-Z0-9]/g);
    return matches ? matches.length : 0;
  }

  /**
   * 检查是否有具体信息（单号、工号、密码等）
   */
  hasSpecificInfo(text) {
    if (!text) return false;
    const patterns = [
      /(?:单号|订单号|入库单号)[：:\s]*[A-Z0-9]{10,}/i,
      /工号\s*\d+\s*密码/i,
      /账号\s*\S+\s*密码/i,
      /密码\s*[a-zA-Z0-9@]+/,
      /CGRK\d{15,}/,
      /\d{8,}[A-Za-z]+|[A-Za-z]+\d{8,}/,
      /参数[A-Z0-9_]+=\d+/i
    ];
    return patterns.some(p => p.test(text));
  }

  /**
   * 生成提单人 mention 格式
   * @param {string} submitterName - TFS 实施名字段，格式：lyx8(林源鑫)
   * @returns {string} HTML mention 格式
   */
  generateMention(submitterName) {
    if (!submitterName) return '@提单人';
    // 支持半角括号 () 和全角括号 （）
    const match = submitterName.match(/^([a-zA-Z0-9_]+)[（\(]([^）)]+)[）\)]$/);
    if (match) {
      const account = match[1];
      const name = match[2];
      return `<a href="mailto:WINNING\\\\${account}" data-vss-mention="version:1.0">@${account}(${name})</a>`;
    }
    return `@${submitterName}`;
  }
}
