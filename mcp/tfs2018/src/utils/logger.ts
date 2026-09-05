/**
 * 日志工具
 * MCP Server 通过 stdio 通信，所以日志输出到 stderr
 */

export const logger = {
  info(message: string): void {
    console.error(`[INFO] ${message}`);
  },

  error(message: string, error?: Error): void {
    console.error(`[ERROR] ${message}`);
    if (error) {
      console.error(error.stack || error.message);
    }
  },

  warn(message: string): void {
    console.error(`[WARN] ${message}`);
  },

  debug(message: string): void {
    if (process.env.TFS_DEBUG === 'true') {
      console.error(`[DEBUG] ${message}`);
    }
  }
};

/**
 * 安全日志 - 不记录敏感信息（如令牌）
 */
export function safeLog(message: string, data: any): string {
  const sensitiveFields = ['pat', 'token', 'password', 'secret', 'authorization'];

  const sanitize = (obj: any): any => {
    if (typeof obj !== 'object' || obj === null) {
      return obj;
    }

    if (Array.isArray(obj)) {
      return obj.map(sanitize);
    }

    const result: any = {};
    for (const [key, value] of Object.entries(obj)) {
      const lowerKey = key.toLowerCase();
      if (sensitiveFields.some(f => lowerKey.includes(f))) {
        result[key] = '***REDACTED***';
      } else if (typeof value === 'object') {
        result[key] = sanitize(value);
      } else {
        result[key] = value;
      }
    }
    return result;
  };

  return `${message} ${JSON.stringify(sanitize(data), null, 2)}`;
}
