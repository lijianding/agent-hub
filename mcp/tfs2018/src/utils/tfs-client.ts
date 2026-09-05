/**
 * TFS 2018 Client Wrapper for MCP Server
 * 卫宁健康 WINNING-6.0 团队
 */

import * as http from 'http';
import * as https from 'https';
import * as azureDevOps from 'azure-devops-node-api';
import { COLLECTIONS, PROJECTS, PROJECT_TO_COLLECTION, REQUEST_TIMEOUT_MS } from '../config/constants.js';
import {
  TFSConfig,
  loadConfig,
  loadConfigSync,
  saveConfig,
  requestConfigInteractively
} from '../config/manager.js';
import { logger } from './logger.js';

// 模块级 HTTP Agent 单例（复用 TCP 连接）
const httpAgent = new http.Agent({
  timeout: REQUEST_TIMEOUT_MS,
  keepAlive: true,
});

const httpsAgent = new https.Agent({
  timeout: REQUEST_TIMEOUT_MS,
  keepAlive: true,
});

// 工作项接口
export interface WorkItem {
  id: number;
  rev?: number;
  fields: Record<string, any>;
  relations?: WorkItemRelation[];
  url?: string;
}

export interface WorkItemRelation {
  rel: string;
  url: string;
  attributes?: Record<string, any>;
}

/**
 * 格式化日期为 WIQL 格式
 */
function formatDateForWIQL(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

/**
 * HTTP 请求辅助方法
 */
export async function makeHttpRequest(
  url: string,
  method: string,
  body: Buffer | string | null = null,
  headers: Record<string, string> = {}
): Promise<{ statusCode: number; headers: any; body: string }> {
  const config = await loadConfig();
  const urlObj = new URL(url);
  const isHttps = urlObj.protocol === 'https:';

  // 将 body 转换为 Buffer 以正确计算 Content-Length（特别是包含非 ASCII 字符时）
  let bodyBuffer: Buffer | null = null;
  if (body) {
    bodyBuffer = typeof body === 'string' ? Buffer.from(body, 'utf-8') : body;
  }

  const requestOptions = {
    hostname: urlObj.hostname,
    port: urlObj.port || (isHttps ? 443 : 80),
    path: urlObj.pathname + urlObj.search,
    method: method,
    headers: {
      ...headers,
      Authorization: `Basic ${Buffer.from(':' + config.pat).toString('base64')}`,
      Accept: 'application/json',
      // 显式设置 Content-Length 以确保请求体正确发送
      ...(bodyBuffer ? { 'Content-Length': bodyBuffer.length } : {}),
    },
  };

  return new Promise((resolve, reject) => {
    const requestModule = isHttps ? https : http;

    const req = requestModule.request(requestOptions, (res) => {
      let responseData = '';
      res.on('data', (chunk) => (responseData += chunk));
      res.on('end', () => {
        resolve({
          statusCode: res.statusCode || 0,
          headers: res.headers,
          body: responseData,
        });
      });
    });

    // 设置超时处理
    req.setTimeout(REQUEST_TIMEOUT_MS, () => {
      req.destroy();
      reject(new Error(`TFS 请求超时：服务器在 ${REQUEST_TIMEOUT_MS / 1000} 秒内未响应。请检查网络连接或稍后重试。`));
    });

    req.on('error', reject);

    if (bodyBuffer) {
      req.write(bodyBuffer);
    }
    req.end();
  });
}

/**
 * TFS 客户端类
 */
export class TFSClient {
  private collectionName: string;
  private serverUrl: string;
  private authHandler: any;
  private connection: any;
  private witApi: any = null;
  private gitApi: any = null;
  private config: TFSConfig;

  constructor(collectionName?: string, config?: TFSConfig) {
    // 同步加载配置（构造函数不能是异步的）
    this.config = config || loadConfigSync();
    const targetCollection = collectionName || this.config.defaultCollection || 'WINNING-6.0';

    this.collectionName = targetCollection;
    this.serverUrl = COLLECTIONS[targetCollection]?.url || this.config.serverUrl;
    this.authHandler = azureDevOps.getPersonalAccessTokenHandler(this.config.pat);

    // 根据 URL 协议选择合适的 agent（复用模块级单例）
    const isHttps = this.serverUrl.startsWith('https');
    const agent = isHttps ? httpsAgent : httpAgent;

    // 创建带有超时配置的连接
    this.connection = new azureDevOps.WebApi(this.serverUrl, this.authHandler, {
      agent: agent,
    } as any);
  }

  /**
   * 获取配置
   */
  getConfig(): TFSConfig {
    return this.config;
  }

  /**
   * 获取集合名称
   */
  getCollectionName(): string {
    return this.collectionName;
  }

  /**
   * 切换集合
   */
  switchCollection(collectionName: string): void {
    if (!COLLECTIONS[collectionName]) {
      throw new Error(
        `集合不存在: ${collectionName}。可用集合: ${Object.keys(COLLECTIONS).join(', ')}`
      );
    }

    this.collectionName = collectionName;
    this.serverUrl = COLLECTIONS[collectionName].url;

    // 根据 URL 协议选择合适的 agent（复用模块级单例）
    const isHttps = this.serverUrl.startsWith('https');
    const agent = isHttps ? httpsAgent : httpAgent;

    // 创建带有超时配置的连接
    this.connection = new azureDevOps.WebApi(this.serverUrl, this.authHandler, {
      agent: agent,
    } as any);
    this.witApi = null;
    this.gitApi = null;
  }

  /**
   * 获取工作项 API
   */
  private async getWorkItemApi(): Promise<any> {
    if (!this.witApi) {
      this.witApi = await this.connection.getWorkItemTrackingApi();
    }
    return this.witApi;
  }

  /**
   * 获取 Git API
   */
  async getGitApi(): Promise<any> {
    if (!this.gitApi) {
      this.gitApi = await this.connection.getGitApi();
    }
    return this.gitApi;
  }

  /**
   * 获取单个工作项
   */
  async getWorkItem(id: number, project?: string): Promise<WorkItem> {
    const witApi = await this.getWorkItemApi();
    return await witApi.getWorkItem(id, null, null, 'All', project);
  }

  /**
   * 获取多个工作项
   */
  async getWorkItems(ids: number[], project?: string): Promise<WorkItem[]> {
    const witApi = await this.getWorkItemApi();
    return await witApi.getWorkItems(ids, null, null, 'All', null, project);
  }

  /**
   * 执行 WIQL 查询
   */
  async queryWorkItems(wiql: string, project?: string): Promise<WorkItem[]> {
    const witApi = await this.getWorkItemApi();
    const queryResult = await witApi.queryByWiql({ query: wiql });

    if (!queryResult.workItems || queryResult.workItems.length === 0) {
      return [];
    }

    const ids = queryResult.workItems.map((wi: any) => wi.id);
    return await witApi.getWorkItems(ids, null, null, 'All', null, project);
  }

  /**
   * 获取我的任务
   */
  async getMyTasks(project?: string): Promise<WorkItem[]> {
    let wiql = `
      SELECT [System.Id], [System.Title], [System.State], [System.AssignedTo]
      FROM WorkItems
      WHERE [System.WorkItemType] = 'Task'
      AND [System.State] <> 'Closed'
      AND [System.AssignedTo] = @me
    `;

    if (project) {
      wiql += ` AND [System.TeamProject] = '${project}'`;
    }

    wiql += ' ORDER BY [System.ChangedDate] DESC';
    return await this.queryWorkItems(wiql, project);
  }

  /**
   * 获取开放的 Bug
   */
  async getOpenBugs(project?: string): Promise<WorkItem[]> {
    let wiql = `
      SELECT [System.Id], [System.Title], [System.State], [Microsoft.VSTS.Common.Severity]
      FROM WorkItems
      WHERE [System.WorkItemType] = 'Bug'
      AND [System.State] <> 'Closed'
    `;

    if (project) {
      wiql += ` AND [System.TeamProject] = '${project}'`;
    }

    wiql += ' ORDER BY [System.CreatedDate] DESC';
    return await this.queryWorkItems(wiql, project);
  }

  /**
   * 获取最近解决的工作项
   */
  async getRecentResolvedWorkItems(
    project?: string,
    days: number = 7,
    states: string[] = ['Resolved', 'Closed']
  ): Promise<WorkItem[]> {
    const startDate = new Date();
    startDate.setDate(startDate.getDate() - days);
    const startDateStr = formatDateForWIQL(startDate);

    let wiql = `
      SELECT [System.Id], [System.Title], [System.WorkItemType],
             [System.State], [System.AssignedTo], [System.ChangedDate]
      FROM WorkItems
      WHERE [System.State] IN (${states.map(s => `'${s}'`).join(', ')})
      AND [System.ChangedDate] >= '${startDateStr}'
    `;

    if (project) {
      wiql += ` AND [System.TeamProject] = '${project}'`;
    }

    wiql += ' ORDER BY [System.ChangedDate] DESC';
    return await this.queryWorkItems(wiql, project);
  }

  /**
   * 按关键字搜索工作项（搜索标题）
   */
  async searchWorkItemsByKeyword(
    keyword: string,
    project?: string,
    workItemType?: string,
    top: number = 50
  ): Promise<WorkItem[]> {
    // 转义 WIQL 中的单引号
    const escapedKeyword = keyword.replace(/'/g, "''");

    let wiql = `
      SELECT [System.Id], [System.Title], [System.WorkItemType],
             [System.State], [System.AssignedTo], [System.ChangedDate]
      FROM WorkItems
      WHERE [System.Title] CONTAINS '${escapedKeyword}'
    `;

    if (project) {
      wiql += ` AND [System.TeamProject] = '${project}'`;
    }

    if (workItemType) {
      const escapedType = workItemType.replace(/'/g, "''");
      wiql += ` AND [System.WorkItemType] = '${escapedType}'`;
    }

    wiql += ' ORDER BY [System.ChangedDate] DESC';
    return await this.queryWorkItems(wiql, project);
  }

  /**
   * 获取项目 ID
   */
  getProjectId(projectName: string): string | undefined {
    return PROJECTS[projectName];
  }

  /**
   * 获取所有项目
   */
  getProjects(): Record<string, string> {
    return { ...PROJECTS };
  }

  /**
   * 检查项目是否存在
   */
  hasProject(projectName: string): boolean {
    return projectName in PROJECTS;
  }

  /**
   * 查找项目所属的集合
   */
  findCollectionForProject(projectName: string): string | undefined {
    return PROJECT_TO_COLLECTION[projectName];
  }
}

// 模块级客户端缓存（按 collection 名称缓存实例）
const clientCache = new Map<string, TFSClient>();

/**
 * 获取 TFSClient 实例（工厂函数，按集合缓存）
 */
export function getTFSClient(collectionName?: string): TFSClient {
  const config = loadConfigSync();
  const key = collectionName || config.defaultCollection || 'WINNING-6.0';

  let client = clientCache.get(key);
  if (!client) {
    client = new TFSClient(key, config);
    clientCache.set(key, client);
  }
  return client;
}

/**
 * 清除客户端缓存（配置变更时调用）
 */
export function clearClientCache(): void {
  clientCache.clear();
}

/**
 * 获取所有集合信息
 */
export function getCollections(): Record<string, { name: string; url: string; description: string }> {
  return { ...COLLECTIONS };
}

/**
 * 获取默认集合名称
 */
export async function getDefaultCollection(): Promise<string> {
  const config = await loadConfig();
  return config.defaultCollection || 'WINNING-6.0';
}

/**
 * 重新导出配置管理函数
 */
export {
  TFSConfig,
  loadConfig,
  loadConfigSync,
  saveConfig,
  requestConfigInteractively,
};
