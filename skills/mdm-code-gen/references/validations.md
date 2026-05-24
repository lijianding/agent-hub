# 代码验证规则

本文件包含代码生成的程序化验证规范，用于自动化检查生成代码的质量。

> **重要**：本文件与 SKILL.md 中的禁止事项（22条）对应，但定位为**程序化验证**而非手动检查清单。手动检查清单请直接参考 SKILL.md 步骤4。

---

## 验证规则清单

| 规则ID | 检查项 | 级别 | 程序化检测方法 |
|--------|--------|------|---------------|
| V1 | DTO 入参按需求定义 | ERROR | 对比需求文档中的字段与生成代码中的字段 |
| V2 | Service 层无 SQL/HQL | ERROR | 正则匹配 `StringBuilder (hql|sql)` 或 `EntityManager` |
| V3 | RpcService 与 Endpoint 同步 | ERROR | 反射遍历接口方法，检查实现类是否存在同名同签名方法 |
| V4 | 无未使用的代码 | WARN | 静态分析未引用的常量/方法/import |
| V5 | 无重复或冲突的 import | ERROR | 检查 import 语句是否有重复或全限定名冲突 |
| V6 | Service/Repository 接口有 Javadoc | ERROR | 正则匹配接口方法是否有 `/**` 注释 |
| V7 | 异常与事务正确 | WARN | 检查写操作是否有 `@Transactional` |
| V8 | 存量代码未破坏 | ERROR | git diff 检查是否修改了现有字段顺序/删除属性 |
| V9 | HQL 查询规范 | ERROR | 正则匹配 `IS NULL OR.*IN`、`IN (SELECT`、`RepositoryUtils` |
| V10 | 类型规范 | ERROR | 检查原始类型 `List<Map>` 无泛型 |
| V11 | Endpoint 规范 | ERROR | 检查 `@Validated`、`MdmCollectionUtils.filterNullAndDistinct` |
| V12 | ServiceFinder 位置正确 | WARN | 检查 ServiceFinder 方法是否在类开头 |
| V13 | BeanMapperUtils 使用 | ERROR | 正则匹配 `dto\.set.*entity\.get` 模式 |
| V14 | RepositoryImpl 局部变量提取 | WARN | 检查同一 getter 调用次数 |
| V15 | DTO 联动检查 | ERROR | 反射提取 equals/hashCode/toString 字段对比 |
| V16 | 无无限循环 | ERROR | 检查搜索同一模式超过 2 次 |
| V17 | TenancyContext 绑定 | ERROR | 正则匹配 `CompletableFuture.*Async` 后是否有 `TenancyContext.*WithSoid` |
| V18 | CompletableFutureBuilder 使用 | ERROR | 正则匹配 `CompletableFuture\.(runAsync|supplyAsync)` |
| V19 | DUID 使用 | ERROR | 正则匹配 `UUID\.randomUUID` 或 `Snowflake` |
| V20 | Redis TTL | ERROR | 检查 `redisAbility\.set` 是否有 TTL 参数且为毫秒 |
| V21 | 注解规范 | ERROR | 检查 RPC 接口是否使用 `@WinPostMapping` |
| V22 | AOT 合规 | ERROR | 正则匹配 `Class\.forName`、`Proxy\.newProxyInstance` |

---

## 验证级别说明

| 级别 | 说明 | 处理方式 |
|------|------|----------|
| ERROR | 严重，必须修复 | 发现问题立即修复，不输出 |
| WARN | 警告，建议修复 | 输出提示，可选择性修复 |

---

## 正则表达式参考

```regex
# V2: Service 层 SQL 检查
StringBuilder\s+(hql|sql)
EntityManager\s+entityManager

# V9: HQL 规范检查
\(:\w+\)\s+IS\s+NULL\s+OR\s+\w+\s+IN\s+\(:\w+\)
WHERE\s+\w+\.id\s+IN\s+\(SELECT

# V13: BeanMapperUtils 检查
\w+DTO\s+\w+\s*=\s*new\s+\w+DTO\s*\(\s*\)\s*;[\s\S]*?\.set\w+\(entity\.get

# V17: TenancyContext 绑定检查
CompletableFuture\.(runAsync|supplyAsync)
ExecutorService\.submit
new\s+Thread\s*\(

# V18: CompletableFuture 检查
CompletableFuture\.(runAsync|supplyAsync)
Executors\.(newFixedThreadPool|newCachedThreadPool|newSingleThreadExecutor)

# V19: DUID 检查
UUID\.randomUUID\(\)
Snowflake\w*Id

# V20: Redis TTL 检查
redisAbility\.set\s*\([^,]+,\s*[^,\)]+\s*\)(?!.*TimeUnit)

# V21: 注解检查（RPC 接口）
@PostMapping|@GetMapping|@RequestMapping

# V22: AOT 检查
Class\.forName\s*\(
Proxy\.newProxyInstance
```

---

## 高频问题快速检测

以下是最容易违反的 5 条规则，建议优先检测：

| 规则 | 常见违规 | 修复方式 |
|------|---------|---------|
| V13 | 手动 `dto.setXxx(entity.getXxx())` | 使用 `BeanMapperUtils.map()` |
| V21 | RPC 接口用 `@PostMapping` | 改为 `@WinPostMapping` |
| V2 | Service 层写 HQL | 移到 RepositoryImpl |
| V14 | `inputDTO.getIds()` 多次调用 | 开头提取局部变量 |
| V17 | 异步未绑定 TenancyContext | 包裹 `TenancyContext.doWithSoid()` |
