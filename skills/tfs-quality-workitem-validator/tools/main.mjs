#!/usr/bin/env node
/**
 * 软质支持单自动质检工具
 */

import TFSClient from '../../tfs2018-integration/tools/tfs-client.mjs';
import { QualityChecker } from './quality-checker.mjs';
import { generateReport } from './reporter.mjs';
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'fs';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

/**
 * 加载配置文件
 */
function loadConfig() {
  const configDir = resolve(__dirname, '../config');
  const staffMappingPath = resolve(configDir, 'staff-mapping.json');
  const wiqlPath = resolve(configDir, 'qa-wiql.json');

  // 读取 staff-mapping.json
  let staffList = [];
  if (existsSync(staffMappingPath)) {
    try {
      const staffMappingContent = readFileSync(staffMappingPath, 'utf-8');
      const staffMapping = JSON.parse(staffMappingContent);
      staffList = staffMapping.staff || [];
    } catch (error) {
      throw new Error(`配置文件格式错误: ${staffMappingPath} - ${error.message}`);
    }
  } else {
    throw new Error(`配置文件不存在: ${staffMappingPath}`);
  }

  // 读取 qa-wiql.json
  let wiql = '';
  if (existsSync(wiqlPath)) {
    try {
      const wiqlContent = readFileSync(wiqlPath, 'utf-8');
      const wiqlConfig = JSON.parse(wiqlContent);
      wiql = wiqlConfig.wiql || '';
    } catch (error) {
      throw new Error(`配置文件格式错误: ${wiqlPath} - ${error.message}`);
    }
  } else {
    throw new Error(`配置文件不存在: ${wiqlPath}`);
  }

  return { staffList, wiql };
}

/**
 * 初始化日志系统
 */
function initLogger() {
  const logsDir = resolve(__dirname, '../logs');
  if (!existsSync(logsDir)) {
    mkdirSync(logsDir, { recursive: true });
  }

  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  const logFilePath = resolve(logsDir, `quality-check-${timestamp}.log`);

  return logFilePath;
}

/**
 * 写入日志
 */
function writeLog(logFilePath, message) {
  if (!logFilePath) return;
  const timestamp = new Date().toISOString();
  const logEntry = `[${timestamp}] ${message}\n`;
  writeFileSync(logFilePath, logEntry, { flag: 'a' });
}

/**
 * API 超时重试机制
 * @param {Function} fn - 要执行的异步函数
 * @param {number} maxRetries - 最大重试次数
 * @param {number} delay - 重试间隔（毫秒）
 * @returns {Promise<any>} 
 */
async function retryOperation(fn, maxRetries = 3, delay = 5000) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn();
    } catch (error) {
      // 超时错误才重试
      if (error.message.includes('ETIMEDOUT') || error.message.includes('timeout')) {
        if (i === maxRetries - 1) {
          throw new Error(`API 调用超时，已重试 ${maxRetries} 次`);
        }
        await new Promise(resolve => setTimeout(resolve, delay));
        continue;
      }
      // 其他错误直接抛出
      throw error;
    }
  }
}

/**
 * 执行 TFS 操作
 */
async function executeOperations(client, operations, logFilePath) {
  const results = {
    success: 0,
    failed: 0
  };

  for (const op of operations) {
    try {
      // 先更新字段和评论
      if (op.operation === 'close') {
        await retryOperation(() => client.updateWorkItemFields(op.workItemId, op.fields, op.comment));
        writeLog(logFilePath, `INFO: 关闭工作项 #${op.workItemId} 成功`);
      } else if (op.operation === 'assign') {
        await retryOperation(() => client.updateWorkItemFields(op.workItemId, op.fields, op.comment));
        writeLog(logFilePath, `INFO: 转派工作项 #${op.workItemId} 成功`);
      }

      // 添加标签（如果有）
      if (op.tags && op.tags.length > 0) {
        await retryOperation(() => client.addTags(op.workItemId, op.tags));
        writeLog(logFilePath, `INFO: 工作项 #${op.workItemId} 添加标签: ${op.tags.join(', ')}`);
      }

      results.success++;
    } catch (error) {
      writeLog(logFilePath, `ERROR: 处理工作项 #${op.workItemId} 失败 - ${error.message}`);
      results.failed++;

      // 权限不足错误，停止整个流程
      if (error.message.includes('403') || error.message.includes('permission')) {
        throw new Error(`权限不足，请联系管理员。工作项 #${op.workItemId}`);
      }

      // API 限流错误，停止整个流程
      if (error.message.includes('429') || error.message.includes('rate limit')) {
        throw new Error(`API 限流，请稍后重试。工作项 #${op.workItemId}`);
      }

      // 超时错误，停止整个流程（已重试3次后）
      if (error.message.includes('ETIMEDOUT') || error.message.includes('timeout')) {
        throw new Error(`API 调用超时，已重试3次。工作项 #${op.workItemId}`);
      }
    }
  }

  return results;
}

/**
 * 解析命令行参数
 */
function parseArgs() {
  const args = process.argv.slice(2);
  const options = {
    dryRun: false,
    tfsId: null,
    collection: 'WINNING-6.0'
  };

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--dry-run') {
      options.dryRun = true;
    } else if (args[i] === '--no-dry-run') {
      options.dryRun = false;
    } else if (args[i] === '--tfs-id' && i + 1 < args.length) {
      options.tfsId = args[++i];
    } else if (args[i] === '--collection' && i + 1 < args.length) {
      options.collection = args[++i];
    }
  }

  return options;
}

/**
 * 主流程
 */
async function main() {
  const startTime = Date.now();
  let logFilePath = null;

  try {
    // 1. 解析命令行参数
    const options = parseArgs();

    // 2. 初始化日志系统
    logFilePath = initLogger();
    writeLog(logFilePath, `INFO: 启动质检流程，参数: ${JSON.stringify(options)}`);

    // 3. 加载配置
    writeLog(logFilePath, 'INFO: 加载配置文件...');
    const { staffList, wiql } = loadConfig();
    writeLog(logFilePath, `INFO: 加载完成，职工数量: ${staffList.length}`);

    // 4. 创建 TFS Client 和质量检查器
    writeLog(logFilePath, 'INFO: 创建 TFS Client 和质量检查器...');
    const client = new TFSClient(options.collection);
    const checker = new QualityChecker({
      client,
      staffList
    });

    // 5. 执行 WIQL 查询或获取指定工作项
    let workItems = [];
    if (options.tfsId) {
      writeLog(logFilePath, `INFO: 获取指定工作项 #${options.tfsId}...`);
      const workItem = await client.getWorkItem(options.tfsId);
      if (!workItem) {
        throw new Error(`工作项不存在: #${options.tfsId}`);
      }
      workItems = [workItem];
    } else {
      writeLog(logFilePath, 'INFO: 执行 WIQL 查询...');
      workItems = await client.queryWorkItems(wiql);
      if (!workItems) {
        throw new Error('WIQL 查询返回空结果');
      }
      if (!Array.isArray(workItems)) {
        throw new Error('WIQL 查询返回格式错误');
      }
    }
    writeLog(logFilePath, `INFO: 查询到 ${workItems.length} 个工作项`);

    // 6. 批量检查重复工作项
    writeLog(logFilePath, 'INFO: 检查重复工作项...');
    const duplicateResults = await checker.batchCheckDuplicates(workItems);
    writeLog(logFilePath, `INFO: 检测到 ${duplicateResults.length} 个重复工作项`);

    const duplicateIds = new Set(duplicateResults.map(r => String(r.workItemId)));
    let remainingItems = workItems.filter(wi => !duplicateIds.has(String(wi.id)));
    writeLog(logFilePath, `INFO: 剩余 ${remainingItems.length} 个工作项待质检`);

    // 7. 逐个检查剩余工作项
    writeLog(logFilePath, 'INFO: 执行质检...');
    const qualityResults = await checker.batchCheck(remainingItems);
    writeLog(logFilePath, `INFO: 质检完成，${qualityResults.size} 个工作项需要处理`);

    // 8. 获取未知职工列表
    const unknownStaff = checker.getUnknownStaff();
    writeLog(logFilePath, `INFO: 识别到 ${unknownStaff.length} 个未知职工`);

    // 9. 生成报告
    const report = generateReport(duplicateResults, qualityResults, unknownStaff, options.dryRun, options.collection);
    console.log(report);

    // 10. 保存 JSON 报告
    const qaReportDir = resolve(__dirname, '../qa-report');
    if (!existsSync(qaReportDir)) {
      mkdirSync(qaReportDir, { recursive: true });
    }
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
    const jsonReportPath = resolve(qaReportDir, `qa-report-${timestamp}.json`);
    const jsonReport = {
      timestamp: new Date().toISOString(),
      collection: options.collection,
      stats: {
        totalScanned: workItems.length,
        duplicateCount: duplicateResults.length,
        qualityCount: qualityResults.size,
        unknownStaffCount: unknownStaff.length,
        passCount: workItems.length - duplicateResults.length - qualityResults.size - unknownStaff.length
      },
      duplicateResults,
      qualityResults: Array.from(qualityResults.values()),
      unknownStaff
    };
    writeFileSync(jsonReportPath, JSON.stringify(jsonReport, null, 2), 'utf-8');
    writeLog(logFilePath, `INFO: 报告已保存到 ${jsonReportPath}`);

    // 11. 执行 TFS 操作（如果不是 dry-run）
    if (!options.dryRun) {
      writeLog(logFilePath, 'INFO: 执行 TFS 操作...');
      const allOperations = [...duplicateResults, ...Array.from(qualityResults.values())];
      const executionResults = await executeOperations(client, allOperations, logFilePath);
      writeLog(logFilePath, `INFO: TFS 操作完成，成功: ${executionResults.success}, 失败: ${executionResults.failed}`);
      console.log(`\n操作完成：成功 ${executionResults.success} 个，失败 ${executionResults.failed} 个`);
    } else {
      writeLog(logFilePath, 'INFO: 预览模式，未实际执行 TFS 操作');
      console.log('\n⚠️  确认无误后，使用 --no-dry-run 执行实际质检');
    }

    const endTime = Date.now();
    const duration = Math.round((endTime - startTime) / 1000);
    writeLog(logFilePath, `INFO: 质检流程完成，耗时: ${duration} 秒`);
    console.log(`\n耗时: ${duration} 秒`);

  } catch (error) {
    console.error(`\n错误: ${error.message}`);

    if (logFilePath) {
      writeLog(logFilePath, `ERROR: ${error.message}`);
    }

    // 网络错误处理
    if (error.message.includes('ENOTFOUND') || error.message.includes('ECONNREFUSED') || error.message.includes('network')) {
      console.error('\n网络不可用，停止整个流程');
      if (logFilePath) {
        writeLog(logFilePath, 'ERROR: 网络不可用，停止整个流程');
      }
      process.exit(1);
    }

    // API 限流或权限错误
    if (error.message.includes('429') || error.message.includes('rate limit') || error.message.includes('403') || error.message.includes('permission')) {
      console.error(`\n${error.message}`);
      if (logFilePath) {
        writeLog(logFilePath, `ERROR: ${error.message}`);
      }
      process.exit(1);
    }

    // 其他错误
    if (logFilePath) {
      writeLog(logFilePath, `ERROR: 未知错误 - ${error.stack}`);
    }
    process.exit(1);
  }
}

main();
