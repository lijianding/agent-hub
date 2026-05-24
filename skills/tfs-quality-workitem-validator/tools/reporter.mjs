/**
 * 质量检查报告模块
 */

/**
 * 生成质检报告
 * @param {Array} duplicateResults - 重复工作项处理结果
 * @param {Map} qualityResults - 质检结果映射
 * @param {Array} unknownStaff - 未知职工列表
 * @param {boolean} isDryRun - 是否为干运行模式
 * @param {string} collection - TFS 集合名称
 * @returns {string} 格式化的报告文本
 */
export function generateReport(duplicateResults = [], qualityResults = new Map(), unknownStaff = [], isDryRun = true, collection = 'WINNING-6.0') {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  let report = '';

  // 报告标题
  report += '========== 软质支持单自动质检报告 ==========\n\n';
  report += `使用集合: ${collection}\n`;
  report += `报告时间: ${timestamp}\n`;

  // 统计汇总
  const stats = calculateStats(duplicateResults, qualityResults, unknownStaff);
  report += '\n---------- 统计汇总 ----------\n';
  report += `质检关闭: ${stats.closeCount} 个\n`;
  report += `转派成功: ${stats.assignCount} 个\n`;
  report += `未知职工: ${stats.unknownCount} 个\n`;
  report += `通过: ${stats.passCount} 个\n`;

  // 未知职工识别
  if (unknownStaff.length > 0) {
    report += '\n---------- 未知职工识别 ----------\n';
    for (const item of unknownStaff) {
      report += `[${item.workItemId}] ${item.detectedName} - 未找到映射关系\n`;
    }
  }

  // 关闭详情
  const closeItems = getCloseItems(duplicateResults, qualityResults);
  if (closeItems.length > 0) {
    report += '\n---------- 关闭详情 ----------\n';
    for (const item of closeItems) {
      report += `[${item.workItemId}] ${item.title}\n`;
      report += `  触发规则: ${item.ruleName}\n`;
    }
  }

  // 转派详情
  const assignItems = getAssignItems(duplicateResults, qualityResults);
  if (assignItems.length > 0) {
    report += '\n---------- 转派详情 ----------\n';
    const grouped = groupByAssignee(assignItems);
    for (const [assignee, items] of grouped.entries()) {
      report += `${assignee}:\n`;
      for (const item of items) {
        report += `  [${item.workItemId}] ${item.title}\n`;
      }
    }
  }

  // 干运行模式提示
  if (isDryRun) {
    report += '\n*预览模式：未实际更新 TFS*\n';
  }

  report += '========================================\n';

  return report;
}

/**
 * 计算统计数据
 */
function calculateStats(duplicateResults, qualityResults, unknownStaff) {
  let closeCount = 0;
  let assignCount = 0;
  let passCount = 0;

  // 统计重复工作项
  duplicateResults.forEach(item => {
    if (item.operation === 'close') closeCount++;
    if (item.operation === 'assign') assignCount++;
  });

  // 统计质检结果
  qualityResults.forEach(result => {
    if (result.operation === 'close') closeCount++;
    if (result.operation === 'assign') assignCount++;
    if (result.operation === 'none' || result.operation === 'skip') passCount++;
  });

  // 未知职工不算在 passCount 中
  passCount += unknownStaff.length;

  return {
    closeCount,
    assignCount,
    unknownCount: unknownStaff.length,
    passCount
  };
}

/**
 * 获取需要关闭的工作项
 */
function getCloseItems(duplicateResults, qualityResults) {
  const items = [];

  duplicateResults.forEach(item => {
    if (item.operation === 'close') {
      items.push({
        workItemId: item.workItemId,
        title: extractTitleFromComment(item.comment),
        ruleName: '重复工作项'
      });
    }
  });

  qualityResults.forEach(result => {
    if (result.operation === 'close') {
      items.push({
        workItemId: result.workItemId,
        title: result.title,
        ruleName: result.ruleName
      });
    }
  });

  return items;
}

/**
 * 获取需要转派的工作项
 */
function getAssignItems(duplicateResults, qualityResults) {
  const items = [];

  duplicateResults.forEach(item => {
    if (item.operation === 'assign') {
      const assignee = item.fields?.['System.AssignedTo'] || 'Unknown';
      items.push({
        workItemId: item.workItemId,
        title: extractTitleFromComment(item.comment),
        assignee
      });
    }
  });

  qualityResults.forEach(result => {
    if (result.operation === 'assign') {
      const assignee = result.fields?.['System.AssignedTo'] || 'Unknown';
      items.push({
        workItemId: result.workItemId,
        title: result.title,
        assignee
      });
    }
  });

  return items;
}

/**
 * 按指派人分组
 */
function groupByAssignee(items) {
  const grouped = new Map();
  items.forEach(item => {
    if (!grouped.has(item.assignee)) {
      grouped.set(item.assignee, []);
    }
    grouped.get(item.assignee).push(item);
  });
  return grouped;
}

/**
 * 从评论中提取标题
 */
function extractTitleFromComment(comment) {
  if (!comment) return '';
  const match = comment.match(/该工作项与 #(\d+) 重复/);
  return match ? `与 #${match[1]} 重复` : '';
}

export default {
  generateReport
};
