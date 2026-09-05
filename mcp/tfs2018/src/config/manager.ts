/**
 * TFS 配置管理
 * 支持环境变量、配置文件、交互式输入
 */

import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import * as readline from 'readline';
import { DEFAULT_SERVER_URL } from './constants.js';

// 配置接口
export interface TFSConfig {
  pat: string;
  defaultCollection: string;
  serverUrl: string;
  lastUpdated?: string;
}

// 内存缓存
let _configCache: TFSConfig | null = null;

// 配置目录路径
function getGlobalConfigDir(): string {
  return path.join(os.homedir(), '.tfs');
}

// 配置文件路径
function getConfigPath(): string {
  return path.join(getGlobalConfigDir(), 'config.json');
}

/**
 * 保存配置到文件（原子写入：先写临时文件，再 rename）
 */
export function saveConfig(config: TFSConfig): void {
  const configDir = getGlobalConfigDir();

  if (!fs.existsSync(configDir)) {
    fs.mkdirSync(configDir, { recursive: true });
  }

  const configToSave = {
    ...config,
    lastUpdated: new Date().toISOString()
  };

  // 原子写入：先写临时文件，再 rename 覆盖
  const configPath = getConfigPath();
  const tmpPath = configPath + '.tmp';
  fs.writeFileSync(tmpPath, JSON.stringify(configToSave, null, 2), 'utf-8');

  try {
    fs.renameSync(tmpPath, configPath);
  } catch {
    // Windows 上跨盘 rename 可能失败，降级为直接写入
    fs.writeFileSync(configPath, JSON.stringify(configToSave, null, 2), 'utf-8');
  }

  // 设置文件权限为仅所有者可读写 (0o600)
  try {
    fs.chmodSync(configPath, 0o600);
  } catch {
    // Windows 下可能不支持，忽略错误
  }

  // 更新内存缓存
  _configCache = configToSave;
}

/**
 * 从文件加载配置（带内存缓存）
 */
export function loadConfigFromFile(): TFSConfig | null {
  if (_configCache) {
    return _configCache;
  }

  const configPath = getConfigPath();

  if (!fs.existsSync(configPath)) {
    return null;
  }

  try {
    const content = fs.readFileSync(configPath, 'utf-8');
    const config = JSON.parse(content);
    _configCache = {
      pat: config.pat || '',
      defaultCollection: config.defaultCollection || 'WINNING-6.0',
      serverUrl: config.serverUrl || DEFAULT_SERVER_URL,
      lastUpdated: config.lastUpdated
    };
    return _configCache;
  } catch (error) {
    console.error('读取配置文件失败:', error);
    return null;
  }
}

/**
 * 从环境变量加载配置
 * 支持两种配置方式：
 * 1. TFS_SERVER_URL (完整 URL，包含集合) + TFS_DEFAULT_COLLECTION
 * 2. TFS_URL (基础 URL) + TFS_COLLECTION 或 TFS_DEFAULT_COLLECTION
 */
export function loadConfigFromEnv(): TFSConfig | null {
  const pat = process.env.TFS_PAT;
  if (!pat) {
    return null;
  }

  // 获取集合名称（优先使用 TFS_COLLECTION，其次 TFS_DEFAULT_COLLECTION）
  const collection = process.env.TFS_COLLECTION || process.env.TFS_DEFAULT_COLLECTION || 'WINNING-6.0';

  // 计算 serverUrl：
  // 1. 如果设置了 TFS_SERVER_URL，直接使用（已包含集合）
  // 2. 否则使用 TFS_URL + 集合名称
  let serverUrl: string;
  if (process.env.TFS_SERVER_URL) {
    serverUrl = process.env.TFS_SERVER_URL;
  } else if (process.env.TFS_URL) {
    // TFS_URL 不含集合，需要拼接
    const baseUrl = process.env.TFS_URL.replace(/\/$/, ''); // 移除末尾斜杠
    serverUrl = `${baseUrl}/${collection}`;
  } else {
    serverUrl = DEFAULT_SERVER_URL;
  }

  return {
    pat,
    defaultCollection: collection,
    serverUrl
  };
}

/**
 * 交互式读取输入
 */
async function readFromStdin(prompt: string, isSecret: boolean = false): Promise<string> {
  return new Promise((resolve, reject) => {
    const rl = readline.createInterface({
      input: process.stdin,
      output: process.stdout
    });

    if (isSecret) {
      // 隐藏输入（在支持的环境中）
      process.stdout.write(prompt);
      process.stdin.setRawMode?.(true);
      process.stdin.resume();
      process.stdin.setEncoding('utf8');

      let input = '';
      process.stdin.on('data', (char: string) => {
        const c = char;
        switch (c) {
          case '\n':
          case '\r':
          case '\u0004': // Ctrl+D
            process.stdin.setRawMode?.(false);
            process.stdout.write('\n');
            resolve(input);
            break;
          case '\u0003': // Ctrl+C
            process.exit();
            break;
          case '\u007F': // Backspace
            if (input.length > 0) {
              input = input.slice(0, -1);
              process.stdout.clearLine(0);
              process.stdout.cursorTo(0);
              process.stdout.write(prompt + '*'.repeat(input.length));
            }
            break;
          default:
            input += c;
            process.stdout.write('*');
            break;
        }
      });
    } else {
      rl.question(prompt, (answer) => {
        rl.close();
        resolve(answer.trim());
      });
    }
  });
}

/**
 * 交互式请求配置
 */
export async function requestConfigInteractively(): Promise<TFSConfig> {
  console.error('\n========================================');
  console.error('TFS MCP 首次运行配置');
  console.error('========================================');
  console.error('');
  console.error('请输入 TFS 个人访问令牌 (PAT):');
  console.error('您可以在 TFS 中创建令牌: 用户设置 -> 安全 -> 个人访问令牌');
  console.error('');

  const pat = await readFromStdin('TFS PAT: ', true);

  if (!pat) {
    throw new Error('PAT 不能为空');
  }

  console.error('');
  console.error('请选择默认集合 (直接回车使用 WINNING-6.0):');
  console.error('  1. WINNING-6.0 (主集合)');
  console.error('  2. WN_TECH (技术平台)');
  console.error('  3. wn_his (HIS产品)');
  console.error('  4. WN_PH-Platform (公共卫生)');
  console.error('');

  const collectionChoice = await readFromStdin('选择 [1-4]: ');
  let defaultCollection = 'WINNING-6.0';

  switch (collectionChoice) {
    case '2':
      defaultCollection = 'WN_TECH';
      break;
    case '3':
      defaultCollection = 'wn_his';
      break;
    case '4':
      defaultCollection = 'WN_PH-Platform';
      break;
    default:
      defaultCollection = 'WINNING-6.0';
  }

  const config: TFSConfig = {
    pat,
    defaultCollection,
    serverUrl: DEFAULT_SERVER_URL
  };

  // 保存配置
  saveConfig(config);
  console.error('');
  console.error(`配置已保存到: ${getConfigPath()}`);
  console.error(`默认集合: ${defaultCollection}`);
  console.error('');

  return config;
}

/**
 * 加载配置（按优先级：环境变量 > 配置文件 > 交互输入）
 */
export async function loadConfig(): Promise<TFSConfig> {
  // 1. 优先检查环境变量
  const envConfig = loadConfigFromEnv();
  if (envConfig) {
    return envConfig;
  }

  // 2. 检查配置文件
  const fileConfig = loadConfigFromFile();
  if (fileConfig && fileConfig.pat) {
    return fileConfig;
  }

  // 3. 交互式获取
  return await requestConfigInteractively();
}

/**
 * 同步加载配置（用于不需要交互的场景）
 * 如果没有配置则抛出异常
 */
export function loadConfigSync(): TFSConfig {
  // 1. 优先检查环境变量
  const envConfig = loadConfigFromEnv();
  if (envConfig) {
    return envConfig;
  }

  // 2. 检查配置文件
  const fileConfig = loadConfigFromFile();
  if (fileConfig && fileConfig.pat) {
    return fileConfig;
  }

  // 3. 抛出异常
  throw new Error(
    'TFS 配置未找到。请设置环境变量 TFS_PAT 或运行交互式配置。\n' +
    '配置文件路径: ~/.tfs/config.json\n' +
    '配置格式: { "pat": "your-token", "defaultCollection": "WINNING-6.0" }'
  );
}

/**
 * 更新令牌
 */
export async function updateToken(newPat: string): Promise<TFSConfig> {
  const existingConfig = loadConfigFromFile() || {
    defaultCollection: 'WINNING-6.0',
    serverUrl: DEFAULT_SERVER_URL
  };

  const config: TFSConfig = {
    ...existingConfig,
    pat: newPat
  };

  saveConfig(config);
  console.error('令牌已更新');

  return config;
}

/**
 * 更新默认集合
 */
export function updateDefaultCollection(collection: string): TFSConfig {
  const existingConfig = loadConfigFromFile();

  if (!existingConfig) {
    throw new Error('配置文件不存在，请先配置令牌');
  }

  const config: TFSConfig = {
    ...existingConfig,
    defaultCollection: collection
  };

  saveConfig(config);
  return config;
}
