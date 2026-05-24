#!/usr/bin/env node
/**
 * 补单规则增强测试
 *
 * 测试三模式正则设计和配置化排除词
 */

import { SUPPLEMENT_CONFIG, RegexBuilder, ConfigValidator } from './supplement-config.mjs';
import { SupplementRule } from './supplement-rule.mjs';

// ========== 测试用例 ==========

/**
 * 正向测试用例（应该匹配）
 */
const POSITIVE_TESTS = [
  // 分隔符模式
  { text: '补单给杨晓', expected: ['杨晓'], pattern: 'separator', desc: '补单给XXX' },
  { text: '补给张三', expected: ['张三'], pattern: 'separator', desc: '补给XXX' },
  { text: '补：李四', expected: ['李四'], pattern: 'separator', desc: '补：XXX' },
  { text: '补:王五', expected: ['王五'], pattern: 'separator', desc: '补:XXX' },
  { text: '转给赵六', expected: ['赵六'], pattern: 'separator', desc: '转给XXX' },
  { text: '转：孙七', expected: ['孙七'], pattern: 'separator', desc: '转：XXX' },
  { text: '指派给周八', expected: ['周八'], pattern: 'separator', desc: '指派给XXX' },
  { text: '指给：吴九', expected: ['吴九'], pattern: 'separator', desc: '指给：XXX' },

  // 边界模式
  { text: '补陈恺', expected: ['陈恺'], pattern: 'boundary', desc: '补XXX' },
  { text: '补刘程宇', expected: ['刘程宇'], pattern: 'boundary', desc: '补XXX（3字）' },
  { text: '转王明华', expected: ['王明华'], pattern: 'boundary', desc: '转XXX' },

  // 括号模式
  { text: '【胡子豪】', expected: ['胡子豪'], pattern: 'bracket', desc: '【XXX】' },
  { text: '『张三』', expected: ['张三'], pattern: 'bracket', desc: '『XXX』' },
  { text: '[李四]', expected: ['李四'], pattern: 'bracket', desc: '[XXX]' },
  { text: '（王五）', expected: ['王五'], pattern: 'bracket', desc: '（XXX）' },
  { text: '(赵六)', expected: ['赵六'], pattern: 'bracket', desc: '(XXX)' },

  // 混合场景
  { text: '【胡子豪】补单给杨晓', expected: ['胡子豪', '杨晓'], pattern: 'mixed', desc: '括号+分隔符' },
  { text: '转给张三，补给李四', expected: ['张三', '李四'], pattern: 'mixed', desc: '多个分隔符' }
];

/**
 * 负向测试用例（不应该匹配）
 */
const NEGATIVE_TESTS = [
  // 完整短语排除
  { text: '补单流程', desc: '完整短语：补单流程' },
  { text: '补单系统', desc: '完整短语：补单系统' },
  { text: '补单管理', desc: '完整短语：补单管理' },
  { text: '转科', desc: '完整短语：转科' },
  { text: '转区', desc: '完整短语：转区' },

  // 负向后顾排除（前缀前是中文字符）
  { text: '催补给张三', desc: '催补给XXX（催是中文）' },
  { text: '请转给李四', desc: '请转给XXX（请是中文）' },

  // 边界条件排除（姓名后是中文）
  { text: '补陈恺后续内容', desc: '补XXX后续内容（姓名后是中文）' },
  { text: '转给张三请处理', desc: '转给XXX请处理（姓名后是中文）' },

  // 前缀排除词（boundaryPattern 负向前瞻）
  { text: '补单', desc: '补单（单被排除）' },
  { text: '转诊', desc: '转诊（诊被排除）' },
  { text: '转科', desc: '转科（科被排除）' },
  { text: '转入', desc: '转入（入被排除）' },

  // 业务词汇排除（新增）
  { text: '【和祐】挂号查询查出来的数据', desc: '【和祐】（医院名称，非职工）' },
  { text: '开立吗啡缓释片（有库存）检索不出来', desc: '（有库存）（业务词汇，非职工）' },
  { text: '【产科】需要排查', desc: '【产科】（科室名称，非职工）' },
  { text: '卫宁报表', desc: '卫宁报表（报表是业务词汇）' },
  { text: '支持单', desc: '支持单（业务词汇）' },
  { text: '账号问题', desc: '账号（业务词汇）' },

  // 长度不符
  { text: '补张', desc: '补张（姓名太短）' }
];

/**
 * 边界条件测试用例
 */
const BOUNDARY_TESTS = [
  // 字符串结尾
  { text: '补单给杨晓', expected: ['杨晓'], desc: '字符串结尾' },
  { text: '补：李四', expected: ['李四'], desc: '字符串结尾（冒号）' },
  { text: '【胡子豪】', expected: ['胡子豪'], desc: '字符串结尾（括号）' },

  // 标点符号后
  { text: '补陈恺，请处理', expected: ['陈恺'], desc: '逗号后' },
  { text: '转给张三。', expected: ['张三'], desc: '句号后' },
  { text: '【王鹏】-', expected: ['王鹏'], desc: '连字符后' },

  // 括号后
  { text: '【胡子豪】功能修复', expected: ['胡子豪'], desc: '右括号后' },
  { text: '（李四）紧急处理', expected: ['李四'], desc: '全角右括号后' },

  // 不应该匹配（姓名后是中文）
  { text: '补陈恺后续内容', expected: [], desc: '姓名后是中文' },
  { text: '转给张三请处理', expected: [], desc: '姓名后是中文' }
];

// ========== 测试函数 ==========

/**
 * 测试单个模式
 */
function testPattern(pattern, name, tests) {
  console.log(`\n========== 测试 ${name} 模式 ==========`);

  let passed = 0;
  let failed = 0;

  for (const test of tests) {
    const actual = extractNamesWithPattern(pattern, test.text);
    const expected = test.expected;

    const result = arraysEqual(actual, expected);
    if (result) {
      passed++;
      console.log(`✅ ${test.desc}`);
    } else {
      failed++;
      console.log(`❌ ${test.desc}`);
      console.log(`   期望: ${JSON.stringify(expected)}`);
      console.log(`   实际: ${JSON.stringify(actual)}`);
    }
  }

  console.log(`\n${name} 模式: ${passed} 通过, ${failed} 失败`);
  return { passed, failed };
}

/**
 * 使用指定模式提取姓名
 */
function extractNamesWithPattern(pattern, text) {
  const names = [];
  let match;
  pattern.lastIndex = 0;
  while ((match = pattern.exec(text)) !== null) {
    const name = match[1];
    if (/^[\u4e00-\u9fa5]{2,3}$/.test(name)) {
      names.push(name);
    }
  }
  return [...new Set(names)];
}

/**
 * 数组相等比较
 */
function arraysEqual(arr1, arr2) {
  if (arr1.length !== arr2.length) return false;
  const sorted1 = [...arr1].sort();
  const sorted2 = [...arr2].sort();
  return sorted1.every((val, idx) => val === sorted2[idx]);
}

/**
 * 测试负向用例
 */
function testNegative(patterns, tests) {
  console.log(`\n========== 测试负向用例（不应该匹配） ==========`);

  let passed = 0;
  let failed = 0;

  for (const test of tests) {
    // 使用 SupplementRule 类的 extractNames 方法，以便正确排除业务词汇
    const rule = new SupplementRule({});
    const names = rule.extractNames(test.text);

    if (names.length === 0) {
      passed++;
      console.log(`✅ ${test.desc}`);
    } else {
      failed++;
      console.log(`❌ ${test.desc}`);
      console.log(`   期望: 无匹配`);
      console.log(`   实际: ${JSON.stringify([...new Set(names)])}`);
    }
  }

  console.log(`\n负向用例: ${passed} 通过, ${failed} 失败`);
  return { passed, failed };
}

/**
 * 测试边界条件
 */
function testBoundary(patterns, tests) {
  console.log(`\n========== 测试边界条件 ==========`);

  let passed = 0;
  let failed = 0;

  for (const test of tests) {
    const allNames = [];
    for (const [patternName, pattern] of Object.entries(patterns)) {
      const names = extractNamesWithPattern(pattern, test.text);
      allNames.push(...names);
    }

    const expected = test.expected;
    const actual = [...new Set(allNames)];

    const result = arraysEqual(actual, expected);
    if (result) {
      passed++;
      console.log(`✅ ${test.desc}`);
    } else {
      failed++;
      console.log(`❌ ${test.desc}`);
      console.log(`   期望: ${JSON.stringify(expected)}`);
      console.log(`   实际: ${JSON.stringify(actual)}`);
    }
  }

  console.log(`\n边界条件: ${passed} 通过, ${failed} 失败`);
  return { passed, failed };
}

/**
 * 测试完整短语排除
 */
function testFullPhraseExcludes() {
  console.log(`\n========== 测试完整短语排除 ==========`);

  let passed = 0;
  let failed = 0;

  const testCases = [
    { text: '补单流程', shouldMatch: false },
    { text: '补单系统', shouldMatch: false },
    { text: '转科', shouldMatch: false },
    { text: '补单给杨晓', shouldMatch: true }
  ];

  for (const test of testCases) {
    const rule = new SupplementRule({});
    const workItem = {
      fields: {
        'System.Title': test.text,
        'System.Description': '',
        'System.State': 'New',
        'Pmis.User.Name': '测试用户'
      }
    };

    const result = rule.check(workItem);

    if (test.shouldMatch) {
      // 应该匹配
      if (result.matched) {
        passed++;
        console.log(`✅ "${test.text}" - 正确匹配`);
      } else {
        failed++;
        console.log(`❌ "${test.text}" - 应该匹配但未匹配`);
      }
    } else {
      // 不应该匹配
      if (!result.matched) {
        passed++;
        console.log(`✅ "${test.text}" - 正确排除`);
      } else {
        failed++;
        console.log(`❌ "${test.text}" - 应该排除但匹配了`);
      }
    }
  }

  console.log(`\n完整短语排除: ${passed} 通过, ${failed} 失败`);
  return { passed, failed };
}

/**
 * 测试配置验证
 */
function testConfigValidation() {
  console.log(`\n========== 测试配置验证 ==========`);

  const validation = ConfigValidator.validate();

  if (validation.valid) {
    console.log(`✅ 配置验证通过`);
    ConfigValidator.printSummary();
    return { passed: 1, failed: 0 };
  } else {
    console.log(`❌ 配置验证失败:`);
    for (const error of validation.errors) {
      console.log(`   - ${error}`);
    }
    return { passed: 0, failed: 1 };
  }
}

/**
 * 测试补充规则整体流程
 */
function testSupplementRuleIntegration() {
  console.log(`\n========== 测试补充规则集成 ==========`);

  let passed = 0;
  let failed = 0;

  const testCases = [
    {
      title: '【胡子豪】功能修复',
      expectedName: '胡子豪',
      desc: '括号格式'
    },
    {
      title: '补单给杨晓',
      expectedName: '杨晓',
      desc: '补单给XXX'
    },
    {
      title: '补给张三',
      expectedName: '张三',
      desc: '补给XXX'
    },
    {
      title: '补：李四',
      expectedName: '李四',
      desc: '补：XXX'
    }
  ];

  for (const test of testCases) {
    const rule = new SupplementRule({});
    const workItem = {
      id: 123456,
      fields: {
        'System.Title': test.title,
        'System.Description': '',
        'System.State': 'New',
        'Pmis.User.Name': '测试用户'
      }
    };

    const result = rule.check(workItem);
    const names = rule.extractNames(test.title);

    if (names.includes(test.expectedName)) {
      passed++;
      console.log(`✅ ${test.desc} - 识别到姓名: ${test.expectedName}`);
    } else {
      failed++;
      console.log(`❌ ${test.desc} - 期望: ${test.expectedName}, 实际: ${JSON.stringify(names)}`);
    }
  }

  console.log(`\n集成测试: ${passed} 通过, ${failed} 失败`);
  return { passed, failed };
}

// ========== 主函数 ==========

function main() {
  console.log('========== 补单规则增强测试 ==========\n');

  const results = {
    config: { passed: 0, failed: 0 },
    separator: { passed: 0, failed: 0 },
    boundary: { passed: 0, failed: 0 },
    bracket: { passed: 0, failed: 0 },
    negative: { passed: 0, failed: 0 },
    boundaryCondition: { passed: 0, failed: 0 },
    fullPhrase: { passed: 0, failed: 0 },
    integration: { passed: 0, failed: 0 }
  };

  // 1. 测试配置验证
  results.config = testConfigValidation();

  // 2. 测试各模式
  const separatorTests = POSITIVE_TESTS.filter(t => t.pattern === 'separator');
  const boundaryTests = POSITIVE_TESTS.filter(t => t.pattern === 'boundary');
  const bracketTests = POSITIVE_TESTS.filter(t => t.pattern === 'bracket');

  results.separator = testPattern(
    RegexBuilder.buildSeparatorPattern(),
    '分隔符',
    separatorTests
  );

  results.boundary = testPattern(
    RegexBuilder.buildBoundaryPattern(),
    '边界',
    boundaryTests
  );

  results.bracket = testPattern(
    RegexBuilder.buildBracketPattern(),
    '括号',
    bracketTests
  );

  // 3. 测试负向用例
  const patterns = {
    separator: RegexBuilder.buildSeparatorPattern(),
    boundary: RegexBuilder.buildBoundaryPattern(),
    bracket: RegexBuilder.buildBracketPattern()
  };
  results.negative = testNegative(patterns, NEGATIVE_TESTS);

  // 4. 测试边界条件
  results.boundaryCondition = testBoundary(patterns, BOUNDARY_TESTS);

  // 5. 测试完整短语排除
  results.fullPhrase = testFullPhraseExcludes();

  // 6. 测试集成
  results.integration = testSupplementRuleIntegration();

  // 汇总结果
  console.log(`\n========== 测试结果汇总 ==========`);

  let totalPassed = 0;
  let totalFailed = 0;

  for (const [category, result] of Object.entries(results)) {
    totalPassed += result.passed;
    totalFailed += result.failed;
    console.log(`${category}: ${result.passed} 通过, ${result.failed} 失败`);
  }

  console.log(`\n总计: ${totalPassed} 通过, ${totalFailed} 失败`);

  if (totalFailed === 0) {
    console.log('\n✅ 所有测试通过！');
    process.exit(0);
  } else {
    console.log('\n❌ 部分测试失败！');
    process.exit(1);
  }
}

// 运行测试
if (import.meta.url === `file://${process.argv[1]}`) {
  main();
}

export { main, testPattern, testNegative, testBoundary, testFullPhraseExcludes, testSupplementRuleIntegration };
