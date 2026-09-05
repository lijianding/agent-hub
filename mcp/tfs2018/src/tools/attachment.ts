/**
 * 附件管理工具
 */

import * as fs from 'fs';
import * as path from 'path';
import * as zlib from 'zlib';
import * as https from 'https';
import * as http from 'http';
import { getTFSClient, loadConfig, makeHttpRequest } from '../utils/tfs-client.js';

/**
 * 获取工作项的附件列表
 */
export async function listAttachments(workItemId: number): Promise<any> {
  const client = getTFSClient();
  const workItem = await client.getWorkItem(workItemId);
  const relations = workItem.relations || [];

  const attachments = relations
    .filter(r => r.rel === 'AttachedFile')
    .map((r, index) => ({
      index,
      name: r.attributes?.name || `附件${index + 1}`,
      url: r.url,
      size: r.attributes?.resourceSize || 0
    }));

  return {
    workItemId,
    count: attachments.length,
    attachments
  };
}

/**
 * 下载单个附件
 */
async function downloadAttachment(
  attachmentUrl: string,
  targetPath: string
): Promise<string> {
  return new Promise((resolve, reject) => {
    loadConfig().then(config => {
      const urlObj = new URL(attachmentUrl);
      const isHttps = urlObj.protocol === 'https:';

      const httpModule = isHttps ? https : http;

      const requestOptions = {
        hostname: urlObj.hostname,
        port: urlObj.port || (isHttps ? 443 : 80),
        path: urlObj.pathname + urlObj.search,
        method: 'GET',
        headers: {
          Authorization: `Basic ${Buffer.from(':' + config.pat).toString('base64')}`
        }
      };

      const req = httpModule.request(requestOptions, (res: any) => {
        if (res.statusCode !== 200) {
          reject(new Error(`下载失败: HTTP ${res.statusCode}`));
          return;
        }

        const fileStream = fs.createWriteStream(targetPath);
        const isGzip = res.headers['content-encoding'] === 'gzip';

        if (isGzip) {
          const gunzip = zlib.createGunzip();
          res.pipe(gunzip)
            .on('error', (err: Error) => {
              fs.unlink(targetPath, () => {});
              reject(err);
            })
            .pipe(fileStream);
        } else {
          res.pipe(fileStream);
        }

        fileStream.on('finish', () => {
          fileStream.close();
          resolve(targetPath);
        });

        fileStream.on('error', (err: Error) => {
          fs.unlink(targetPath, () => {});
          reject(err);
        });
      });

      req.on('error', (err: Error) => {
        fs.unlink(targetPath, () => {});
        reject(err);
      });

      req.end();
    }).catch(reject);
  });
}

/**
 * 下载工作项的所有附件
 */
export async function downloadAttachments(
  workItemId: number,
  targetDir?: string
): Promise<any> {
  const attachments = await listAttachments(workItemId);

  if (attachments.count === 0) {
    return {
      success: true,
      message: '工作项没有附件',
      workItemId,
      downloaded: []
    };
  }

  // 默认下载到 PRD/{工作项ID} 目录
  const downloadDir = targetDir || path.join(process.cwd(), 'PRD', String(workItemId));

  if (!fs.existsSync(downloadDir)) {
    fs.mkdirSync(downloadDir, { recursive: true });
  }

  const downloaded: any[] = [];

  for (const attachment of attachments.attachments) {
    try {
      const urlMatch = attachment.url.match(/filename=([^&]+)/);
      let fileName = urlMatch ? decodeURIComponent(urlMatch[1]) : attachment.name;
      const targetPath = path.join(downloadDir, fileName);

      await downloadAttachment(attachment.url, targetPath);
      downloaded.push({ name: fileName, success: true, path: targetPath });
    } catch (error: any) {
      downloaded.push({ name: attachment.name, success: false, error: error.message });
    }
  }

  const successCount = downloaded.filter(d => d.success).length;

  return {
    success: true,
    workItemId,
    downloadDir,
    total: attachments.count,
    successCount,
    failCount: attachments.count - successCount,
    downloaded
  };
}

/**
 * 上传单个附件到工作项
 */
export async function uploadAttachment(
  workItemId: number,
  filePath: string,
  options?: { fileName?: string; comment?: string }
): Promise<any> {
  const { fileName, comment } = options || {};

  if (!fs.existsSync(filePath)) {
    throw new Error(`文件不存在: ${filePath}`);
  }

  const actualFileName = fileName || path.basename(filePath);
  const fileSize = fs.statSync(filePath).size;

  // 如果启用覆盖模式，先删除已存在的同名附件
  await removeExistingAttachment(workItemId, actualFileName);

  // 构建上传 URL
  const config = await loadConfig();
  const uploadUrl = new URL(`${config.serverUrl}/_apis/wit/attachments`);
  uploadUrl.searchParams.append('fileName', actualFileName);
  uploadUrl.searchParams.append('api-version', '4.1');

  // 读取文件内容
  const fileContent = fs.readFileSync(filePath);

  // 发送上传请求
  const uploadResponse = await makeHttpRequest(
    uploadUrl.href,
    'POST',
    fileContent,
    {
      'Content-Type': 'application/octet-stream',
      'Content-Length': String(fileSize)
    }
  );

  if (uploadResponse.statusCode !== 201) {
    throw new Error(`上传附件失败: HTTP ${uploadResponse.statusCode}`);
  }

  const attachmentData = JSON.parse(uploadResponse.body);
  const attachmentUrl = attachmentData.url;

  // 添加附件关联到工作项
  const document = [
    {
      op: 'add',
      path: '/relations/-',
      value: {
        rel: 'AttachedFile',
        url: attachmentUrl,
        attributes: {
          comment: comment || `上传文件: ${actualFileName}`
        }
      }
    }
  ];

  const updateUrl = `${config.serverUrl}/_apis/wit/workitems/${workItemId}?api-version=4.1`;
  const updateResponse = await makeHttpRequest(
    updateUrl,
    'PATCH',
    JSON.stringify(document),
    { 'Content-Type': 'application/json-patch+json' }
  );

  if (updateResponse.statusCode !== 200) {
    throw new Error(`关联附件到工作项失败: HTTP ${updateResponse.statusCode}`);
  }

  return {
    success: true,
    workItemId,
    fileName: actualFileName,
    attachmentUrl,
    message: `成功上传附件 "${actualFileName}" 到工作项 ${workItemId}`
  };
}

/**
 * 删除已存在的同名附件关联
 */
async function removeExistingAttachment(
  workItemId: number,
  fileName: string
): Promise<boolean> {
  try {
    const client = getTFSClient();
    const workItem = await client.getWorkItem(workItemId);
    const relations = workItem.relations || [];

    const existingRelation = relations.find(r => {
      if (r.rel !== 'AttachedFile') return false;
      return r.attributes?.name === fileName;
    });

    if (!existingRelation) return false;

    const config = await loadConfig();
    const document = [
      {
        op: 'remove',
        path: '/relations/-',
        value: existingRelation
      }
    ];

    const updateUrl = `${config.serverUrl}/_apis/wit/workitems/${workItemId}?api-version=4.1`;
    await makeHttpRequest(
      updateUrl,
      'PATCH',
      JSON.stringify(document),
      { 'Content-Type': 'application/json-patch+json' }
    );

    return true;
  } catch {
    return false;
  }
}
