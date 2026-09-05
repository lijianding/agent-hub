/**
 * 工作项查询工具
 */

import * as fs from 'fs';
import * as path from 'path';
import * as http from 'http';
import * as https from 'https';
import * as zlib from 'zlib';
import { getTFSClient, getCollections, loadConfig, WorkItem } from '../utils/tfs-client.js';

/**
 * HTML 中提取的图片引用
 */
interface ImageRef {
  index: number;
  src: string;
  alt: string;
}

/**
 * 保存到本地的图片信息
 */
interface SavedImage {
  index: number;
  src: string;
  alt: string;
  filePath: string;
  source: 'description' | 'demandAnalysis';
}

/** 单张图片大小上限 (2MB) */
const MAX_IMAGE_SIZE = 2 * 1024 * 1024;
/** 最多处理的图片数量 */
const MAX_IMAGE_COUNT = 10;

/**
 * 从 HTML 中提取 <img> 标签的 src 和 alt
 */
function extractImagesFromHtml(html: string): ImageRef[] {
  if (!html) return [];
  const images: ImageRef[] = [];
  const regex = /<img[^>]+src=["']([^"']+)["'][^>]*(?:alt=["']([^"']*?)["'])?[^>]*>/gi;
  let match: RegExpExecArray | null;
  let idx = 0;
  while ((match = regex.exec(html)) !== null) {
    images.push({ index: idx++, src: match[1], alt: match[2] || '' });
  }
  return images;
}

/**
 * 从 URL 中提取文件扩展名
 */
function getImageExtension(url: string): string {
  try {
    const urlObj = new URL(url);
    const pathname = urlObj.pathname;
    const ext = path.extname(pathname).toLowerCase();
    // 只允许常见图片扩展名
    if (['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.svg'].includes(ext)) {
      return ext;
    }
  } catch { /* ignore */ }
  return '.png';
}

/**
 * 下载图片并保存到本地文件
 */
async function downloadImageToFile(
  imageUrl: string,
  savePath: string
): Promise<boolean> {
  try {
    const config = await loadConfig();
    const urlObj = new URL(imageUrl);
    const isHttps = urlObj.protocol === 'https:';
    const httpModule = isHttps ? https : http;

    return new Promise((resolve) => {
      const requestOptions = {
        hostname: urlObj.hostname,
        port: urlObj.port || (isHttps ? 443 : 80),
        path: urlObj.pathname + urlObj.search,
        method: 'GET',
        headers: {
          Authorization: `Basic ${Buffer.from(':' + config.pat).toString('base64')}`,
          Accept: 'image/*',
        },
      };

      const req = httpModule.request(requestOptions, (res) => {
        if (!res.statusCode || res.statusCode !== 200) {
          resolve(false);
          return;
        }

        // 确保目录存在
        fs.mkdirSync(path.dirname(savePath), { recursive: true });

        const fileStream = fs.createWriteStream(savePath);
        let totalSize = 0;
        const isGzip = res.headers['content-encoding'] === 'gzip';
        const dataStream = isGzip ? res.pipe(zlib.createGunzip()) : res;

        dataStream.on('data', (chunk: Buffer) => {
          totalSize += chunk.length;
          if (totalSize > MAX_IMAGE_SIZE) {
            fileStream.destroy();
            res.destroy();
            // 删除不完整的文件
            try { fs.unlinkSync(savePath); } catch { /* ignore */ }
            resolve(false);
            return;
          }
        });

        dataStream.pipe(fileStream);

        fileStream.on('finish', () => {
          resolve(true);
        });

        fileStream.on('error', () => {
          try { fs.unlinkSync(savePath); } catch { /* ignore */ }
          resolve(false);
        });
      });

      req.on('error', () => resolve(false));
      req.setTimeout(30000, () => { req.destroy(); resolve(false); });
      req.end();
    });
  } catch {
    return false;
  }
}

/**
 * 格式化工作项为可读格式
 */
function formatWorkItem(workItem: WorkItem): any {
  const fields = workItem.fields || {};

  return {
    id: workItem.id,
    title: fields['System.Title'] || '',
    type: fields['System.WorkItemType'] || '',
    state: fields['System.State'] || '',
    reason: fields['System.Reason'] || '',
    priority: fields['Microsoft.VSTS.Common.Priority'] || '',
    severity: fields['Microsoft.VSTS.Common.Severity'] || '',
    assignedTo: fields['System.AssignedTo']?.displayName ||
                fields['System.AssignedTo'] || '未分配',
    createdDate: fields['System.CreatedDate'] || '',
    changedDate: fields['System.ChangedDate'] || '',
    project: fields['System.TeamProject'] || '',
    description: fields['System.Description'] || '',
    demandAnalysis: fields['Winning.Demand.Analysis'] || '',
    tags: fields['System.Tags'] || '',
    url: workItem.url || '',
    relations: workItem.relations || [],
  };
}

/**
 * 在所有集合中并行查找工作项
 */
async function findWorkItemInCollections(id: number): Promise<{
  workItem: WorkItem;
  collectionName: string;
} | null> {
  const collections = getCollections();
  const entries = Object.entries(collections);

  const results = await Promise.allSettled(
    entries.map(async ([name]) => {
      const client = getTFSClient(name);
      const workItem = await client.getWorkItem(id);
      if (workItem && workItem.id) {
        return { workItem, collectionName: name };
      }
      throw new Error('not found');
    })
  );

  for (const result of results) {
    if (result.status === 'fulfilled') {
      return result.value;
    }
  }
  return null;
}

/**
 * 获取工作项详情
 */
export async function getWorkItem(
  id: number,
  collection?: string,
  embedImages?: boolean
): Promise<any> {
  let workItem: WorkItem;
  let collectionName: string;

  if (collection) {
    const client = getTFSClient(collection);
    workItem = await client.getWorkItem(id);
    collectionName = collection;
  } else {
    const result = await findWorkItemInCollections(id);
    if (!result) {
      throw new Error(`工作项 ${id} 在所有集合中都未找到`);
    }
    workItem = result.workItem;
    collectionName = result.collectionName;
  }

  const formatted = formatWorkItem(workItem);

  const base: any = {
    ...formatted,
    collection: collectionName,
  };

  // 提取 HTML 描述中的内嵌图片并保存到本地
  if (embedImages) {
    const allImages: SavedImage[] = [];
    let imageIndex = 0;

    // 图片保存到 temp/tfs-images/{workItemId}/ 目录
    const imageDir = path.join(process.cwd(), 'temp', 'tfs-images', String(id));

    const sources: Array<{ html: string; label: 'description' | 'demandAnalysis' }> = [
      { html: formatted.description, label: 'description' },
      { html: formatted.demandAnalysis, label: 'demandAnalysis' },
    ];

    for (const { html, label } of sources) {
      const refs = extractImagesFromHtml(html);
      for (const ref of refs) {
        if (allImages.length >= MAX_IMAGE_COUNT) break;

        // 跳过已经是 data URI 的图片
        if (ref.src.startsWith('data:')) continue;

        const ext = getImageExtension(ref.src);
        const fileName = `${label}_${imageIndex}${ext}`;
        const filePath = path.join(imageDir, fileName);

        const success = await downloadImageToFile(ref.src, filePath);
        if (success) {
          allImages.push({
            index: imageIndex,
            src: ref.src,
            alt: ref.alt,
            filePath,
            source: label,
          });
        }
        imageIndex++;
      }
    }

    base.images = allImages;
    base.imagesSaved = allImages.length;
  }

  return base;
}

/**
 * 查询我的任务
 */
export async function getMyTasks(project?: string): Promise<any[]> {
  const client = getTFSClient();
  const tasks = await client.getMyTasks(project);
  return tasks.map(formatWorkItem);
}

/**
 * 查询开放的 Bug
 */
export async function getOpenBugs(project?: string): Promise<any[]> {
  const client = getTFSClient();
  const bugs = await client.getOpenBugs(project);
  return bugs.map(formatWorkItem);
}

/**
 * 查询最近解决的工作项
 */
export async function getRecentResolved(
  project?: string,
  days: number = 7
): Promise<any[]> {
  const client = getTFSClient();
  const items = await client.getRecentResolvedWorkItems(project, days);
  return items.map(formatWorkItem);
}

/**
 * 按关键字搜索工作项（跨集合）
 */
export async function searchWorkItems(
  keyword: string,
  collection?: string,
  project?: string,
  workItemType?: string,
  top: number = 50
): Promise<any> {
  let allResults: any[] = [];
  let searchedCollections: string[] = [];

  if (collection) {
    // 指定集合
    const client = getTFSClient(collection);
    const items = await client.searchWorkItemsByKeyword(keyword, project, workItemType, top);
    allResults = items.map(formatWorkItem).map(item => ({ ...item, collection }));
    searchedCollections = [collection];
  } else {
    // 跨所有集合搜索
    const collections = getCollections();
    const entries = Object.entries(collections);
    searchedCollections = entries.map(([name]) => name);

    const results = await Promise.allSettled(
      entries.map(async ([name]) => {
        const client = getTFSClient(name);
        const items = await client.searchWorkItemsByKeyword(keyword, project, workItemType, top);
        return items.map(formatWorkItem).map(item => ({ ...item, collection: name }));
      })
    );

    for (const result of results) {
      if (result.status === 'fulfilled' && result.value) {
        allResults.push(...result.value);
      }
    }

    // 按 changedDate 降序排序，取 top 条
    allResults.sort((a, b) => {
      const dateA = a.changedDate ? new Date(a.changedDate).getTime() : 0;
      const dateB = b.changedDate ? new Date(b.changedDate).getTime() : 0;
      return dateB - dateA;
    });

    if (allResults.length > top) {
      allResults = allResults.slice(0, top);
    }
  }

  return {
    keyword,
    total: allResults.length,
    collections: searchedCollections,
    workItems: allResults,
  };
}

/**
 * 获取工作项关系（父项或子项）
 */
export async function getWorkItemRelations(
  id: number,
  relationType?: 'parent' | 'children',
  collection?: string
): Promise<any> {
  let workItem: WorkItem;
  let collectionName: string;
  let client: ReturnType<typeof getTFSClient>;

  if (collection) {
    client = getTFSClient(collection);
    workItem = await client.getWorkItem(id);
    collectionName = collection;
  } else {
    const result = await findWorkItemInCollections(id);
    if (!result) {
      throw new Error(`工作项 ${id} 在所有集合中都未找到`);
    }
    workItem = result.workItem;
    collectionName = result.collectionName;
    client = getTFSClient(collectionName);
  }

  if (!workItem.relations || workItem.relations.length === 0) {
    return {
      workItemId: id,
      collection: collectionName,
      title: workItem.fields['System.Title'],
      relations: [],
    };
  }

  const relatedIds: { id: number; type: string }[] = [];

  workItem.relations.forEach((rel) => {
    const url = rel.url;
    const itemId = parseInt(url.substring(url.lastIndexOf('/') + 1));

    if (relationType === 'parent' && rel.rel === 'System.LinkTypes.Hierarchy-Reverse') {
      relatedIds.push({ id: itemId, type: 'parent' });
    }

    if ((relationType === 'children' || !relationType) && rel.rel === 'System.LinkTypes.Hierarchy-Forward') {
      relatedIds.push({ id: itemId, type: 'child' });
    }
  });

  if (relatedIds.length === 0) {
    return {
      workItemId: id,
      collection: collectionName,
      title: workItem.fields['System.Title'],
      relations: [],
    };
  }

  const ids = relatedIds.map(r => r.id);
  const relatedWorkItems = await client.getWorkItems(ids);

  const relations = relatedWorkItems.map(wi => {
    const relation = relatedIds.find(r => r.id === wi.id);
    return {
      ...formatWorkItem(wi),
      relationType: relation?.type,
    };
  });

  return {
    workItemId: id,
    collection: collectionName,
    title: workItem.fields['System.Title'],
    relations,
  };
}
