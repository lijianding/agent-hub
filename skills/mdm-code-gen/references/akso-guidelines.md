# AKSO 框架补充规则

> **重要**：本文件仅作为 SKILL.md 中现有规则的**补充**。如有冲突，以 SKILL.md 中的规则为准。

---

## 目录

1. [多租户（TenancyContext）规则](#1-多租户tenancycontext规则)
2. [异步执行（CompletableFutureBuilder）规则](#2-异步执行completablefuturebuilder规则)
3. [DUID 分布式 ID 规则](#3-duid-分布式-id-规则)
4. [Redis 使用规则](#4-redis-使用规则)
5. [接口入口规则](#5-接口入口规则)
6. [工具类选择规则](#6-工具类选择规则)
7. [AOT 打包原则](#7-aot-打包原则)
8. [依赖引入规则](#8-依赖引入规则)

---

## 1. 多租户（TenancyContext）规则

### 背景

本项目为多租户架构，医院维度 `hospitalSOID` 既是业务参数也是**租户路由关键上下文**。任何跨线程/异步执行若丢失租户上下文，会导致：
- 读写落到错误租户（数据串用）
- 缓存按错误租户构建（长期污染）
- RPC/DAO 层依赖上下文的组件行为异常

### ✅ 推荐用法

- **规则 T1（强制）**：凡是**新线程**、**异步回调**、**缓存异步刷新**、**线程池 submit/execute**、**批量并行**的执行体，必须在最外层显式绑定租户：
  - 有返回值用 `TenancyContext.getWithSoid(() -> {...}, hospitalSOID)`
  - 无返回值用 `TenancyContext.doWithSoid(() -> {...}, hospitalSOID)`

- **规则 T2（强制）**：业务方法链路应**显式传递 `hospitalSOID`**（或 `Long[] soids`），并把它作为：
  - RPC 调用参数
  - DB 查询/缓存 key 的组成
  - TenancyContext 绑定的唯一来源

- **规则 T3（强制）**：当方法可能被异步/批量并发调用时，**禁止依赖"隐式上下文"**（例如只依赖 `BizContext` 的线程本地值）。

### 事务边界与租户切换

- **规则 TX-1（强制）**：必须在进入事务（例如 `@Transactional`）之前完成 soid 绑定（`TenancyContext.*WithSoid` 或通过 `CompletableFutureBuilder` 带 soid 的任务入口）。
- **规则 TX-2（强制）**：当事务已经开启时，**禁止再通过 `TenancyContext` 切换/覆盖 soid**（这会导致同一事务内的数据源/租户语义不一致）。

### ❌ 反例（禁止）

```java
// ❌ 错误 - 异步未绑定租户
ExecutorService.submit(() -> {
    xxxService.query(hospitalSOID);  // 租户上下文丢失！
});

// ✅ 正确 - 异步绑定租户
ExecutorService.submit(() -> {
    TenancyContext.doWithSoid(() -> {
        xxxService.query(hospitalSOID);
    }, hospitalSOID);
});
```

---

## 2. 异步执行（CompletableFutureBuilder）规则

### ✅ 推荐用法

- **规则 A1（强制）**：异步/并发执行优先使用：
  - `com.winning.base.akso.cloud.client.util.CompletableFutureBuilder`

- **规则 A2（强制）**：`CompletableFutureBuilder` 调用必须**显式携带 `hospitalSOID`**（优先选择带 `soid` 的重载），并明确 `Domain`：
  ```java
  CompletableFutureBuilder.getRpcSupplyAsync(() -> xxxService.query(),
      Domain.MDM, hospitalSOID);
  ```

- **规则 A3（强制）**：如果使用 `CompletableFutureBuilder` 的**带 soid** 重载创建异步任务，框架会在任务执行时绑定 `TenancyContext`，异步体内通常**无需再重复包一层** `TenancyContext.*WithSoid`。

- **规则 A4（推荐）**：线程池统一从 `ExecutorServiceContext.getExecutorService(Domain.xxx.getAppName())` 获取。

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 使用原生 CompletableFuture
CompletableFuture.supplyAsync(() -> xxxService.query());

// ❌ 禁止 - 使用自建线程池
Executors.newFixedThreadPool(10).submit(() -> xxxService.query());

// ✅ 正确 - 使用 CompletableFutureBuilder 带 soid
CompletableFutureBuilder.getRpcSupplyAsync(
    () -> xxxService.query(),
    Domain.MDM,
    hospitalSOID
);
```

---

## 3. DUID 分布式 ID 规则

### 背景

工程内存在"跨库/跨服务/跨实例"创建业务对象的场景，需要稳定、可治理的分布式唯一标识生成能力。

### ✅ 推荐用法

- **规则 ID-1（强制）**：凡是需要"分布式唯一 ID（UID）"的新增代码，统一使用 AKSO DUID 组件（`com.winning.base:winning-akso-duid-starter`）。

- **规则 ID-2（强制）**：业务侧通过框架能力 `com.winning.base.akso.duid.DuidAbility` 获取 UID，并使用**业务维度 key** 区分号段：
  ```java
  Long uid = DuidAbility.getUid(BizKeys.EMPLOYEE);
  ```

- **规则 ID-3（推荐）**：业务常量 key 应沉淀为可复用的常量（优先放在提供方 `*-itf` 的 `model.constant` 包）。

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 使用 UUID 作为业务主键
String id = UUID.randomUUID().toString();

// ❌ 禁止 - 自研 Snowflake
Long id = SnowflakeIdWorker.nextId();

// ✅ 正确 - 使用 DuidAbility
Long id = DuidAbility.getUid(BizKeys.EMPLOYEE);
```

---

## 4. Redis 使用规则

### ✅ 推荐用法

- **规则 R1（强制）**：任何"租户相关数据"的 Redis Key 必须包含 `hospitalSOID`，避免跨租户缓存污染。
  - 推荐 Key 结构：`{appId}:{module}:{biz}:{hospitalSOID}:{id...}`

- **规则 R2（强制）**：写入 Redis 时必须明确 TTL（过期时间），**TTL 默认单位为毫秒**：
  ```java
  // ✅ 正确 - TTL 单位为毫秒
  redisAbility.set(key, value, TimeUnit.HOURS.toMillis(1));  // 1小时 = 3600000毫秒

  // ❌ 错误 - 单位错误
  redisAbility.set(key, value, TimeUnit.HOURS.toSeconds(1));  // 错误！
  ```

- **规则 R3（推荐）**：批量写入使用 `RedisBatchObject` + `redisAbility.multiSet(...)`。

- **规则 R4（推荐）**：批量读取优先 `multiGet`，避免循环 `get`。

### 分布式锁（RedisLocker）

- **规则 RL1（强制）**：分布式锁必须使用 AKSO `RedisLocker`，禁止自研 RedLock/自写 setnx+expire。

- **规则 RL2（强制）**：必须设置合理的 `expireMs`（锁超时），并在 `finally` 解锁。

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 写缓存不设 TTL
redisAbility.set(key, value);  // 无过期时间！

// ❌ 禁止 - 直接使用 RedisTemplate
redisTemplate.opsForValue().set(key, value);

// ✅ 正确 - 使用 RedisAbility 并设 TTL
redisAbility.set(key, value, TimeUnit.HOURS.toMillis(1));
```

---

## 5. 接口入口规则

### 5.1 RPC / Feign 规范

- **规则 RPC-1（强制）**：Feign/RPC 接口方法的入参 DTO 应继承：
  - 查询类：`WinRpcQueryRequest`
  - 非查询/命令类：`WinRpcRequest`

- **规则 RPC-2（强制）**：Feign/RPC 接口方法返回值必须为 `WinRpcResponse<T>`。

- **规则 RPC-2.1（强制）**：Feign/RPC 接口方法的映射注解必须使用 `@WinPostMapping`；禁止使用 Spring MVC 的 `@RequestMapping/@PostMapping/@GetMapping`。

- **规则 RPC-3（强制）**：RPC Provider 在方法入口处必须使用 `TenancyContext.getWithSoid/doWithSoid`，soid 来源必须来自请求 DTO：
  ```java
  public WinRpcResponse<XxxDTO> queryXxx(XxxInputDTO inputDTO) {
      Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
      return TenancyContext.getWithSoid(() -> {
          return xxxService.query(inputDTO);
      }, hospitalSOID);
  }
  ```

### 5.2 Controller / WebMVC 规范

- **规则 MVC-0（强制）**：`*-app` 模块如果包含 Controller 且使用了 `BizContext`，**必须**在 `pom.xml` 中引入 `winning-security-biz-webmvc` 依赖。

- **规则 MVC-1（强制）**：Controller 入参 DTO 应继承：
  - 查询类：`WinMvcQueryRequest`
  - 非查询/命令类：`WinMvcRequest`

- **规则 MVC-2（强制）**：Controller 返回值必须为 `WinMvcResponse<T>`。

- **规则 MVC-3（强制）**：Controller 方法入口必须显式绑定租户上下文。

- **规则 MVC-4（强制）**：Controller 的接口映射注解优先使用 `@WinPostMapping`。

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 使用 Spring 注解
@PostMapping("/api/xxx")
public WinRpcResponse<XxxDTO> queryXxx(@RequestBody XxxInputDTO inputDTO) { ... }

// ✅ 正确 - 使用 AKSO 注解
@WinPostMapping(path = ApiPathConst.API_QUERY_XXX)
public WinRpcResponse<XxxDTO> queryXxx(@Validated @RequestBody XxxInputDTO inputDTO) { ... }
```

---

## 6. 工具类选择规则

### ✅ 推荐用法

- **规则 U0（强推荐）**：优先使用 `com.winning.base.akso.utils.*` 与 `com.winning.pts.utils.*` 下的工具类。

- **规则 U1（推荐）**：JSON 序列化/反序列化统一使用 `com.winning.pts.utils.mapper.JsonMapper`：
  ```java
  String json = JsonMapper.INSTANCE.toJson(object);
  MyClass obj = JsonMapper.INSTANCE.fromJson(json, MyClass.class);
  ```

- **规则 U2（强制）**：一旦项目选择了某个"标准工具入口"，必须全工程统一。

### ⚠️ 不推荐（AI 不作为默认生成）

- 直接使用第三方 JSON 工具（Jackson/Gson/Fastjson）
- 直接调用底层拼音/五笔第三方库
- 直接使用 `InetAddress`/`System.getProperty` 拼装应用信息

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 混用多个 JSON 体系
ObjectMapper mapper = new ObjectMapper();  // Jackson
Gson gson = new Gson();  // Gson
JSONObject.parseObject(json);  // Fastjson

// ✅ 正确 - 统一使用 JsonMapper
String json = JsonMapper.INSTANCE.toJson(object);
```

---

## 7. AOT 打包原则

### ✅ 推荐用法

- **规则 AOT-1（强制）**：业务扩展点/策略选择必须使用"显式注册"的方式（枚举/Map 映射、Spring 注入 `List<T>`/`Map<String, T>`），禁止依赖运行时扫描 classpath。

- **规则 AOT-2（强制）**：禁止在业务代码里新增任何"以字符串驱动"的反射分派（`Class.forName(className)`、`Method.invoke`）。

- **规则 AOT-3（强制）**：禁止在业务代码里引入/扩散动态字节码增强（CGLIB `Enhancer`、ByteBuddy、`Proxy.newProxyInstance`）。

- **规则 AOT-4（强制）**：资源文件读取必须通过 classpath 的"固定绝对路径"，禁止通过 `new File(...)`、遍历目录来发现资源。

### ❌ 反例（禁止）

```java
// ❌ 禁止 - 运行时反射分派
Class<?> clazz = Class.forName(className);
Method method = clazz.getMethod(methodName);
method.invoke(instance);

// ❌ 禁止 - 动态代理
Proxy.newProxyInstance(classLoader, interfaces, handler);

// ✅ 正确 - 显式注册 + 枚举映射
public enum StrategyType {
    TYPE_A(new StrategyA()),
    TYPE_B(new StrategyB());
    // ...
}
```

---

## 8. 依赖引入规则

### ✅ 推荐用法

- **规则 CL-1（强制）**：业务工程应在 `dependencyManagement` 中 import `winning-akso-version`，由其统一管理版本，业务模块只声明需要的 starter，不写版本号。

- **规则 CL-2（推荐）**：业务模块按实际需要引入组件，避免"全家桶式"引入。

- **规则 CL-3（强制）**：同一能力面在全工程必须保持**单一入口**。

### 常见依赖清单

| 能力 | 依赖坐标 |
|------|---------|
| Controller 使用 BizContext | `com.winning.base:winning-security-biz-webmvc` |
| 分布式 ID | `com.winning.base:winning-akso-duid-starter` |
| Redis 缓存 | `com.winning.base:winning-akso-redis-starter` |
| Elasticsearch | `com.winning.base:winning-akso-elasticsearch-starter` |
| 定时任务 | `com.winning.base:winning-akso-xxljob-starter` |
| 文件处理 | `com.winning.base:winning-akso-file-starter` |

### ❌ 反例（禁止）

```xml
<!-- ❌ 禁止 - 业务模块手写版本号 -->
<dependency>
    <groupId>com.winning.base</groupId>
    <artifactId>winning-akso-redis-starter</artifactId>
    <version>1.0.0</version>  <!-- 禁止！ -->
</dependency>

<!-- ✅ 正确 - 不写版本号，由 BOM 管理 -->
<dependency>
    <groupId>com.winning.base</groupId>
    <artifactId>winning-akso-redis-starter</artifactId>
</dependency>
```

---

## 快速参考卡

| 场景 | 必须使用 | 禁止使用 |
|------|---------|---------|
| 异步执行 | `CompletableFutureBuilder` 带 soid | `CompletableFuture.*Async`、自建线程池 |
| 租户绑定 | `TenancyContext.*WithSoid` | 隐式依赖 `BizContext` |
| 分布式 ID | `DuidAbility` | `UUID`、自研 Snowflake |
| Redis 写入 | `RedisAbility` + TTL(毫秒) | 无 TTL、`RedisTemplate` |
| RPC 注解 | `@WinPostMapping` | `@PostMapping`、`@RequestMapping` |
| DTO 注解 | `@ApiModelProperty` | `@Schema` |
| JSON 工具 | `JsonMapper.INSTANCE` | Jackson/Gson/Fastjson |
| 分布式锁 | `RedisLocker` | 自研 setnx+expire |
