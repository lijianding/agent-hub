#!/usr/bin/env node
/**
 * 上传需求一致性评估结果到 TFS 工作项
 * std-req-conscheck 技能专用工具
 *
 * 功能：
 * 1. 添加 "AI-CHECK" 标签到 System.Tags
 * 2. 上传一致性评估报告附件
 *
 * 用法: node upload-conscheck-to-tfs.mjs <工作项ID> <报告路径> [选项]
 *
 * 选项:
 *   --tags <标签>      额外的标签，用逗号分隔（默认: AI-CHECK）
 *   --comment <注释>   附件注释（默认: AI需求一致性评估报告）
 *   --state <状态>     更新需求状态（可选）
 *   --dry-run          模拟运行，不实际更新
 *
 * 示例:
 *   node upload-conscheck-to-tfs.mjs 1445554 "./1445554_需求一致性评估报告_2026-02-27.md"
 *   node upload-conscheck-to-tfs.mjs 1445554 "./report.md" --state "已评估" --tags "AI-CHECK"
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
 * 支持多种部署场景：
 * 1. 用户 .claude/skills 目录（codebuddy/trae 等工具场景）
 * 2. 技能在同一父目录下（工作区场景）
 * 3. 技能在其他相对位置
 */
function findMcpTfsClientPath() {
  const possiblePaths = [
    // 1. 用户技能目录优先（~/.claude/skills/）- 支持 codebuddy/trae 等工具
    path.resolve(os.homedir(), '.claude/skills/std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 2. 同一父目录下的兄弟技能（工作区场景：d:/workspace/SKILLS/skills/）
    path.resolve(__dirname, '../../std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 3. 上一级目录的兄弟技能
    path.resolve(__dirname, '../../../std-req-analysis/mcp-tfs-upload/tfs-client.mjs'),
    // 4. 从技能目录向上两级再查找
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
    /\{优秀.*?较差\}/,
    /\{✅.*?❌.*?\}/,
    /\{通过.*?不通过\}/,
    /\{高.*?中.*?低\}/,
    /\{\d+%\}/,
    /\{X\}\/\{Y\}/,
    /\{具体说明\}/,
    /\{风险说明\}/,
    /\{条线列表\}/,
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
 * 从一致性评估报告中提取摘要信息
 */
function extractSummaryFromReport(reportContent) {
  const summary = {
    rating: null,           // 综合评级（优秀/良好/一般/较差）
    conclusion: null,       // 结论类型（通过/条件通过/需调整/不通过）
    riskLevel: null,        // 风险等级（高/中/低）
    coverage: null,         // 功能覆盖度
    accuracy: null,         // 需求准确度
    deviation: null,        // 偏离程度
    crossLine: null,        // 跨条线
    relatedCount: null,     // 关联需求数量
    hasPlaceholders: hasPlaceholders(reportContent)
  };

  // ========== 综合评级提取 ==========
  const ratingPatterns = [
    // 表格格式
    /\|\s*\*?\*?综合评级\*?\*?\s*\|\s*[^\|]*?(✅\s*优秀|⚠️\s*良好|⚠️\s*一般|❌\s*较差)/,
    // 列表格式
    /(?:综合评级|评级)[：:]\s*(✅\s*优秀|⚠️\s*良好|⚠️\s*一般|❌\s*较差|优秀|良好|一般|较差)/,
  ];
  for (const pattern of ratingPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.rating = match[1].replace(/[✅⚠️❌\s]/g, '');
      break;
    }
  }

  // ========== 结论类型提取 ==========
  const conclusionPatterns = [
    // 表格格式
    /\|\s*\*?\*?结论类型\*?\*?\s*\|\s*[^\|]*?(\*\*通过\*\*|\*\*条件通过\*\*|\*\*需调整\*\*|\*\*不通过\*\*)/,
    // 列表格式
    /(?:结论类型|结论)[：:]\s*(通过|条件通过|需调整|不通过)/,
  ];
  for (const pattern of conclusionPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.conclusion = match[1].replace(/\*\*/g, '');
      break;
    }
  }

  // ========== 风险等级提取 ==========
  const riskPatterns = [
    /\|\s*\*?\*?风险等级\*?\*?\s*\|\s*[^\|]*?(\*\*高\*\*|\*\*中\*\*|\*\*低\*\*|高|中|低)/,
    /(?:风险等级)[：:]\s*(高|中|低)/,
  ];
  for (const pattern of riskPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.riskLevel = match[1].replace(/\*\*/g, '');
      break;
    }
  }

  // ========== 功能覆盖度提取 ==========
  const coveragePatterns = [
    /\|\s*\*?\*?功能覆盖度\*?\*?\s*\|\s*[^\|]*?(\d+)%/,
    /(?:功能覆盖度|覆盖度)[：:]\s*(\d+)%/,
  ];
  for (const pattern of coveragePatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.coverage = match[1] + '%';
      break;
    }
  }

  // ========== 需求准确度提取 ==========
  const accuracyPatterns = [
    /\|\s*\*?\*?需求准确度\*?\*?\s*\|\s*[^\|]*?(\d+)%/,
    /(?:需求准确度|准确度)[：:]\s*(\d+)%/,
  ];
  for (const pattern of accuracyPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.accuracy = match[1] + '%';
      break;
    }
  }

  // ========== 偏离程度提取 ==========
  const deviationPatterns = [
    /\|\s*\*?\*?偏离程度\*?\*?\s*\|\s*[^\|]*?(\d+)%/,
    /(?:偏离程度|偏离度)[：:]\s*(\d+)%/,
  ];
  for (const pattern of deviationPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.deviation = match[1] + '%';
      break;
    }
  }

  // ========== 跨条线判定提取 ==========
  const crossPatterns = [
    /\|\s*\*?\*?跨条线检查\*?\*?\s*\|\s*[^\|]*?(单条线|跨条线)/,
    /(?:跨条线)[：:]\s*(单条线|跨条线)/,
  ];
  for (const pattern of crossPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.crossLine = match[1];
      break;
    }
  }

  // ========== 关联需求数量提取 ==========
  const relatedPatterns = [
    /\|\s*\*?\*?跨条线需求关联\*?\*?\s*\|\s*[^\|]*?(\d+)\s*个关联需求/,
    /(?:跨条线需求关联|关联需求)[：:]\s*(\d+)\s*个/,
  ];
  for (const pattern of relatedPatterns) {
    const match = reportContent.match(pattern);
    if (match) {
      summary.relatedCount = match[1];
      break;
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
    console.log('用法: node upload-conscheck-to-tfs.mjs <工作项ID> <报告路径> [选项]');
    console.log('');
    console.log('选项:');
    console.log('  --tags <标签>      额外的标签，用逗号分隔（默认: AI-CHECK）');
    console.log('  --comment <注释>   附件注释（默认: AI需求一致性评估报告）');
    console.log('  --state <状态>     更新需求状态（可选）');
    console.log('  --dry-run          模拟运行，不实际更新');
    console.log('');
    console.log('示例:');
    console.log('  node upload-conscheck-to-tfs.mjs 1445554 "./1445554_需求一致性评估报告_2026-02-27.md"');
    console.log('  node upload-conscheck-to-tfs.mjs 1445554 "./report.md" --state "已评估"');
    process.exit(1);
  }

  // 解析参数
  const workItemId = parseInt(args[0]);
  const reportPath = args[1];

  let tags = ['AI-CHECK'];
  let comment = 'AI需求一致性评估报告';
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
    console.error('\n支持的部署位置:');
    console.error('  1. 与本技能在同一父目录下: ../std-req-analysis/mcp-tfs-upload/');
    console.error('  2. 用户技能目录: ~/.claude/skills/std-req-analysis/mcp-tfs-upload/');
    process.exit(1);
  }

  // 读取报告内容
  const reportContent = fs.readFileSync(fullReportPath, 'utf-8');
  const reportDate = new Date().toISOString().split('T')[0];

  // 提取摘要
  const summary = extractSummaryFromReport(reportContent);

  console.log('\n' + '='.repeat(60));
  console.log('需求一致性评估上传到 TFS');
  console.log('='.repeat(60));
  console.log(`工作项 ID: ${workItemId}`);
  console.log(`报告路径: ${fullReportPath}`);
  console.log(`TFS客户端: ${tfsClientPath}`);
  console.log(`评估日期: ${reportDate}`);
  console.log(`综合评级: ${summary.rating || '未评定'}`);
  console.log(`结论类型: ${summary.conclusion || '未确定'}`);
  console.log(`功能覆盖度: ${summary.coverage || 'N/A'}`);
  console.log(`需求准确度: ${summary.accuracy || 'N/A'}`);
  console.log(`偏离程度: ${summary.deviation || 'N/A'}`);
  console.log(`跨条线: ${summary.crossLine || '未检测'}`);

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
    console.log('\n模拟运行完成，未实际更新。');
    return;
  }

  try {
    // 动态导入 TFSClient
    const { default: TFSClient } = await import(`file://${tfsClientPath}`);
    const client = new TFSClient();
    const witApi = await client.getWorkItemApi();

    // 1. 获取当前工作项
    console.log('\n正在获取当前工作项...');
    const currentWI = await client.getWorkItem(workItemId);
    const currentTags = currentWI.fields['System.Tags'] || '';
    const currentState = currentWI.fields['System.State'];

    console.log(`  标题: ${currentWI.fields['System.Title']}`);
    console.log(`  当前状态: ${currentState}`);
    console.log(`  当前标签: ${currentTags || '(无)'}`);

    // 2. 处理标签（追加模式，保留历史标签）
    console.log('\n正在更新标签...');
    // 使用统一的分隔符：先按分号分割（兼容带空格和不带空格的情况）
    const existingTagList = currentTags
      ? currentTags.split(/;\s*/).filter(t => t.trim()).map(t => t.trim())
      : [];
    // 合并标签并去重（追加模式）
    const newTagList = [...new Set([...existingTagList, ...tags])];
    // 使用标准的 TFS 标签分隔符："; "（分号+空格）
    const newTags = newTagList.join('; ');

    console.log(`  原有标签: ${existingTagList.join(', ') || '(无)'}`);
    console.log(`  新增标签: ${tags.join(', ')}`);
    console.log(`  合并后标签: ${newTags}`);

    // 3. 构建更新文档
    const document = [
      { op: 'replace', path: '/fields/System.Tags', value: newTags }
    ];

    if (newState) {
      document.push({ op: 'replace', path: '/fields/System.State', value: newState });
    }

    // 4. 执行标签更新（使用客户端自定义方法，确保 UTF-8 编码正确）
    let updatedWI = currentWI;
    if (document.length > 0) {
      console.log('\n正在更新工作项标签...');
      updatedWI = await client.updateWorkItemFields(workItemId, document);
      console.log(`  修订版本: ${updatedWI.rev}`);
    }

    // 5. 上传附件（使用 MCP TFS 客户端方法）
    console.log('\n正在上传一致性评估报告附件...');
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
    console.log(`  - 一致性评估报告已上传附件`);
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
