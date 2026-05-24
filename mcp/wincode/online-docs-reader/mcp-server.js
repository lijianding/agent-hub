#!/usr/bin/env node

/**
 * Online Docs Reader MCP Server (精简版)
 *
 * 支持金山文档和腾讯文档的导出下载
 *
 * 工具流程：
 * 1. parse_doc_url + check_chrome_status - 解析 URL 并检查环境
 * 2. check_login_status - 检查登录状态
 * 3. login_online_doc - 如未登录，引导用户登录
 * 4. download_online_doc - 下载文档到本地
 */

const readline = require('readline');
const WebSocket = require('ws');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const os = require('os');

// ============ 常量定义 ============

const CHROME_PORT = 9222;
const DEFAULT_TIMEOUT = 60000;

const PROVIDER_NAMES = {
  kdocs: '金山文档',
  qqdocs: '腾讯文档',
};

const LOGIN_URLS = {
  kdocs: 'https://www.kdocs.cn/',
  qqdocs: 'https://docs.qq.com/',
};

// 查找 Chrome 可执行文件
async function findChrome() {
  // macOS 使用 mdfind 查找
  if (process.platform === 'darwin') {
    try {
      const result = await new Promise((resolve) => {
        const proc = spawn(
          'mdfind',
          ['kMDItemKind==Application', 'kMDItemDisplayName==Google Chrome*'],
          {
            stdio: ['ignore', 'pipe', 'pipe'],
          }
        );
        let output = '';
        proc.stdout.on('data', (d) => (output += d));
        proc.on('close', () => resolve(output.trim()));
        proc.on('error', () => resolve(''));
      });

      if (result) {
        const apps = result.split('\n').filter((a) => a.includes('Google Chrome.app'));
        if (apps.length > 0) {
          return apps[0] + '/Contents/MacOS/Google Chrome';
        }
      }
    } catch {}

    // 备用：默认路径
    const defaultPaths = [
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
      '/Applications/Chromium.app/Contents/MacOS/Chromium',
    ];
    for (const p of defaultPaths) {
      if (fs.existsSync(p)) return p;
    }
  }

  // Windows 使用 where 命令查找
  if (process.platform === 'win32') {
    try {
      const result = await new Promise((resolve) => {
        const proc = spawn('where', ['chrome'], {
          stdio: ['ignore', 'pipe', 'pipe'],
        });
        let output = '';
        proc.stdout.on('data', (d) => (output += d));
        proc.on('close', () => resolve(output.trim()));
        proc.on('error', () => resolve(''));
      });

      if (result && fs.existsSync(result)) {
        return result;
      }
    } catch {}

    // 备用：常见路径
    const defaultPaths = [
      path.join(process.env.LOCALAPPDATA || '', 'Google\\Chrome\\Application\\chrome.exe'),
      path.join(process.env.PROGRAMFILES || '', 'Google\\Chrome\\Application\\chrome.exe'),
      path.join(process.env['PROGRAMFILES(X86)'] || '', 'Google\\Chrome\\Application\\chrome.exe'),
    ];
    for (const p of defaultPaths) {
      if (p && fs.existsSync(p)) return p;
    }
  }

  // Linux 使用 which 命令查找
  if (process.platform === 'linux') {
    const commands = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'];
    for (const cmd of commands) {
      try {
        const result = await new Promise((resolve) => {
          const proc = spawn('which', [cmd], {
            stdio: ['ignore', 'pipe', 'pipe'],
          });
          let output = '';
          proc.stdout.on('data', (d) => (output += d));
          proc.on('close', () => resolve(output.trim()));
          proc.on('error', () => resolve(''));
        });

        if (result && fs.existsSync(result)) {
          return result;
        }
      } catch {}
    }
  }

  return null;
}

const DOWNLOADS_DIR = path.join(os.homedir(), 'Downloads');
const AUTH_DIR = path.join(os.homedir(), '.wincode', 'chrome-auth');

const LOG_PREFIX = '[Online Docs]';
const LOG_FILE = path.join(os.homedir(), '.wincode', 'online-docs-mcp.log');
const MAX_LOG_SIZE = 5 * 1024 * 1024; // 5MB
const MAX_LOG_FILES = 3;
let logWriteCount = 0;

const log = (msg, ...args) => {
  const timestamp = new Date().toISOString();
  const fullMsg = `${timestamp} ${LOG_PREFIX} ${msg} ${args.map((a) => (typeof a === 'object' ? JSON.stringify(a) : a)).join(' ')}`;
  console.error(fullMsg);
  // 同时写入文件
  try {
    if (!fs.existsSync(path.dirname(LOG_FILE))) {
      fs.mkdirSync(path.dirname(LOG_FILE), { recursive: true });
    }
    fs.appendFileSync(LOG_FILE, fullMsg + '\n');
    // 每 100 次写入检查一次大小
    if (++logWriteCount % 100 === 0 && fs.existsSync(LOG_FILE)) {
      const stat = fs.statSync(LOG_FILE);
      if (stat.size > MAX_LOG_SIZE) {
        for (let i = MAX_LOG_FILES - 1; i >= 1; i--) {
          const oldFile = LOG_FILE + '.' + i;
          if (fs.existsSync(oldFile)) {
            if (i === MAX_LOG_FILES - 1) fs.unlinkSync(oldFile);
            else fs.renameSync(oldFile, LOG_FILE + '.' + (i + 1));
          }
        }
        fs.renameSync(LOG_FILE, LOG_FILE + '.1');
      }
    }
  } catch {}
};

// ============ 辅助函数 ============

// JSON-RPC 响应
const createResponse = (id, result) => JSON.stringify({ jsonrpc: '2.0', id, result });
const createError = (id, code, message) =>
  JSON.stringify({ jsonrpc: '2.0', id, error: { code, message } });

// 获取 Chrome 路径（同步版本，用于备用）
function getChromePath() {
  log(`检查 Chrome 路径，平台: ${process.platform}`);

  if (process.platform === 'darwin') {
    const paths = [
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
      '/Applications/Chromium.app/Contents/MacOS/Chromium',
    ];
    for (const p of paths) {
      if (fs.existsSync(p)) {
        log(`找到 Chrome: ${p}`);
        return p;
      }
    }
  }

  if (process.platform === 'win32') {
    const paths = [
      path.join(process.env.LOCALAPPDATA || '', 'Google\\Chrome\\Application\\chrome.exe'),
      path.join(process.env.PROGRAMFILES || '', 'Google\\Chrome\\Application\\chrome.exe'),
      path.join(process.env['PROGRAMFILES(X86)'] || '', 'Google\\Chrome\\Application\\chrome.exe'),
    ];
    for (const p of paths) {
      if (p && fs.existsSync(p)) {
        log(`找到 Chrome: ${p}`);
        return p;
      }
    }
  }

  if (process.platform === 'linux') {
    const paths = [
      '/usr/bin/google-chrome',
      '/usr/bin/google-chrome-stable',
      '/usr/bin/chromium',
      '/usr/bin/chromium-browser',
    ];
    for (const p of paths) {
      if (fs.existsSync(p)) {
        log(`找到 Chrome: ${p}`);
        return p;
      }
    }
  }

  log('未找到 Chrome');
  return null;
}

// 解析文档链接
function parseDocLink(url) {
  const urlStr = url.toString();
  let provider = 'unknown';
  let docType = 'unknown';
  let docId = '';

  if (urlStr.includes('kdocs.cn')) {
    provider = 'kdocs';
    const match = urlStr.match(/\/([a-zA-Z0-9]+)(?:[/?#]|$)/);
    docId = match ? match[1] : '';
    if (urlStr.includes('/sheet/') || urlStr.includes('DTkpE')) {
      docType = 'spreadsheet';
    } else if (urlStr.includes('/show/') || urlStr.includes('/p/')) {
      docType = 'presentation';
    } else {
      docType = 'document';
    }
  } else if (urlStr.includes('docs.qq.com')) {
    provider = 'qqdocs';
    const match = urlStr.match(/\/([a-zA-Z0-9]+)(?:[/?#]|$)/);
    docId = match ? match[1] : '';
    if (urlStr.includes('/sheet/') || urlStr.includes('sheet')) {
      docType = 'spreadsheet';
    } else if (urlStr.includes('/slide/') || urlStr.includes('/p/')) {
      docType = 'presentation';
    } else {
      docType = 'document';
    }
  }

  return { url: urlStr, provider, docType, docId, isPublic: true };
}

// 获取最佳导出格式
function getBestFormat(docType, requestedFormat) {
  if (requestedFormat && requestedFormat !== 'auto') return requestedFormat;
  if (docType === 'spreadsheet') return 'xlsx';
  if (docType === 'document') return 'docx';
  if (docType === 'presentation') return 'pptx';
  return 'pdf';
}

// Auth 状态管理
function getAuthFilePath(provider) {
  return path.join(AUTH_DIR, `${provider}-auth.json`);
}

function saveAuthState(provider, cookies) {
  try {
    if (!fs.existsSync(AUTH_DIR)) {
      fs.mkdirSync(AUTH_DIR, { recursive: true });
    }
    fs.writeFileSync(getAuthFilePath(provider), JSON.stringify({ cookies }, null, 2));
    log(`登录状态已保存: ${provider}`);
  } catch (e) {
    log(`保存登录状态失败: ${e.message}`);
  }
}

function loadAuthState(provider) {
  try {
    const file = getAuthFilePath(provider);
    if (fs.existsSync(file)) {
      const data = JSON.parse(fs.readFileSync(file, 'utf8'));
      return { cookies: data.cookies || [], localStorage: data.localStorage || {} };
    }
  } catch (e) {
    log(`加载登录状态失败: ${e.message}`);
  }
  return { cookies: [], localStorage: {} };
}

function hasAuthCredentials(provider) {
  const auth = loadAuthState(provider);
  return auth.cookies.length > 0;
}

// ============ Chrome 管理 ============

let chromeProcess = null;

// 调试模式 Chrome 的用户数据目录
const CHROME_DEBUG_PROFILE = path.join(os.homedir(), '.wincode', 'chrome-debug-profile');

async function ensureChromeAvailable() {
  try {
    const response = await fetch(`http://localhost:${CHROME_PORT}/json/version`, {
      signal: AbortSignal.timeout(2000),
    });
    if (response.ok) {
      log('Chrome 调试实例已在运行');
      return true;
    }
  } catch {}

  // 查找 Chrome
  let chromePath = await findChrome();
  if (!chromePath) {
    chromePath = getChromePath();
  }

  if (!chromePath) {
    log('未找到 Chrome 浏览器');
    return false;
  }

  log(`启动 Chrome 调试实例: ${chromePath}`);

  // 使用独立的用户数据目录，这样可以在用户正常使用 Chrome 的同时运行调试实例
  chromeProcess = spawn(
    chromePath,
    [
      `--remote-debugging-port=${CHROME_PORT}`,
      `--user-data-dir=${CHROME_DEBUG_PROFILE}`,
      '--no-first-run',
      '--no-default-browser-check',
      '--disable-extensions',
      '--disable-plugins',
      '--disable-translate',
      '--new-window',
      'about:blank',
    ],
    {
      detached: true,
      stdio: 'ignore',
    }
  );
  chromeProcess.unref();

  // 等待 Chrome 启动
  log('等待 Chrome 启动...');
  for (let i = 0; i < 30; i++) {
    await new Promise((r) => setTimeout(r, 500));
    try {
      const resp = await fetch(`http://localhost:${CHROME_PORT}/json/version`, {
        signal: AbortSignal.timeout(1000),
      });
      if (resp.ok) {
        log('Chrome 调试实例已启动');
        return true;
      }
    } catch {}
    log(`等待中... (${i + 1}/30)`);
  }

  log('Chrome 启动超时');
  return false;
}

// 创建 CDP 连接
async function createCDPConnection() {
  log('创建 CDP 连接...');

  // 先获取现有的标签页
  let targets = [];
  try {
    const response = await fetch(`http://localhost:${CHROME_PORT}/json/list`);
    targets = await response.json();
    log(`找到 ${targets.length} 个标签页`);
  } catch (e) {
    log(`获取标签页列表失败: ${e.message}`);
  }

  // 找一个可用的页面标签页（不是 service worker 或 worker）
  let target = targets.find((t) => t.type === 'page' && t.webSocketDebuggerUrl);

  if (!target) {
    // 没有可用的标签页，创建新的
    log('创建新标签页...');
    try {
      const response = await fetch(`http://localhost:${CHROME_PORT}/json/new?about:blank`, {
        method: 'PUT', // Chrome 要求使用 PUT 方法创建新标签页
      });
      target = await response.json();
    } catch (e) {
      throw new Error(`创建标签页失败: ${e.message}`);
    }
  }

  if (!target || !target.webSocketDebuggerUrl) {
    throw new Error('无法获取 Chrome 调试地址，请确保 Chrome 以调试模式运行');
  }

  log(`连接到标签页: ${target.url || 'about:blank'}`);

  const ws = new WebSocket(target.webSocketDebuggerUrl);

  await new Promise((resolve, reject) => {
    const timeout = setTimeout(() => reject(new Error('WebSocket 连接超时')), 10000);
    ws.once('open', () => {
      clearTimeout(timeout);
      resolve();
    });
    ws.once('error', (e) => {
      clearTimeout(timeout);
      reject(new Error(`WebSocket 错误: ${e.message || '未知错误'}`));
    });
  });

  log('WebSocket 连接成功');

  let requestId = 0;
  const sendCommand = (method, params = {}) => {
    return new Promise((resolve, reject) => {
      const id = ++requestId;
      const timeout = setTimeout(() => reject(new Error(`CDP 命令超时: ${method}`)), 30000);

      const handler = (data) => {
        try {
          const resp = JSON.parse(data.toString());
          if (resp.id === id) {
            clearTimeout(timeout);
            ws.off('message', handler);
            if (resp.error) reject(new Error(resp.error.message));
            else resolve(resp.result);
          }
        } catch {}
      };

      ws.on('message', handler);
      ws.send(JSON.stringify({ id, method, params }));
    });
  };

  // 激活窗口并带到前台
  try {
    await sendCommand('Page.bringToFront');
  } catch {}

  return { ws, targetId: target.id, sendCommand };
}

// 清理连接
async function cleanupConnection(ws, targetId) {
  if (ws) {
    try {
      ws.close();
    } catch {}
  }
}

// ============ 核心操作 ============

// 注入登录状态
async function injectAuthState(sendCommand, provider) {
  const auth = loadAuthState(provider);
  if (auth.cookies.length === 0) return false;

  log(`注入登录状态: ${auth.cookies.length} 个 cookies`);
  let successCount = 0;
  let failCount = 0;

  try {
    // 方法1: 使用 Network.setCookie (CDP)
    await sendCommand('Network.enable');

    for (const cookie of auth.cookies) {
      try {
        // 修正 domain 格式：移除多余的 www 前缀
        let domain = cookie.domain || '';
        if (domain.startsWith('.www.')) {
          domain = domain.substring(4);
        } else if (domain.startsWith('www.')) {
          domain = domain.substring(4);
        }

        const cookieParams = {
          name: cookie.name,
          value: cookie.value,
          domain: domain,
          path: '/',
          secure: cookie.secure || false,
          httpOnly: cookie.httpOnly || false,
          sameSite: cookie.sameSite || 'Lax',
        };

        if (cookie.expires && cookie.expires > 0 && cookie.expires !== -1) {
          cookieParams.expires = cookie.expires;
        }

        const result = await sendCommand('Network.setCookie', cookieParams);
        if (result && result.success !== false) {
          successCount++;
        } else {
          failCount++;
          log(`CDP cookie 失败: ${cookie.name}`);
        }
      } catch (e) {
        failCount++;
      }
    }

    log(`CDP cookies 注入: 成功 ${successCount}, 失败 ${failCount}`);

    // 方法2: 同时使用 JavaScript 设置 cookies（作为备份）
    // 这可以确保 cookies 在当前页面上下文中可用
    const jsCookies = auth.cookies
      .filter((c) => !c.httpOnly) // httpOnly cookies 不能通过 JS 设置
      .map((c) => {
        let expiresStr = '';
        if (c.expires && c.expires > 0) {
          expiresStr = `;expires=${new Date(c.expires * 1000).toUTCString()}`;
        }
        const secureStr = c.secure ? ';secure' : '';
        return `document.cookie="${c.name}=${encodeURIComponent(c.value)};path=/${expiresStr};samesite=lax${secureStr}"`;
      });

    if (jsCookies.length > 0) {
      try {
        await sendCommand('Runtime.evaluate', {
          expression: jsCookies.join(';'),
        });
        log(`JS cookies 设置: ${jsCookies.length} 个`);
      } catch (e) {
        log(`JS cookies 设置失败: ${e.message}`);
      }
    }

    return successCount > 0;
  } catch (e) {
    log(`注入登录状态失败: ${e.message}`);
    return false;
  }
}

// 等待页面加载
async function waitForPageLoad(ws, timeout = 10000) {
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(), timeout);
    const handler = (data) => {
      try {
        const msg = JSON.parse(data.toString());
        if (msg.method === 'Page.loadEventFired') {
          clearTimeout(timer);
          ws.off('message', handler);
          resolve();
        }
      } catch {}
    };
    ws.on('message', handler);
  });
}

// 导航到页面
async function navigateTo(sendCommand, ws, url, timeout = 15000) {
  log(`导航到: ${url}`);
  await sendCommand('Page.enable');
  await sendCommand('Page.navigate', { url });
  await waitForPageLoad(ws, timeout);
  await new Promise((r) => setTimeout(r, 2000)); // 额外等待 JS 执行
}

// 点击元素
async function clickElement(sendCommand, selectors, description = '元素') {
  const selectorList = Array.isArray(selectors) ? selectors : [selectors];

  for (const selector of selectorList) {
    const result = await sendCommand('Runtime.evaluate', {
      expression: `
        (function() {
          const els = document.querySelectorAll('${selector}');
          for (const el of els) {
            if (el.offsetParent !== null) {
              el.click();
              return { clicked: true, text: el.textContent?.substring(0, 50) };
            }
          }
          return { clicked: false };
        })()
      `,
      returnByValue: true,
    });

    if (result?.result?.value?.clicked) {
      log(`点击 ${description}: ${selector}`);
      await new Promise((r) => setTimeout(r, 500));
      return true;
    }
  }

  return false;
}

// 检查登录状态
async function checkLoginStatusInBrowser(sendCommand, provider) {
  const result = await sendCommand('Runtime.evaluate', {
    expression: `
      (function() {
        const url = window.location.href;
        const title = document.title || '';

        // 检查是否在登录页面
        if (url.includes('account.wps.cn') || url.includes('account.kdocs.cn') ||
            url.includes('passport') || title.includes('登录')) {
          return { isLoggedIn: false, onLoginPage: true };
        }

        // 检查用户头像或用户名元素
        const userSelectors = [
          '.user-avatar', '.user-info', '[class*="user-name"]',
          '[class*="username"]', '.header-user', '.user-head'
        ];

        for (const sel of userSelectors) {
          if (document.querySelector(sel)) {
            return { isLoggedIn: true };
          }
        }

        // 检查登录按钮是否不存在
        const loginBtns = document.querySelectorAll('[class*="login"], [class*="登录"]');
        let hasLoginBtn = false;
        for (const btn of loginBtns) {
          if (btn.textContent?.includes('登录') || btn.className?.includes('login')) {
            hasLoginBtn = true;
            break;
          }
        }

        return { isLoggedIn: !hasLoginBtn };
      })()
    `,
    returnByValue: true,
  });

  return result?.result?.value || { isLoggedIn: false };
}

// 触发导出并等待下载
async function triggerExportAndWait(link, sendCommand, ws, timeout = 60000) {
  const format = getBestFormat(link.docType, 'auto');
  log(`准备导出文档, 格式: ${format}`);

  await sendCommand('Page.enable');

  // 设置下载行为
  await sendCommand('Browser.setDownloadBehavior', {
    behavior: 'allow',
    downloadPath: DOWNLOADS_DIR,
  });

  // 获取下载前的文件列表
  const filesBefore = fs
    .readdirSync(DOWNLOADS_DIR)
    .filter((f) => !f.startsWith('.'))
    .map((f) => ({ name: f, time: fs.statSync(path.join(DOWNLOADS_DIR, f)).mtimeMs }));

  // 金山文档的导出流程
  if (link.provider === 'kdocs') {
    // 尝试直接点击导出按钮
    const exportClicked = await clickElement(
      sendCommand,
      [
        '[class*="export"]',
        '[title*="导出"]',
        '[aria-label*="导出"]',
        '[data-key="export"]',
        '.export-btn',
      ],
      '导出按钮'
    );

    if (!exportClicked) {
      // 尝试菜单方式
      await clickElement(
        sendCommand,
        [
          '[class*="menu-btn"]',
          '[class*="more-btn"]',
          '[aria-label="菜单"]',
          '.app-header-more-btn',
          '[title="更多"]',
        ],
        '菜单按钮'
      );

      await new Promise((r) => setTimeout(r, 500));

      // 点击导出或下载
      await clickElement(
        sendCommand,
        [
          '[class*="export"]',
          '[class*="download"]',
          '[title*="导出"]',
          '[title*="下载"]',
          '[data-key="export"]',
        ],
        '导出选项'
      );
    }

    // 如果有格式选择，点击对应格式
    await new Promise((r) => setTimeout(r, 500));
    await clickElement(
      sendCommand,
      [
        `[data-format="${format}"]`,
        `[title*="${format.toUpperCase()}"]`,
        `[class*="${format}"]`,
        '.export-xlsx',
        '.export-docx',
      ],
      `格式选项 (${format})`
    );
  }

  // 腾讯文档的导出流程
  if (link.provider === 'qqdocs') {
    // 点击更多菜单
    await clickElement(
      sendCommand,
      ['[class*="more"]', '[aria-label="更多"]', '.header-more', '.toolbar-more', '[title="更多"]'],
      '更多菜单'
    );

    await new Promise((r) => setTimeout(r, 500));

    // 点击导出
    await clickElement(
      sendCommand,
      ['[class*="export"]', '[title*="导出"]', '[class*="download"]', '[title*="下载"]'],
      '导出选项'
    );

    // 选择格式
    await new Promise((r) => setTimeout(r, 500));
    await clickElement(
      sendCommand,
      [
        `[data-type="${format}"]`,
        `[title*="${format.toUpperCase()}"]`,
        `[class*="${format}"]`,
        '.export-item',
      ],
      `格式选项 (${format})`
    );
  }

  // 等待下载完成
  log('等待下载完成...');
  const startTime = Date.now();
  const pollInterval = 500;

  while (Date.now() - startTime < timeout) {
    await new Promise((r) => setTimeout(r, pollInterval));

    const filesAfter = fs
      .readdirSync(DOWNLOADS_DIR)
      .filter((f) => !f.startsWith('.') && !f.endsWith('.crdownload') && !f.endsWith('.tmp'))
      .map((f) => {
        const filePath = path.join(DOWNLOADS_DIR, f);
        const stat = fs.statSync(filePath);
        return { name: f, time: stat.mtimeMs, size: stat.size };
      });

    // 找新文件
    const newFiles = filesAfter.filter((f) => {
      const isNew = f.time > startTime - 5000;
      const hasContent = f.size > 0;
      const isExpectedFormat =
        f.name.endsWith(format) ||
        f.name.endsWith('.xlsx') ||
        f.name.endsWith('.docx') ||
        f.name.endsWith('.pdf') ||
        f.name.endsWith('.pptx');
      return isNew && hasContent && isExpectedFormat;
    });

    if (newFiles.length > 0) {
      const downloadedFile = newFiles.sort((a, b) => b.time - a.time)[0];
      log(`下载完成: ${downloadedFile.name}`);
      return {
        success: true,
        filePath: path.join(DOWNLOADS_DIR, downloadedFile.name),
        fileName: downloadedFile.name,
        format,
      };
    }
  }

  return { success: false, error: '下载超时' };
}

// 保存登录状态
async function saveCookiesFromBrowser(sendCommand, provider) {
  try {
    const result = await sendCommand('Network.getAllCookies');
    if (result?.cookies) {
      const domains =
        provider === 'kdocs'
          ? ['.kdocs.cn', 'kdocs.cn', '.wps.cn', 'wps.com']
          : ['.qq.com', 'docs.qq.com'];

      const filteredCookies = result.cookies
        .filter((cookie) => domains.some((d) => cookie.domain.includes(d)))
        .map((cookie) => {
          // 修正 domain 格式
          let domain = cookie.domain || '';
          if (domain.startsWith('.www.')) {
            domain = domain.substring(4);
          } else if (domain.startsWith('www.')) {
            domain = domain.substring(4);
          }
          return {
            ...cookie,
            domain,
            path: '/', // 重置 path 为根路径，确保对所有页面有效
          };
        });

      if (filteredCookies.length > 0) {
        saveAuthState(provider, filteredCookies);
        return true;
      }
    }
  } catch (e) {
    log(`保存 cookies 失败: ${e.message}`);
  }
  return false;
}

// ============ 工具实现 ============

async function handleParseDocUrl(args) {
  if (!args.url) {
    return { content: [{ type: 'text', text: '错误：缺少 url 参数' }], isError: true };
  }

  const info = parseDocLink(args.url);
  const providerName = PROVIDER_NAMES[info.provider] || '未知来源';

  return {
    content: [
      {
        type: 'text',
        text: `✅ 步骤1a完成: URL 解析成功

📋 文档信息:
   - 来源: ${providerName}
   - 类型: ${info.docType}
   - 文档 ID: ${info.docId}

下一步: 执行步骤1b check_chrome_status 检查 Chrome`,
      },
    ],
  };
}

async function handleCheckChromeStatus() {
  log('步骤1b: 检查 Chrome 状态...');
  const available = await ensureChromeAvailable();

  if (available) {
    return {
      content: [{ type: 'text', text: '✅ 步骤1b完成: Chrome 可用' }],
    };
  } else {
    return {
      content: [{ type: 'text', text: '❌ Chrome 不可用，请安装 Chrome 浏览器' }],
      isError: true,
    };
  }
}

async function handleCheckLoginStatus(args) {
  const provider = args.provider || 'kdocs';
  const providerName = PROVIDER_NAMES[provider] || '未知来源';

  log(`步骤2: 检查 ${providerName} 登录状态...`);

  // 先检查本地保存的凭证
  const hasCredentials = hasAuthCredentials(provider);

  if (!hasCredentials) {
    return {
      content: [
        {
          type: 'text',
          text: `⚠️ 步骤2: ${providerName} 未找到登录凭证

下一步: 执行步骤3 login_online_doc 进行登录`,
        },
      ],
    };
  }

  // 有本地凭证，需要打开浏览器实际验证
  log(`发现本地凭证，打开浏览器验证...`);

  let connection = null;
  try {
    const chromeOk = await ensureChromeAvailable();
    if (!chromeOk) {
      return { content: [{ type: 'text', text: '❌ Chrome 不可用' }], isError: true };
    }

    connection = await createCDPConnection();
    const { ws, sendCommand } = connection;

    // 先启用 Network
    log('启用 Network...');
    await sendCommand('Network.enable');

    // 注入登录状态
    log('注入 cookies...');
    const auth = loadAuthState(provider);
    for (const cookie of auth.cookies) {
      try {
        await sendCommand('Network.setCookie', cookie);
      } catch (e) {
        log(`设置 cookie 失败: ${e.message}`);
      }
    }

    // 导航到文档平台首页
    const url = LOGIN_URLS[provider];
    log(`导航到: ${url}`);
    await sendCommand('Page.enable');
    await sendCommand('Page.navigate', { url });
    await waitForPageLoad(ws, 15000);
    await new Promise((r) => setTimeout(r, 2000));

    // 检查实际登录状态
    log('检查登录状态...');
    const status = await checkLoginStatusInBrowser(sendCommand, provider);
    log(`登录状态: ${status.isLoggedIn ? '已登录' : '未登录'}`);

    await cleanupConnection(ws);

    if (status.isLoggedIn) {
      return {
        content: [
          {
            type: 'text',
            text: `✅ 步骤2完成: ${providerName} 已登录

下一步: 执行步骤4 download_online_doc 下载文档`,
          },
        ],
      };
    } else {
      // 登录已过期，清除本地凭证
      log('登录已过期，清除本地凭证');
      try {
        fs.unlinkSync(getAuthFilePath(provider));
      } catch {}

      return {
        content: [
          {
            type: 'text',
            text: `⚠️ 步骤2: ${providerName} 登录已过期

下一步: 执行步骤3 login_online_doc 重新登录`,
          },
        ],
      };
    }
  } catch (error) {
    if (connection?.ws) await cleanupConnection(connection.ws);
    return {
      content: [{ type: 'text', text: `❌ 检查登录状态失败: ${error.message}` }],
      isError: true,
    };
  }
}

async function handleLoginOnlineDoc(args) {
  const provider = args.provider || 'kdocs';
  const timeout = args.timeout || 120000;
  const providerName = PROVIDER_NAMES[provider] || '未知来源';
  const loginUrl = LOGIN_URLS[provider];

  if (!loginUrl) {
    return {
      content: [{ type: 'text', text: `错误：不支持的提供商: ${provider}` }],
      isError: true,
    };
  }

  log(`步骤3: 登录 ${providerName}...`);

  let connection = null;
  try {
    const chromeOk = await ensureChromeAvailable();
    if (!chromeOk) {
      return { content: [{ type: 'text', text: '❌ Chrome 不可用' }], isError: true };
    }

    connection = await createCDPConnection();
    const { ws, sendCommand } = connection;

    // 导航到登录页
    await navigateTo(sendCommand, ws, loginUrl);

    // 尝试点击登录按钮
    await clickElement(
      sendCommand,
      [
        '[class*="login"]',
        '[class*="登录"]',
        '[aria-label*="登录"]',
        '.header-login',
        '.unlogin-button',
      ],
      '登录按钮'
    );

    log(`请在浏览器中完成 ${providerName} 登录...`);

    // 等待用户登录
    const startTime = Date.now();
    while (Date.now() - startTime < timeout) {
      await new Promise((r) => setTimeout(r, 2000));

      const status = await checkLoginStatusInBrowser(sendCommand, provider);
      if (status.isLoggedIn) {
        // 保存登录状态
        await saveCookiesFromBrowser(sendCommand, provider);

        await cleanupConnection(ws);

        return {
          content: [
            {
              type: 'text',
              text: `✅ 步骤3完成: ${providerName} 登录成功！

下一步: 执行步骤4 download_online_doc 下载文档`,
            },
          ],
        };
      }
    }

    await cleanupConnection(ws);
    return { content: [{ type: 'text', text: '❌ 登录超时' }], isError: true };
  } catch (error) {
    if (connection?.ws) await cleanupConnection(connection.ws);
    return { content: [{ type: 'text', text: `❌ 登录失败: ${error.message}` }], isError: true };
  }
}

async function handleDownloadOnlineDoc(args) {
  if (!args.url) {
    return { content: [{ type: 'text', text: '错误：缺少 url 参数' }], isError: true };
  }

  log('步骤4: 开始下载文档...');

  const link = parseDocLink(args.url);
  if (link.provider === 'unknown') {
    return { content: [{ type: 'text', text: '❌ 错误：不支持的文档类型' }], isError: true };
  }

  const providerName = PROVIDER_NAMES[link.provider];

  // 检查登录凭证
  if (!hasAuthCredentials(link.provider)) {
    return {
      content: [
        {
          type: 'text',
          text: `⚠️ 步骤4中断: 未找到 ${providerName} 的登录凭证

请先执行步骤3 login_online_doc 进行登录`,
        },
      ],
      isError: true,
    };
  }

  let connection = null;
  try {
    const chromeOk = await ensureChromeAvailable();
    if (!chromeOk) {
      return { content: [{ type: 'text', text: '❌ Chrome 不可用' }], isError: true };
    }

    connection = await createCDPConnection();
    const { ws, sendCommand } = connection;

    // 启用 Network 以便后续注入 cookies
    await sendCommand('Network.enable');

    // 直接导航到目标文档页面
    log(`导航到文档: ${args.url}`);
    await navigateTo(sendCommand, ws, args.url, 20000);

    // 检查登录状态
    let loginStatus = await checkLoginStatusInBrowser(sendCommand, link.provider);

    if (!loginStatus.isLoggedIn) {
      // 未登录，尝试注入 cookies 并刷新
      log('检测到未登录，尝试注入 cookies...');
      const injected = await injectAuthState(sendCommand, link.provider);

      if (injected) {
        // 刷新页面使 cookies 生效
        log('刷新页面使 cookies 生效...');
        await sendCommand('Page.reload');
        await waitForPageLoad(ws, 15000);
        await new Promise((r) => setTimeout(r, 2000));

        // 再次检查登录状态
        loginStatus = await checkLoginStatusInBrowser(sendCommand, link.provider);
      }
    }

    if (!loginStatus.isLoggedIn) {
      await cleanupConnection(ws);
      return {
        content: [
          {
            type: 'text',
            text: `⚠️ 步骤4中断: 登录已过期或 cookies 无效

请重新执行步骤3 login_online_doc 进行登录`,
          },
        ],
        isError: true,
      };
    }

    // 获取文档标题
    const titleResult = await sendCommand('Runtime.evaluate', {
      expression: `document.title || '未命名文档'`,
      returnByValue: true,
    });
    const title = titleResult?.result?.value || '未命名文档';

    // 触发导出并等待下载
    const downloadResult = await triggerExportAndWait(
      link,
      sendCommand,
      ws,
      args.timeout || DEFAULT_TIMEOUT
    );

    await cleanupConnection(ws);

    if (downloadResult.success) {
      log(`文档下载成功: ${downloadResult.filePath}`);
      return {
        content: [
          {
            type: 'text',
            text: `✅ 步骤4完成: 文档下载成功！

📄 文档信息：
   - 标题: ${title}
   - 来源: ${providerName}
   - 类型: ${link.docType}
   - 格式: ${downloadResult.format}

📁 本地文件: ${downloadResult.filePath}

⚠️ 重要: 下载已完成，请勿再次调用 download_online_doc！

💡 下一步: 使用 Read 工具读取本地文件进行分析。`,
          },
        ],
      };
    } else {
      return {
        content: [{ type: 'text', text: `❌ 步骤4失败: ${downloadResult.error}` }],
        isError: true,
      };
    }
  } catch (error) {
    if (connection?.ws) await cleanupConnection(connection.ws);
    return { content: [{ type: 'text', text: `❌ 下载失败: ${error.message}` }], isError: true };
  }
}

// ============ 工具定义 ============

const tools = [
  {
    name: 'parse_doc_url',
    description: `【金山文档/腾讯文档专用 - 步骤1a】解析在线文档链接。

⚠️ 重要：当用户提到 kdocs.cn（金山文档）或 docs.qq.com（腾讯文档）链接时，
必须使用此工具链，不要使用 webfetch 或其他通用工具！

标准流程：
1. parse_doc_url - 解析链接
2. check_chrome_status - 检查 Chrome
3. check_login_status - 检查登录
4. login_online_doc - 如未登录则登录
5. download_online_doc - 下载文档
6. 使用 Read 工具读取本地文件分析`,
    inputSchema: {
      type: 'object',
      properties: {
        url: { type: 'string', description: '在线文档链接（kdocs.cn 或 docs.qq.com）' },
      },
      required: ['url'],
    },
  },
  {
    name: 'check_chrome_status',
    description: '【步骤1b】检查 Chrome 是否可用，如不可用会尝试自动启动调试实例',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'check_login_status',
    description: '【步骤2】检查金山文档/腾讯文档的登录状态，返回是否已登录',
    inputSchema: {
      type: 'object',
      properties: {
        provider: {
          type: 'string',
          description: '平台：kdocs=金山文档，qqdocs=腾讯文档',
          default: 'kdocs',
          enum: ['kdocs', 'qqdocs'],
        },
      },
    },
  },
  {
    name: 'login_online_doc',
    description: '【步骤3】登录在线文档平台，会打开浏览器窗口让用户扫码登录',
    inputSchema: {
      type: 'object',
      properties: {
        provider: {
          type: 'string',
          description: '平台：kdocs=金山文档，qqdocs=腾讯文档',
          default: 'kdocs',
          enum: ['kdocs', 'qqdocs'],
        },
        timeout: { type: 'number', description: '等待登录超时时间（毫秒）', default: 120000 },
      },
    },
  },
  {
    name: 'download_online_doc',
    description: `【步骤4】下载在线文档到本地 Downloads 目录。

前置条件：必须先执行 check_login_status 确认已登录。
下载完成后会返回本地文件路径，然后使用 Read 工具读取分析。`,
    inputSchema: {
      type: 'object',
      properties: {
        url: { type: 'string', description: '在线文档链接' },
        timeout: { type: 'number', description: '超时时间（毫秒）', default: 60000 },
      },
      required: ['url'],
    },
  },
];

// 工具处理器映射
const toolHandlers = {
  parse_doc_url: handleParseDocUrl,
  check_chrome_status: handleCheckChromeStatus,
  check_login_status: handleCheckLoginStatus,
  login_online_doc: handleLoginOnlineDoc,
  download_online_doc: handleDownloadOnlineDoc,
};

// ============ MCP 服务器 ============

async function handleRequest(request) {
  const { id, method, params } = request;

  switch (method) {
    case 'initialize':
      return createResponse(id, {
        protocolVersion: '2024-11-05',
        capabilities: { tools: {} },
        serverInfo: { name: 'online-docs-reader', version: '2.0.0' },
      });

    case 'tools/list':
      return createResponse(id, { tools });

    case 'tools/call':
      const handler = toolHandlers[params.name];
      if (!handler) {
        return createResponse(id, {
          content: [{ type: 'text', text: `未知工具: ${params.name}` }],
          isError: true,
        });
      }

      try {
        const result = await handler(params.arguments || {});
        return createResponse(id, result);
      } catch (error) {
        return createResponse(id, {
          content: [{ type: 'text', text: `执行错误: ${error.message}` }],
          isError: true,
        });
      }

    case 'ping':
      return createResponse(id, {});

    default:
      return createError(id, -32601, `Method not found: ${method}`);
  }
}

// 主循环
const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
rl.on('line', async (line) => {
  try {
    const request = JSON.parse(line);
    const response = await handleRequest(request);
    console.log(response);
  } catch (error) {
    console.log(
      JSON.stringify({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } })
    );
  }
});

log('Online Docs Reader MCP Server 已启动 (精简版)');
