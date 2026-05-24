#!/usr/bin/env node
/**
 * Supplement Rule Configuration
 * 补单规则配置模块
 *
 * 集中管理业务排除词和正则模式配置
 */

/**
 * 补单规则配置
 */
export const SUPPLEMENT_CONFIG = {
  /**
   * 完整短语排除词（提前检查，完全匹配则跳过）
   * 这些是完整的业务术语，不应该被识别为补单转派
   */
  FULL_PHRASE_EXCLUDES: [
    // 补单相关业务术语
    '补单流程',
    '补单系统',
    '补单管理',
    '补单功能',
    '补单模块',
    '补单平台',
    // 转派相关业务术语
    '转科',
    '转区',
    '转运交接',
    // 其他业务术语
    '卫宁报表',
    '抗菌药物统计报表',
    '费用查询',
    '台账结转',
    '台账结账'
  ],

  /**
   * 前缀排除词（用于负向前瞻）
   * 格式：{ 前缀字: [排除的后续字列表] }
   * 用于排除"补单"中的"单"、"转科"中的"科"等业务词
   */
  PREFIX_EXCLUDES: {
    补: [
      // 补单业务词汇
      '单', '流程', '系统', '管理', '功能', '模块', '平台'
    ],
    转: [
      // 转给相关（避免匹配"转给XXX"中的"给XXX"）
      '给',
      // 转科业务词汇
      '科', '区',
      // 转诊相关
      '诊', '入', '出',
      // 转让/转换相关
      '让', '换', '交', '变',
      // 转账相关
      '账',
      // 转达相关
      '达',
      // 转发/转接相关
      '发', '接', '介',
      // 转述/转态/转入相关
      '述', '录', '态'
    ],
    指: [
      // 指派相关业务词汇（暂时为空，保留扩展性）
      '南', '令', '示'
    ]
  },

  /**
   * 业务词汇排除列表（用于括号模式和边界模式）
   * 这些词汇看起来像姓名，但实际上是业务术语
   */
  BUSINESS_TERMS_EXCLUDE: [
    // 业务词汇
    '报表', '支持单', '账号', '住院', '临空', '归报错',
    '产科', '库存', '有库存', '表', '报错', '单', '系统', '模块',
    '平台', '功能', '流程', '接口', '服务', '数据', '信息',
    '参数', '配置', '设置', '维护', '管理', '查询', '统计',
    '转介', '转诊', '转让', '转换', '转账', '转达', '转发', '转接',
    '转述', '转态', '转入',
    '导出','处方剂数','广中三','床边','静配',

    // 地区/机构名称（可能被误识别为姓名）
    '鄂州', '和祐', '临空', '产科', '病房', '药房',

    // 其他常见业务词汇
    '异常', '错误', '失败', '问题', 'Bug'
  ],

  /**
   * 分隔符模式前缀（明确分隔符，准确度高）
   * 这些格式包含明确的分隔符（给、冒号），误匹配概率低
   * 优先级：最高
   */
  SEPARATOR_PREFIXES: [
    // 补单前缀
    '补单[:：]?给',   // 补单给XXX / 补单：给XXX / 补单:给XXX
    '补给',          // 补给XXX
    '补[:：]',       // 补：XXX / 补:XXX
    // 转派前缀
    '转[:：]?给',    // 转给XXX / 转：给XXX / 转:给XXX
    '转给',          // 转给XXX
    '转[:：]',       // 转：XXX / 转:XXX
    // 指派前缀
    '指派给',        // 指派给XXX
    '指给[:：]?',    // 指给XXX / 指给：XXX / 指给:XXX
    // 英文前缀
    '\\bto\\b\\s*'   // toXXX 或 to XXX（英文格式，不区分大小写，支持空格）
  ],

  /**
   * 边界模式前缀（需要排除业务词，准确度中等）
   * 这些格式没有明确分隔符，容易误匹配，需要排除业务词
   * 优先级：中等（作为补充）
   */
  BOUNDARY_PREFIXES: {
    补: {
      // 补XXX 格式（排除"补单"等业务词）
      requiresExclusion: true,
      prefix: '补',
      allowColon: true  // 支持"补：XXX"
    },
    转: {
      // 转XXX 格式（排除"转科"等业务词）
      requiresExclusion: true,
      prefix: '转',
      allowColon: true  // 支持"转：XXX"
    }
  },

  /**
   * 括号模式（独立模式，无需排除词）
   * 匹配括号内的姓名
   * 优先级：低（补充模式）
   */
  BRACKET_PATTERNS: {
    opening: /【|『|\[|\(|（/,
    closing: /】|』|\]|\)|\）/
  },

  /**
   * 姓名匹配规则
   */
  NAME_PATTERN: {
    // 姓名长度：2-3个中文字符
    length: { min: 2, max: 3 },
    // 姓名字符范围
    charClass: '[\u4e00-\u9fa5]',
    // 边界条件（姓名后必须是标点、结尾或右括号）
    lookahead: '(?=\\W|$|\\)|\\）)'
  },

  /**
   * 负向后顾模式（姓名前不能是中文字符）
   */
  NEGATIVE_LOOKBEHIND: '(?<![\\u4e00-\\u9fa5])'
};

/**
 * 正则构建工具类
 */
export class RegexBuilder {
  /**
   * 构建分隔符模式正则
   * 匹配：补单给XXX、补给XXX、转给XXX 等
   */
  static buildSeparatorPattern() {
    const prefixes = SUPPLEMENT_CONFIG.SEPARATOR_PREFIXES.join('|');
    const namePattern = `([\\u4e00-\\u9fa5]{${SUPPLEMENT_CONFIG.NAME_PATTERN.length.min},${SUPPLEMENT_CONFIG.NAME_PATTERN.length.max}})`;
    const lookahead = String.raw`(?=[^\u4e00-\u9fa5]|$|[)\】])`;
    const lookbehind = '(?<![\u4e00-\u9fa5])';

    return new RegExp(
      `${lookbehind}(?:${prefixes})${namePattern}${lookahead}`,
      'gi'
    );
  }

  /**
   * 构建边界模式正则
   * 匹配：补XXX、转XXX（排除业务词）
   */
  static buildBoundaryPattern() {
    const boundaryPrefixes = SUPPLEMENT_CONFIG.BOUNDARY_PREFIXES;
    const parts = [];

    for (const [prefixChar, config] of Object.entries(boundaryPrefixes)) {
      if (config.requiresExclusion) {
        // 获取排除词列表
        const excludes = SUPPLEMENT_CONFIG.PREFIX_EXCLUDES[prefixChar] || [];
        const excludePattern = excludes.length > 0 ? `(?!${excludes.join('|')})` : '';

        // 冒号可选
        const colonPart = config.allowColon ? '(?:[:：])?' : '';

        parts.push(`${prefixChar}${excludePattern}${colonPart}`);
      }
    }

    const prefixes = parts.join('|');
    const namePattern = `([\\u4e00-\\u9fa5]{${SUPPLEMENT_CONFIG.NAME_PATTERN.length.min},${SUPPLEMENT_CONFIG.NAME_PATTERN.length.max}})`;
    const lookahead = String.raw`(?=[^\u4e00-\u9fa5]|$|[)\】])`;
    const lookbehind = '(?<![\u4e00-\u9fa5])';

    return new RegExp(
      `${lookbehind}(?:${prefixes})${namePattern}${lookahead}`,
      'gi'
    );
  }

  /**
   * 构建括号模式正则
   * 匹配：【XXX】、[XXX]、（XXX）、(XXX) 等
   */
  static buildBracketPattern() {
    const namePattern = `([\\u4e00-\\u9fa5]{${SUPPLEMENT_CONFIG.NAME_PATTERN.length.min},${SUPPLEMENT_CONFIG.NAME_PATTERN.length.max}})`;
    const opening = SUPPLEMENT_CONFIG.BRACKET_PATTERNS.opening.source;
    const closing = SUPPLEMENT_CONFIG.BRACKET_PATTERNS.closing.source;

    return new RegExp(
      `(?:${opening})${namePattern}(?:${closing})`,
      'g'
    );
  }

  /**
   * 构建完整短语排除正则
   * 用于提前检查是否包含排除的完整短语
   */
  static buildFullPhraseExcludePattern() {
    const phrases = SUPPLEMENT_CONFIG.FULL_PHRASE_EXCLUDES.join('|');
    return new RegExp(phrases, 'i');
  }

  /**
   * 检查姓名是否是业务词汇
   * @param {string} name - 提取的姓名
   * @returns {boolean} - 是否是业务词汇
   */
  static isBusinessTerm(name) {
    return SUPPLEMENT_CONFIG.BUSINESS_TERMS_EXCLUDE.includes(name);
  }
}

/**
 * 导出预构建的正则表达式（可选，供直接使用）
 */
export const PREBUILT_PATTERNS = {
  separatorPattern: RegexBuilder.buildSeparatorPattern(),
  boundaryPattern: RegexBuilder.buildBoundaryPattern(),
  bracketPattern: RegexBuilder.buildBracketPattern(),
  fullPhraseExcludePattern: RegexBuilder.buildFullPhraseExcludePattern()
};

/**
 * 配置验证工具
 */
export class ConfigValidator {
  /**
   * 验证配置完整性
   */
  static validate() {
    const errors = [];

    // 检查完整短语排除词
    if (!SUPPLEMENT_CONFIG.FULL_PHRASE_EXCLUDES ||
        !Array.isArray(SUPPLEMENT_CONFIG.FULL_PHRASE_EXCLUDES)) {
      errors.push('FULL_PHRASE_EXCLUDES 必须是非空数组');
    }

    // 检查前缀排除词
    if (!SUPPLEMENT_CONFIG.PREFIX_EXCLUDES ||
        typeof SUPPLEMENT_CONFIG.PREFIX_EXCLUDES !== 'object') {
      errors.push('PREFIX_EXCLUDES 必须是对象');
    }

    // 检查分隔符前缀
    if (!SUPPLEMENT_CONFIG.SEPARATOR_PREFIXES ||
        !Array.isArray(SUPPLEMENT_CONFIG.SEPARATOR_PREFIXES)) {
      errors.push('SEPARATOR_PREFIXES 必须是非空数组');
    }

    // 检查边界前缀
    if (!SUPPLEMENT_CONFIG.BOUNDARY_PREFIXES ||
        typeof SUPPLEMENT_CONFIG.BOUNDARY_PREFIXES !== 'object') {
      errors.push('BOUNDARY_PREFIXES 必须是对象');
    }

    return {
      valid: errors.length === 0,
      errors
    };
  }

  /**
   * 打印配置摘要（用于调试）
   */
  static printSummary() {
    console.log('补单规则配置摘要:');
    console.log(`- 完整短语排除词: ${SUPPLEMENT_CONFIG.FULL_PHRASE_EXCLUDES.length} 个`);
    console.log(`- 前缀排除词: ${Object.keys(SUPPLEMENT_CONFIG.PREFIX_EXCLUDES).length} 个前缀`);
    console.log(`- 分隔符前缀: ${SUPPLEMENT_CONFIG.SEPARATOR_PREFIXES.length} 个`);
    console.log(`- 边界前缀: ${Object.keys(SUPPLEMENT_CONFIG.BOUNDARY_PREFIXES).length} 个`);
    console.log(`- 业务词汇排除: ${SUPPLEMENT_CONFIG.BUSINESS_TERMS_EXCLUDE.length} 个`);
  }
}

// 导出默认对象
export default {
  SUPPLEMENT_CONFIG,
  RegexBuilder,
  ConfigValidator,
  PREBUILT_PATTERNS
};
