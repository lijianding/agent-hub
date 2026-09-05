/**
 * 集合管理工具
 */

import { getCollections, loadConfig, clearClientCache } from '../utils/tfs-client.js';
import { loadConfigFromFile, saveConfig } from '../config/manager.js';

/**
 * 列出所有可用的 TFS 集合
 */
export async function listCollections(): Promise<any> {
  const collections = getCollections();
  const config = await loadConfig();
  const defaultCollection = config.defaultCollection;

  const result = Object.entries(collections).map(([name, info]) => ({
    name,
    url: info.url,
    description: info.description,
    isDefault: name === defaultCollection
  }));

  return {
    defaultCollection,
    collections: result
  };
}

/**
 * 设置默认 TFS 集合
 */
export async function setCollection(collectionName: string): Promise<any> {
  const collections = getCollections();

  if (!collections[collectionName]) {
    throw new Error(
      `集合不存在: ${collectionName}。可用集合: ${Object.keys(collections).join(', ')}`
    );
  }

  // 使用 saveConfig 的原子写入（不再手动读文件）
  const existingConfig = loadConfigFromFile();
  const config = {
    pat: existingConfig?.pat || '',
    serverUrl: existingConfig?.serverUrl || collections[collectionName].url,
    defaultCollection: collectionName,
  };

  saveConfig(config);

  // 清除客户端缓存，下次调用 getTFSClient 会使用新配置
  clearClientCache();

  return {
    success: true,
    message: `默认集合已设置为: ${collectionName}`,
    collection: collections[collectionName]
  };
}

/**
 * 获取当前默认集合信息
 */
export async function getCurrentCollection(): Promise<any> {
  const config = await loadConfig();
  const collections = getCollections();
  const currentCollection = collections[config.defaultCollection];

  return {
    name: config.defaultCollection,
    url: currentCollection?.url || config.serverUrl,
    description: currentCollection?.description || ''
  };
}
