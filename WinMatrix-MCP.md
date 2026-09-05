# WinMatrix MCP 企业微信消息调用指南

本文用于复用 WinMatrix MCP 的 `send_wecom_markdown` 工具，向一个或多个企业微信员工发送 Markdown 私聊消息。

> **安全要求**：不要把 WinMatrix PAT 写进代码、文档、聊天记录或 Git 仓库。本文统一通过环境变量读取凭据。

---

## 1. MCP 服务信息

- **MCP URL**：`https://winmatrix.winning.com.cn/winmatrix/mcp`
- **传输方式**：HTTP + JSON-RPC 2.0
- **响应格式**：Server-Sent Events（`text/event-stream`）
- **目标工具**：`send_wecom_markdown`

请求必须带以下 HTTP Header：

```text
Authorization: Bearer <WINMATRIX_PAT>
X-Project-Id: <WINMATRIX_PROJECT_ID>
Content-Type: application/json
Accept: application/json, text/event-stream
```

---

## 2. `send_wecom_markdown` 参数

| 参数 | 类型 | 必填 | 说明 |
|---|---:|---:|---|
| `touser` | string | 是 | 企业微信成员 userid；多个成员使用竖线 `|` 分隔，例如 `13053|12751` |
| `content` | string | 是 | Markdown 正文，UTF-8，最长 2048 字节 |
| `overrideIdempotency` | boolean | 否 | 是否跳过幂等检查并强制发送；默认 `false`，通常不建议开启 |

典型消息内容：

```markdown
# 任务通知

有需要关注的AI推进事项，尽快核对方案生成代码，进入测试阶段。

> 说明：这是一个调用MCP推送的消息。
```

---

## 3. 方式一：安装到 Hermes 后调用（推荐）

### 3.1 配置 MCP

在 Hermes 的 `config.yaml` 中加入：

```yaml
mcp_servers:
  winmatrix:
    url: https://winmatrix.winning.com.cn/winmatrix/mcp
    headers:
      Authorization: Bearer ${WINMATRIX_PAT}
      X-Project-Id: ${WINMATRIX_PROJECT_ID}
    enabled: true
```

不同版本对环境变量插值的支持可能不同。如果当前版本不支持 `${...}`，请使用 Hermes 自带的 MCP 配置命令或安全凭据存储，不要提交包含明文 PAT 的配置文件。

设置环境变量：

```bash
export WINMATRIX_PAT='替换为实际PAT'
export WINMATRIX_PROJECT_ID='替换为项目ID'
```

检查安装状态：

```bash
hermes mcp list
hermes mcp test winmatrix
```

成功时应看到类似结果：

```text
winmatrix    https://winmatrix.winning.com.cn/winmatrix/mcp    ✓ enabled
✓ Connected
✓ Tools discovered: <工具数量>
```

### 3.2 通过 Hermes Agent 调用

```bash
hermes chat -Q --max-turns 5 -q \
'必须调用已安装的 WinMatrix MCP 服务中的 send_wecom_markdown 工具。
向企业微信员工 userid 13053 和 12751 发送同一条消息。
touser 使用 13053|12751，一次调用完成，禁止拆分或重复发送。
Markdown 内容：
# 任务通知

有需要关注的AI推进事项，尽快核对方案生成代码，进入测试阶段。

> 说明：这是一个调用MCP推送的消息。

完成后准确报告工具原始返回结果。'
```

> 如果 Hermes 会话没有加载出该 MCP 工具，可使用下方“方式二”直接调用 MCP JSON-RPC 接口。

---

## 4. 方式二：Python 直接调用 MCP（稳定可复用）

### 4.1 安装依赖

```bash
python -m pip install requests
```

### 4.2 设置环境变量

Linux、macOS、WSL：

```bash
export WINMATRIX_PAT='替换为实际PAT'
export WINMATRIX_PROJECT_ID='替换为项目ID'
```

Windows PowerShell：

```powershell
$env:WINMATRIX_PAT = '替换为实际PAT'
$env:WINMATRIX_PROJECT_ID = '替换为项目ID'
```

### 4.3 调用脚本

保存为 `send_winmatrix_wecom.py`：

```python
import json
import os
import sys

import requests

MCP_URL = "https://winmatrix.winning.com.cn/winmatrix/mcp"
PAT = os.environ["WINMATRIX_PAT"]
PROJECT_ID = os.environ["WINMATRIX_PROJECT_ID"]

HEADERS = {
    "Authorization": f"Bearer {PAT}",
    "X-Project-Id": PROJECT_ID,
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}


def rpc(payload: dict) -> dict:
    """发送 MCP JSON-RPC 请求并解析 SSE 响应。"""
    response = requests.post(
        MCP_URL,
        headers=HEADERS,
        json=payload,
        timeout=90,
    )
    response.raise_for_status()

    # MCP HTTP 响应为 text/event-stream；提取所有 data: 行。
    data = "\n".join(
        line[6:]
        for line in response.text.splitlines()
        if line.startswith("data: ")
    )
    if not data:
        raise RuntimeError(f"MCP 没有返回有效 SSE data：{response.text[:500]}")

    return json.loads(data)


# 1. 初始化 MCP 会话。
init_result = rpc(
    {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {
                "name": "winmatrix-wecom-client",
                "version": "1.0.0",
            },
        },
    }
)

if "error" in init_result:
    raise RuntimeError(f"MCP 初始化失败：{init_result['error']}")

# 2. 构造企业微信 Markdown 消息。
content = """# 任务通知

有需要关注的AI推进事项，尽快核对方案生成代码，进入测试阶段。

> 说明：这是一个调用MCP推送的消息。"""

# 多个 userid 必须使用 | 分隔；一次工具调用即可发送给多人。
result = rpc(
    {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {
            "name": "send_wecom_markdown",
            "arguments": {
                "touser": "13053|12751",
                "content": content,
                # 默认不要设置 overrideIdempotency，避免重复发送。
            },
        },
    }
)

print(json.dumps(result, ensure_ascii=False, indent=2))

# 3. 根据 MCP 和工具返回内容判断是否成功。
if "error" in result:
    print("发送失败：MCP 返回 JSON-RPC error", file=sys.stderr)
    sys.exit(1)

mcp_result = result.get("result", {})
if mcp_result.get("isError") is True:
    print("发送失败：工具返回 isError=true", file=sys.stderr)
    sys.exit(1)
```

运行：

```bash
python send_winmatrix_wecom.py
```

---

## 5. 原始 JSON-RPC 调用结构

### 5.1 初始化

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {
      "name": "winmatrix-wecom-client",
      "version": "1.0.0"
    }
  }
}
```

### 5.2 调用发送工具

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "send_wecom_markdown",
    "arguments": {
      "touser": "13053|12751",
      "content": "# 任务通知\n\n有需要关注的AI推进事项，尽快核对方案生成代码，进入测试阶段。\n\n> 说明：这是一个调用MCP推送的消息。"
    }
  }
}
```

---

## 6. 成功响应判断

工具成功时，MCP 响应通常类似：

```json
{
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"sent\":true,\"message\":\"已发送企业微信 Markdown 消息；msgid: ...\"}"
      }
    ],
    "isError": false
  },
  "jsonrpc": "2.0",
  "id": 2
}
```

应同时检查：

1. HTTP 状态码为成功状态；
2. JSON-RPC 顶层没有 `error`；
3. `result.isError` 不是 `true`；
4. `result.content[0].text` 内部 JSON 的 `sent` 为 `true`；
5. 返回消息包含企业微信 `msgid`。

不要仅凭请求没有抛异常就宣称发送成功。

---

## 7. 常见问题

### 7.1 MCP 已安装，但 Hermes 会话看不到工具

执行：

```bash
hermes mcp list
hermes mcp test winmatrix
```

确认服务为 `enabled` 且连接测试成功。然后新建 Hermes 会话；已有会话可能没有动态加载刚安装的 MCP 工具。

若仍不可见，使用本文的 Python 直接调用方式。

### 7.2 多人发送

多个企业微信 userid 使用 `|` 分隔：

```text
13053|12751|其他userid
```

推荐在一次 `send_wecom_markdown` 调用中完成，避免拆成多次调用导致部分发送成功、部分失败或重复发送。

### 7.3 网络中断或 SSL 错误

常见错误：

```text
ConnectionResetError
SSL: UNEXPECTED_EOF_WHILE_READING
```

此时无法确定远端是否已受理请求。对于消息发送等有副作用操作，**不要无条件自动重试**。应先确认收件人是否收到，再决定是否重试；如需强制重发，再显式传入：

```json
{
  "overrideIdempotency": true
}
```

### 7.4 消息长度

`content` 最长 2048 字节。中文字符在 UTF-8 下通常占多个字节，因此发送长消息前应按字节数检查，而不是只检查字符数。

Python 检查方式：

```python
size = len(content.encode("utf-8"))
if size > 2048:
    raise ValueError(f"消息超过 2048 字节：{size}")
```

---

## 8. 安全和复用规范

1. PAT 只存放在环境变量或密钥管理系统中；
2. 不要把带明文 PAT 的 `config.yaml`、脚本或日志提交到 Git；
3. 不要在聊天、截图、工单或文档中粘贴 PAT；
4. Token 一旦泄露，应立即撤销并重新生成；
5. 调用前确认 `X-Project-Id` 属于目标项目；
6. 发送前确认 `touser` 是企业微信 userid，而不是姓名、手机号或内部员工编号的其他字段；
7. 默认保持幂等保护，不要随意启用 `overrideIdempotency`；
8. 涉及群发、跨部门或全员通知时，应增加人工确认步骤。

---

## 9. 最简复用模板

```python
result = rpc({
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
        "name": "send_wecom_markdown",
        "arguments": {
            "touser": "用户1|用户2",
            "content": "# 消息标题\n\n消息正文\n\n> 说明：消息说明"
        }
    }
})
```

将 `touser`、标题、正文和说明替换为实际内容即可。



10 令牌

wm_pat_6e354c15028433e7ccc21099928b6d08