# Rate Limiting Implementation

## Overview

Backend enforces rate limiting via `@RateLimit` annotation + Redis.

## Project Files

| File | Path |
|------|------|
| Annotation | `common/.../annotation/RateLimit.java` |
| Enum | `common/.../enums/RateLimitType.java` |
| Aspect | `web/.../aspect/RateLimitAspect.java` |
| Exception | `common/.../exception/RateLimitException.java` |

## How It Works

1. Only requests with `X-SOURCE: AGENT` header are rate-limited
2. Requests without this header skip rate limiting
3. Uses Redis atomic counter with TTL

## Annotation

```java
@RateLimit(
    key = "draft_query",           // Unique identifier
    time = 60,                      // Time window (seconds)
    count = 30,                     // Max requests in window
    limitType = RateLimitType.IP_USER,
    message = "请求过于频繁，请稍后再试"
)
```

## Rate Limit Types

| Type | Key Format | Description |
|------|------------|-------------|
| IP | `rate_limit:{key}:ip:{ip}` | Same IP shares quota |
| USER | `rate_limit:{key}:user:{userCode}` | Same user shares quota |
| IP_USER | `rate_limit:{key}:ip:{ip}:user:{userCode}` | IP+User combination |

## Rate Limit Response (429)

```json
{
  "code": 429,
  "message": "请求过于频繁，请稍后再试"
}
```

## Exclusion

- Requests without `X-SOURCE` header are not rate-limited
- Requests with `X-SOURCE` value other than `AGENT` are not rate-limited
- This allows normal web/application traffic to bypass rate limiting