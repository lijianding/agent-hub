#!/usr/bin/env node
/**
 * 上传需求评估结果到 TFS 工作项
 * std-req-eval 技能专用工具
 *
 * 功能：
 * 1. 追加评估摘要到 System.Description
 * 2. 添加 "AI-EVAL" 标签到 System.Tags
 * 3. 上传评估报告附件
 *
 * 用法: node upload-eval-to-tfs.mjs <工作项ID> <报告路径> [选项]
 *
 * 选项:
 *   --tags <标签>      额外的标签，用逗号分隔（默认: AI-EVAL）
 *   --comment <注释>   附件注释（默认: AI需求合理性评估报告）
 *   --state <状态>     更新需求状态（可选）
 *   --dry-run          模拟运行，不实际更新
 *
 * 示例:
 *   node upload-eval-to-tfs.mjs 1445554 "./1445554_需求评估报告_2026-02-27.md"
 *   node upload-eval-to-tfs.mjs 1445554 "./report.md" --state "已评估" --tags "AI-EVAL,已确认"
 *
 * 说明：
 * - 使用 std-req-analysis 技能的 MCP TFS 客户端
 * - 智能查找机制，支持技能包在不同目录下运行
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import os from 'os';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

/**
 * 查找 std-req-analysis 的 MCP TFS 客户端路径
 * 支持多种部署场景和客户端：
 * 1. Claude Code: ~/.claude/skills/
 * 2. CodeBuddy: ~/.codebuddy/skills/
 * 3. Trae: ~/.trae/skills/
 * 4. 工作区场景: 开发时的相对路径
 */
function findMcpTfsClientPath() {
  const possiblePaths = [
    // ===== 第一优先级：用户技能目录（各客户端）=====
    // 1. Claude Code 客户端
    path.resolve(os.homedir(), '.claude/skills/std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 2. CodeBuddy 客户端
    path.resolve(os.homedir(), '.codebuddy/skills/std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 3. Trae 客户端
    path.resolve(os.homedir(), '.trae/skills/std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),

    // ===== 第二优先级：工作区兄弟目录（开发场景）=====
    // 4. 同一父目录下的兄弟技能
    path.resolve(__dirname, '../../std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),

    // ===== 第三优先级：兜底路径 =====
    // 5. 上一级目录的兄弟技能
    path.resolve(__dirname, '../../../std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 6. 从技能目录向上两级再查找
    path.resolve(__dirname, '../../../../std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
  ];

  for (const p of possiblePaths) {
    if (fs.existsSync(p)) {
      return p;
    }
  }

  // 都找不到，返回第一个路径用于错误提示
  return possiblePaths[0];
}

/**
 * 检测报告是否包含未填充的占位符
 */
function hasPlaceholders(reportContent) {
  const placeholderPatterns = [
    /\{S\/A\/B\/C\}/,
    /\{(?:S级|A级|B级|C级)\}/,  // 修正：使用非捕获组，匹配{S级}或{A级}等
    /\{5\/4\/3\/2\/1\}/,
    /\{\d+\/\d+分\}/,  // 如 {4/5分}
    /\{建议采纳.*?不建议采纳\}/,
    /\{新建功能.*?改造现有功能\}/,
    /\{具体说明\}/,
    /\{分级理由\}/,
    /\{综合建议\}/,
    /\{具体路径\}/,
    /\{分级理由\}/,
    /\{依据.*?第12章\}/,
    // 检查表格中是否包含{...}格式的占位符
    /\|\s*\{[^\}]+\}\s*\|/,
  ];

  for (const pattern of placeholderPatterns) {
    if (pattern.test(reportContent)) {
      return true;
    }
  }
  return false;
}

/**
 * 从评估报告中提取摘要信息
 * 支持简化版（表格格式）和复杂版（列表格式）两种模板
 */
function extractSummaryFromReport(reportContent) {
  const summary = {
    grade: null,
    recommendation: null,
    reason: null, // 核心判定理由
    scores: {},
    existingFunction: null,
    crossLine: null,
    questions: [],
    hasPlaceholders: hasPlaceholders(reportContent)  // 标记是否有占位符
  };

  // ========== 需求分级提取 ==========
  // 用户报告格式: | **需求级别** | **C级（一般优化需求）** |
  const gradePatterns = [
    // 用户修改后的格式: 需求级别（捕获C，需要加级）
    /\|\s*\*?\*?需求级别\*?\*?\s*\|\s*\*?\*?([SABC])级/,
    // 简化版格式: 需求分级（捕获C，需要加级）
    /\|\s*\*?\*?需求分级\*?\*?\s*\|\s*\*?\*?([SABC])级/,
    // 表格通用格式（直接捕获S级等完整格式）
    /\|\s*\*?需求级别\*?\s*\|\s*\*?(S级|A级|B级|C级)/,
    /\|\s*\*?需求分级\*?\s*\|\s*\*?(S级|A级|B级|C级)/,
    // 列表格式
    /-(?:\s|<[^>]*>)*\*?需求分级\*?[：:]\s*(S级|A级|B级|C级)/,
  ];
  for (const pattern of gradePatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      // 如果捕获的值已包含"级"，直接使用；否则添加"级"
      const value = match[1];
      summary.grade = value.endsWith('级') ? value : value + '级';
      break;
    }
  }

  // ========== 响应建议提取 ==========
  // 用户报告格式: | **响应建议** | ✅ **建议采纳** |
  const recPatterns = [
    // 优先匹配用户修改后的格式
    /\|\s*\*?\*?响应建议\*?\*?\s*\|\s*[^\|]*?建议采纳[^\|]*?\|/,
    // 备用：提取建议采纳文字
    /\|\s*\*?\*?响应建议\*?\*?\s*\|\s*[^\|]*?(✅\s*\*?\*?建议采纳\*?\*?)/,
    // 通用格式
    /\|\s*\*?响应建议\*?\s*\|\s*(.+?)\s*\|/,
    /-\s*\*?响应建议\*?[：:]\s*(.+)/,
  ];
  for (const pattern of recPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      let rec = match[1] || match[0];
      rec = rec.replace(/\|\s*\*?\*?响应建议\*?\*?\s*\|\s*/, '')
              .replace(/\|\s*$/, '')
              .replace(/\*\*/g, '')
              .replace(/✅|⚠️|❌/g, '')
              .trim();
      if (rec) {
        summary.recommendation = rec;
        break;
      }
    }
  }

  // ========== 核心判定理由提取 ==========
  // 用户报告格式: > **判定理由**：{理由内容}
  const reasonPatterns = [
    // 用户修改后的格式: 引用块中的判定理由
    />\s*\*?\*?判定理由\*?\*?[：:]\s*(.+)/,
    // 各章节的判定理由
    /### 4\.1 需求合理性评估[\s\S]*?>\s*\*?\*?判定理由\*?\*?[：:]\s*(.+?)(?:\n|$)/,
    /### 4\.2 需求必要性评估[\s\S]*?>\s*\*?\*?判定理由\*?\*?[：:]\s*(.+?)(?:\n|$)/,
    /### 4\.3 现有功能兼容性评估[\s\S]*?>\s*\*?\*?判定理由\*?\*?[：:]\s*(.+?)(?:\n|$)/,
    // 通用格式
    /(?:核心理由|核心判定理由|综合结论)[：:]\s*\n?\*?\*?(.+?)\*?\*?\n/,
    /\*\*综合结论\*\*[：:]\s*([^\n]+)/,
    /核心理由[：:]\s*([^\n]+)/,
    /综合结论[：:]\s*([^\n]+)/
  ];
  for (const pattern of reasonPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      let reason = match[1].trim().replace(/\*\*/g, '').substring(0, 200);
      if (reason) {
        summary.reason = reason;
        break;
      }
    }
  }

  // ========== 评估得分提取 ==========
  // 简化版格式: | **得分** | **4/5分** | (在对应的章节中)

  // 需求合理性得分
  const reasonabilityPatterns = [
    // 简化版 - 在"需求合理性评估"章节中查找得分行
    /### 3\.1 需求合理性评估[\s\S]*?\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|/,
    // 备用：直接搜索"得分"行后跟分数
    /\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|[\s\S]*?### 3\.2 需求必要性评估/,
    // 通用格式
    [/\|\s*需求合理性\s*\|\s*(\d+)分/, 'reasonability'],
    [/\|\s*需求合理性\s*\|\s*\{?(\d+)\}?\s*分/, 'reasonability'],
    [/-\s*需求合理性[：:]\s*(\d+)分/, 'reasonability'],
  ];

  for (const pattern of reasonabilityPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.scores.reasonability = match[1];
      break;
    }
  }

  // 需求必要性得分
  const necessityPatterns = [
    // 简化版 - 在"需求必要性评估"章节中查找得分行
    /### 3\.2 需求必要性评估[\s\S]*?\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|/,
    // 备用：直接搜索
    /\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|[\s\S]*?### 3\.3 现有功能兼容性评估/,
    // 通用格式
    [/\|\s*需求必要性\s*\|\s*(\d+)分/, 'necessity'],
    [/\|\s*需求必要性\s*\|\s*\{?(\d+)\}?\s*分/, 'necessity'],
    [/-\s*需求必要性[：:]\s*(\d+)分/, 'necessity'],
  ];

  for (const pattern of necessityPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.scores.necessity = match[1];
      break;
    }
  }

  // 功能兼容性得分
  const compatibilityPatterns = [
    // 简化版 - 在"现有功能兼容性评估"章节中查找得分行
    /### 3\.3 现有功能兼容性评估[\s\S]*?\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|/,
    // 备用：直接搜索到下一章节
    /\|\s*\*?\*?得分\*?\*?\s*\|\s*\*?\*?(\d+)\/5分\*?\*?\s*\|[\s\S]*?## 四、综合评估结论/,
    // 通用格式
    [/\|\s*(?:现有功能兼容性|功能兼容性)\s*\|\s*(\d+)分/, 'compatibility'],
    [/\|\s*(?:现有功能兼容性|功能兼容性)\s*\|\s*\{?(\d+)\}?\s*分/, 'compatibility'],
    [/-\s*(?:现有功能兼容性|功能兼容性)[：:]\s*(\d+)分/, 'compatibility'],
  ];

  for (const pattern of compatibilityPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.scores.compatibility = match[1];
      break;
    }
  }

  // ========== 已有功能判定 ==========
  // 简化版格式: | **已有功能判定** | ⚠️ 部分重叠（功能增强） |
  const existingPatterns = [
    // 简化版 - 在4.3节查找
    /### 4\.3 业务相关性与跨条线[\s\S]*?\|\s*\*?\*?已有功能判定\*?\*?\s*\|\s*([^\|]+?)\s*\|/,
    // 通用格式
    /\|\s*已有功能\s*\|\s*([✅ℹ️⚠️])\s*(.+?)\s*\|/,
    /已有功能[：:]\s*([✅ℹ️⚠️])\s*(.+?)(?:\n|$)/,
  ];
  for (const pattern of existingPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.existingFunction = match[1].trim();
      break;
    }
  }

  // ========== 跨条线判定 ==========
  // 简化版格式: | **跨条线判定** | ❌ 单条线需求 |
  const crossPatterns = [
    // 简化版 - 在4.3节查找
    /### 4\.3 业务相关性与跨条线[\s\S]*?\|\s*\*?\*?跨条线判定\*?\*?\s*\|\s*[^\|]*?(单条线|跨条线)/,
    // 通用格式
    /跨条线[判定]*\s*[:：]?\s*(🔄\s*单条线|🔄🔄\s*跨条线|单条线|跨条线)/,
    /\|\s*跨条线\s*\|\s*(.+?)\s*\|/,
  ];
  for (const pattern of crossPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      const value = match[1].includes('跨') ? '跨条线' : '单条线';
      summary.crossLine = value;
      break;
    }
  }

  // ========== 待澄清问题 ==========
  const questionSection = reportContent.match(/## [\d.]*\s*待澄清问题[\s\S]*?(?=##|$)/);
  if (questionSection) {
    const questions = questionSection[0].match(/\|\s*\d+\s*\|\s*[P\d]+\s*\|\s*[^\|]+\|\s*([^\|]+)/g);
    if (questions) {
      summary.questions = questions.map(q => q.replace(/\|/g, '').trim()).slice(0, 5);
    }
  }

  return summary;
}

/**
 * 主函数
 */
async function main() {
  const args = process.argv.slice(2);

  if (args.length < 2) {
    console.log('用法: node upload-eval-to-tfs.mjs <工作项ID> <报告路径> [选项]');
    console.log('');
    console.log('选项:');
    console.log('  --tags <标签>      额外的标签，用逗号分隔（默认: AI-EVAL）');
    console.log('  --comment <注释>   附件注释（默认: AI需求合理性评估报告）');
    console.log('  --state <状态>     更新需求状态（可选）');
    console.log('  --dry-run          模拟运行，不实际更新');
    console.log('');
    console.log('示例:');
    console.log('  node upload-eval-to-tfs.mjs 1445554 "./1445554_需求评估报告_2026-02-27.md"');
    console.log('  node upload-eval-to-tfs.mjs 1445554 "./report.md" --state "已评估"');
    process.exit(1);
  }

  // 解析参数
  const workItemId = parseInt(args[0]);
  const reportPath = args[1];

  let tags = ['AI-EVAL'];
  let comment = 'AI需求合理性评估报告';
  let newState = null;
  let dryRun = false;

  for (let i = 2; i < args.length; i++) {
    if (args[i] === '--tags') {
      tags = args[++i].split(',').map(t => t.trim());
    } else if (args[i] === '--comment') {
      comment = args[++i];
    } else if (args[i] === '--state') {
      newState = args[++i];
    } else if (args[i] === '--dry-run') {
      dryRun = true;
    }
  }

  // 验证文件存在
  const fullReportPath = path.resolve(reportPath);
  if (!fs.existsSync(fullReportPath)) {
    console.error(`错误: 报告文件不存在: ${fullReportPath}`);
    process.exit(1);
  }

  // 获取 MCP TFS 客户端路径（从 std-req-analysis 技能）
  const tfsClientPath = findMcpTfsClientPath();

  if (!fs.existsSync(tfsClientPath)) {
    console.error('\n错误: 无法找到 MCP TFS 客户端模块！');
    console.error(`\n期望的路径: ${tfsClientPath}`);
    console.error('\n请确保 std-req-analysis 技能已正确安装，包含 mcp-tfs-upload 目录。');
    console.error('\n支持的安装位置:');
    console.error('  【客户端目录】');
    console.error('    Claude Code:  ~/.claude/skills/std-req-analysis/mcp-tfs-upload/');
    console.error('    CodeBuddy:    ~/.codebuddy/skills/std-req-analysis/mcp-tfs-upload/');
    console.error('    Trae:         ~/.trae/skills/std-req-analysis/mcp-tfs-upload/');
    console.error('  【开发目录】');
    console.error('    工作区:       ../std-req-analysis/mcp-tfs-upload/');
    process.exit(1);
  }

  // 读取报告内容
  const reportContent = fs.readFileSync(fullReportPath, 'utf-8');
  const reportDate = new Date().toISOString().split('T')[0];

  // 提取摘要（先提取基本信息）
  const summary = extractSummaryFromReport(reportContent);

  console.log('\n' + '='.repeat(60));
  console.log('需求评估上传到 TFS');
  console.log('='.repeat(60));
  console.log(`工作项 ID: ${workItemId}`);
  console.log(`报告路径: ${fullReportPath}`);
  console.log(`TFS客户端: ${tfsClientPath}`);
  console.log(`评估日期: ${reportDate}`);
  console.log(`需求分级: ${summary.grade || '未评定'}`);
  console.log(`响应建议: ${summary.recommendation || '未确定'}`);

  // 检测占位符警告
  if (summary.hasPlaceholders) {
    console.log('\n⚠️  警告：报告包含未填充的占位符，可能评估未完成！');
    console.log('   提取的评估信息可能不完整。');
  }

  console.log('='.repeat(60));

  if (dryRun) {
    console.log('\n【模拟运行模式】将执行以下操作：\n');
    console.log(`1. 添加标签: ${tags.join(', ')}`);
    console.log(`2. 上传附件: ${path.basename(fullReportPath)}`);
    console.log(`   附件注释: ${comment}`);
    if (newState) {
      console.log(`3. 更新状态: ${newState}`);
    }
    console.log('\n说明: 不再追加评估摘要到 System.Description');
    console.log('模拟运行完成，未实际更新。');
    return;
  }

  try {
    // 动态导入 TFSClient
    const { default: TFSClient } = await import(`file://${tfsClientPath}`);
    const client = new TFSClient();
    const witApi = await client.getWorkItemApi();

    // UTF-8 请求头配置（防止中文乱码）
    const UTF8_REQUEST_HEADERS = {
      'Content-Type': 'application/json; charset=utf-8'
    };

    // 1. 获取当前工作项
    console.log('\n正在获取当前工作项...');
    const currentWI = await client.getWorkItem(workItemId);
    const currentTags = currentWI.fields['System.Tags'] || '';
    const currentState = currentWI.fields['System.State'];

    console.log(`  标题: ${currentWI.fields['System.Title']}`);
    console.log(`  当前状态: ${currentState}`);
    console.log(`  当前标签: ${currentTags || '(无)'}`);

    // 2. 处理标签（只添加标签，不更新描述）
    console.log('\n正在更新标签...');
    const existingTagList = currentTags ? currentTags.split(';').map(t => t.trim()) : [];
    const newTagList = [...new Set([...existingTagList, ...tags])];
    const newTags = newTagList.join('; ');

    console.log(`  新标签: ${newTags}`);

    // 3. 构建更新文档（只更新标签和状态，不更新描述）
    const document = [
      { op: 'replace', path: '/fields/System.Tags', value: newTags }
    ];

    if (newState) {
      document.push({ op: 'replace', path: '/fields/System.State', value: newState });
    }

    // 4. 执行标签更新（使用 UTF-8 请求头防止中文乱码）
    let updatedWI = currentWI; // 初始化为当前工作项
    if (document.length > 0) {
      console.log('\n正在更新工作项标签...');
      updatedWI = await witApi.updateWorkItem(
        { customHeaders: UTF8_REQUEST_HEADERS },
        document,
        workItemId
      );
      console.log(`  修订版本: ${updatedWI.rev}`);
    }

    // 5. 上传附件
    console.log('\n正在上传评估报告附件...');
    const uploadResult = await client.uploadAttachment(
      workItemId,
      fullReportPath,
      null,
      comment
    );

    console.log(`  附件: ${uploadResult.fileName}`);

    // 完成
    console.log('\n' + '='.repeat(60));
    console.log('✅ TFS 工作项更新成功！');
    console.log('='.repeat(60));
    console.log(`工作项 ID: ${workItemId}`);
    if (document.length > 0) {
      console.log(`修订版本: ${updatedWI.rev}`);
    }
    console.log(`更新内容:`);
    console.log(`  - System.Tags 已添加: ${tags.join(', ')}`);
    console.log(`  - 评估报告已上传附件`);
    if (newState) {
      console.log(`  - 状态已更新: ${currentState} → ${newState}`);
    }
    console.log(`更新时间: ${new Date().toLocaleString('zh-CN')}`);
    console.log('='.repeat(60));

  } catch (error) {
    console.error('\n❌ 更新失败:', error.message);
    if (error.statusCode) {
      console.error('状态码:', error.statusCode);
    }
    if (error.message && error.message.includes('配置文件不存在')) {
      console.error('\n提示: 请先配置 TFS 认证信息');
      console.error(`配置文件路径: ${path.resolve(path.dirname(tfsClientPath), 'config.json')}`);
      console.error('\n配置格式:');
      console.error('{');
      console.error('  "serverUrl": "http://tfs2018-web.winning.com.cn:8080/tfs/WINNING-6.0",');
      console.error('  "pat": "your-personal-access-token"');
      console.error('}');
    }
    process.exit(1);
  }
}

main().catch(err => {
  console.error('\n错误:', err.message);
  console.error(err.stack);
  process.exit(1);
});
