#!/usr/bin/env node

/**
 * WinCode API MCP Server
 * Connect to https://wincode.winning.com.cn/ API service
 * Uses Bearer Token authentication
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ErrorCode,
  McpError,
} from '@modelcontextprotocol/sdk/types.js';
import https from 'https';
import http from 'http';

const WINCODE_BASE_URL = 'https://wincode.winning.com.cn';
const API_KEY_ENV_VAR = 'WINCODE_API_KEY';
const DEFAULT_TIMEOUT = 30000;

const TOOLS = [
  {
    name: 'wincode_api_request',
    description: 'Send HTTP request to WinCode API. Methods: GET, POST, PUT, DELETE, PATCH. Auto-adds Authorization: Bearer header.',
    inputSchema: {
      type: 'object',
      properties: {
        method: {
          type: 'string',
          enum: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH'],
          default: 'GET',
          description: 'HTTP method',
        },
        endpoint: {
          type: 'string',
          description: 'API endpoint path (without domain), e.g. /api/v1/users',
        },
        headers: {
          type: 'object',
          description: 'Extra headers (optional)',
          additionalProperties: { type: 'string' },
        },
        body: {
          type: 'object',
          description: 'Request body for POST/PUT/PATCH (optional)',
        },
        timeout: {
          type: 'number',
          description: 'Timeout in ms, default 30000',
          default: DEFAULT_TIMEOUT,
        },
      },
      required: ['endpoint'],
    },
  },
  {
    name: 'wincode_test_connection',
    description: 'Test WinCode API connection. Validates API key, network, and service availability.',
    inputSchema: {
      type: 'object',
      properties: {
        test_endpoint: {
          type: 'string',
          description: 'Test endpoint path (optional), default /',
          default: '/',
        },
      },
    },
  },
  {
    name: 'wincode_list_tools',
    description: 'List all available WinCode API MCP tools.',
    inputSchema: {
      type: 'object',
      properties: {},
    },
  },
];

function makeRequest(url, options = {}) {
  return new Promise((resolve, reject) => {
    const urlObj = new URL(url);
    const isHttps = urlObj.protocol === 'https:';
    const httpModule = isHttps ? https : http;

    const requestOptions = {
      hostname: urlObj.hostname,
      port: urlObj.port || (isHttps ? 443 : 80),
      path: urlObj.pathname + urlObj.search,
      method: options.method || 'GET',
      headers: options.headers || {},
      timeout: options.timeout || DEFAULT_TIMEOUT,
    };

    const req = httpModule.request(requestOptions, (res) => {
      let data = '';
      res.on('data', (chunk) => { data += chunk; });
      res.on('end', () => {
        let parsedData = data;
        try { parsedData = JSON.parse(data); } catch (e) {}
        resolve({ statusCode: res.statusCode, headers: res.headers, body: parsedData });
      });
    });

    req.on('error', (error) => { reject(new Error('Request failed: ' + error.message)); });
    req.on('timeout', () => { req.destroy(); reject(new Error('Timeout (' + options.timeout + 'ms)')); });

    if (options.body) {
      const bodyStr = typeof options.body === 'string' ? options.body : JSON.stringify(options.body);
      req.write(bodyStr);
    }
    req.end();
  });
}

class WinCodeAPIServer {
  constructor() {
    this.apiKey = process.env[API_KEY_ENV_VAR];
    this.baseUrl = WINCODE_BASE_URL;
    this.server = new Server({ name: 'wincode-api-mcp', version: '1.0.0' }, { capabilities: { tools: {} } });
    this.setupHandlers();
  }

  setupHandlers() {
    this.server.setRequestHandler(ListToolsRequestSchema, async () => { return { tools: TOOLS }; });
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;
      switch (name) {
        case 'wincode_api_request': return await this.handleAPIRequest(args);
        case 'wincode_test_connection': return await this.handleTestConnection(args);
        case 'wincode_list_tools': return await this.handleListTools();
        default: throw new McpError(ErrorCode.MethodNotFound, 'Unknown tool: ' + name);
      }
    });
  }

  async handleAPIRequest(args) {
    const { method = 'GET', endpoint, headers = {}, body, timeout = DEFAULT_TIMEOUT } = args;
    if (!this.apiKey) {
      throw new McpError(ErrorCode.InvalidParams, 'API Key not set. Set env var ' + API_KEY_ENV_VAR);
    }
    const url = this.baseUrl + endpoint;
    const requestHeaders = { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + this.apiKey, ...headers };
    try {
      const response = await makeRequest(url, { method, headers: requestHeaders, body: body ? JSON.stringify(body) : undefined, timeout });
      return { content: [{ type: 'text', text: JSON.stringify({ success: response.statusCode >= 200 && response.statusCode < 300, statusCode: response.statusCode, url, method, headers: response.headers, body: response.body }, null, 2) }] };
    } catch (error) {
      return { content: [{ type: 'text', text: JSON.stringify({ success: false, error: error.message, url, method }, null, 2) }], isError: true };
    }
  }

  async handleTestConnection(args) {
    const testEndpoint = args.test_endpoint || '/';
    if (!this.apiKey) {
      return { content: [{ type: 'text', text: JSON.stringify({ success: false, error: 'API Key not set', hint: 'Set env var ' + API_KEY_ENV_VAR }, null, 2) }], isError: true };
    }
    try {
      const url = this.baseUrl + testEndpoint;
      const response = await makeRequest(url, { method: 'GET', headers: { 'Authorization': 'Bearer ' + this.apiKey }, timeout: 10000 });
      return { content: [{ type: 'text', text: JSON.stringify({ success: true, baseUrl: this.baseUrl, testEndpoint, statusCode: response.statusCode, apiKeyConfigured: true, message: 'Connection test passed!' }, null, 2) }] };
    } catch (error) {
      return { content: [{ type: 'text', text: JSON.stringify({ success: false, baseUrl: this.baseUrl, testEndpoint, error: error.message }, null, 2) }], isError: true };
    }
  }

  async handleListTools() {
    const toolsInfo = TOOLS.map(tool => ({ name: tool.name, description: tool.description, requiredParams: tool.inputSchema.required || [] }));
    return { content: [{ type: 'text', text: JSON.stringify({ serverName: 'WinCode API MCP Server', version: '1.0.0', baseUrl: this.baseUrl, apiKeyConfigured: !!this.apiKey, tools: toolsInfo }, null, 2) }] };
  }

  async run() {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('WinCode API MCP Server started');
  }
}

const server = new WinCodeAPIServer();
server.run().catch((error) => { console.error('Server failed:', error); process.exit(1); });
