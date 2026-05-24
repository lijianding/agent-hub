---
name: mdm-code-gen
description: 卫宁健康 MDM 系统 Java 后端代码生成 Skill。

**斜杠命令**：`/mdm-code-gen` - 生成符合 MDM 系统规范的代码

**自动触发场景**：生成 MDM 系统代码、卫宁健康 HIS 系统后端开发、中台/前台接口生成、Entity/DTO/Service/Controller/Repository 创建。

**触发关键词**：当用户提到"生成接口"、"新增字段同步"、"MDM开发"、"代码生成"、"卫宁后端接口"、"写个接口"、"CRUD"、"增删改查"、"新增字段"、"分页查询"、"批量操作"、"数据同步"、"DTO"、"Entity"、"Service"、"Repository"、"Controller"、"Endpoint"时，务必使用此 Skill。
version: 2.7.0
last_updated: Wed Mar 25 2026 08:00:00 GMT+0800 (中国标准时间)
compatible_framework: Spring Boot 1.5.8.RELEASE
permissions: [object Object]
id: mdm-code-gen
author: Unknown
---

# MDM 代码生成 Skill

用于快速生成符合卫宁健康 MDM 系统（winning-winex-basic-frame 项目）规范的代码。

---

# ⛔ 禁止事项（22条，违反将导致代码不合格）

## 1. 严格按需求范围生成
- ❌ 需求说"查询列表"，不要额外生成"查询详情"
- ❌ 需求入参是 `id`，不要额外添加 `keyword`、`status` 等字段
- ✅ **一个不多，一个不少**

## 2. 分层职责（Service 层禁止 SQL/HQL、内存过滤、冗余分支）
- ❌ Service/ServiceImpl 中禁止出现 `StringBuilder hql` 或 `EntityManager`
- ❌ **禁止查询全量数据后再用 Stream/filter 在内存过滤**（如 `findAll().stream().filter(...)`）
- ❌ **禁止用多个 if-else 调用不同的 JpaRepository 方法处理可选条件**
- ✅ **复杂查询在 RepositoryImpl 实现，Service 只调用 Repository**
- ✅ **条件必填且数量 ≤ 2：使用 JpaRepository 方法命名查询**（注意：IN 条件传 null/空集合会报错）
- ✅ **条件可选或数量 > 2：必须使用 RepositoryImpl + HQL 动态拼接**

```java
// ❌ 错误：查询全量数据后内存过滤（性能差）
List<Entity> all = repository.findByOrgTypeCodeInAndIsDel(types, 0);
Stream<Entity> stream = all.stream().filter(x -> status.equals(x.getStatus()));
if (CollectionUtil.isNotEmpty(ids)) {
    stream = stream.filter(x -> ids.contains(x.getId()));
}

// ❌ 错误：冗余 if-else 分支（条件可选时禁止此写法）
List<Entity> entityList;
if (CollectionUtil.isNotEmpty(ids) && CollectionUtil.isNotEmpty(types)) {
    entityList = repository.findByIdInAndTypeInAndIsDel(ids, types, 0);
} else if (CollectionUtil.isNotEmpty(ids)) {
    entityList = repository.findByIdInAndIsDel(ids, 0);
} else if (CollectionUtil.isNotEmpty(types)) {
    entityList = repository.findByTypeInAndIsDel(types, 0);
} else {
    entityList = Collections.emptyList();
}

// ✅ 正确：条件【必填】且 ≤ 2，直接用方法命名查询
// 注意：ids 和 types 必须非空，否则 IN (:ids) 会报错
List<Entity> entities = repository.findByIdInAndOrgTypeCodeInAndIsDel(ids, types, 0);

// ✅ 正确：条件【可选】，使用 RepositoryImpl + HQL 动态拼接
public List<XxxDTO> queryXxx(XxxQueryInputDTO inputDTO) {
    List<Long> ids = inputDTO.getIds();  // 可能为空
    List<Long> types = inputDTO.getTypes();  // 可能为空
    StringBuilder hql = new StringBuilder("from XxxEntity t where t.isDel = 0 ");
    Map<String, Object> params = new HashMap<>();
    if (CollectionUtils.isNotEmpty(ids)) {
        hql.append(" and t.id in (:ids) ");
        params.put("ids", ids);
    }
    if (CollectionUtils.isNotEmpty(types)) {
        hql.append(" and t.type in (:types) ");
        params.put("types", types);
    }
    // ...
}
```

## 3. RpcService 与 Endpoint 同步
- ❌ 禁止在 RpcService 新增方法后不实现 Endpoint
- ❌ 禁止 Endpoint 方法签名与 RpcService 不一致
- ✅ **RpcService 接口新增方法 → 必须同步实现 Endpoint**

## 4. 代码整洁
- ❌ 禁止未使用的常量/方法/import
- ❌ 禁止无意义注释（如 `// 查询数据`）
- ❌ 禁止使用 Lombok (@Data/@Getter/@Setter)

## 5. 导入规范
- ❌ 禁止添加重复或冲突的 import（修改文件前先检查已有 import）
- ❌ **禁止导入 `com.winning.base.akso.jpa.util.JpaUtils`**（必须使用 `RepositoryUtils.createQueryForMap()`）
- ✅ **MdmConst**：`import com.winning.util.soid.MdmConst;`
- ✅ **CollectionUtils**：`import org.apache.commons.collections4.CollectionUtils;`
- ✅ **RepositoryUtils**：`import com.winning.util.RepositoryUtils;`
- ✅ **RepositoryImpl 必须导入输出 DTO**：`import com.winning.business.mdm.xxx.dto.XxxOutputDTO;`

## 6. Javadoc 注释（Service/Repository 接口必须有）
- ❌ Service 接口方法禁止没有 Javadoc 注释
- ❌ Repository 接口方法禁止没有 Javadoc 注释
- ✅ **必须包含：方法描述 + @param 参数说明 + @return 返回值说明**

```java
// ✅ 正确
/**
 * 医院对外查询
 *
 * @param inputDTO 查询入参
 * @return 医院对外信息列表
 */
List<HospitalExternalOutputDTO> queryHospitalExternal(HospitalExternalQueryInputDTO inputDTO);
```

## 7. 异常与事务
- ❌ 禁止在业务方法中 try-catch 包装整个逻辑
- ✅ **异常直接抛出，由框架统一处理**
- ✅ **写操作使用 `@Transactional(rollbackFor = Exception.class)`**

## 8. 存量代码保护
- ❌ 禁止修改现有 Entity 字段顺序
- ❌ 禁止删除或修改现有 DTO 属性
- ✅ **新增字段从最后一个属性往后新增**

## 9. HQL 查询规范
- ❌ 禁止 `(:ids IS NULL OR id IN (:ids))` - 使用 CollectionUtils.isNotEmpty() 判断后动态拼接
- ❌ 禁止 `WHERE t.id IN (SELECT ...)` 子查询 - 使用 EXISTS 替代
- ❌ 禁止直接 `IN (:ids)` 传入超过 1000 条（Oracle 限制）
- ❌ **禁止使用 `JpaUtils.setMapResult()`** - 必须使用 `RepositoryUtils.createQueryForMap()`
- ❌ **禁止手动 `entityManager.createQuery()` + 手动绑定参数** - 必须使用 `RepositoryUtils`
- ✅ **超 1000 条使用 `BatchProcessingUtils.executeInBatches(ids, 1000, batch -> ...)`**
- ✅ **分页查询使用 `RepositoryUtils.queryPageList()` + `BeanMapperUtils.mapToList()`**
- ✅ **不分页查询使用 `RepositoryUtils.createQueryForMap()` + `BeanMapperUtils.mapToList()`**

```java
// ❌ 错误：手动createQuery + JpaUtils（存量代码常见，禁止模仿！）
Query query = entityManager.createQuery(hql.toString());
bindParameters(query, params);
JpaUtils.setMapResult(query);
List<Map<String, Object>> resultList = query.getResultList();
return BeanMapperUtils.mapToList(resultList, XxxOutputDTO.class);

// ✅ 正确：使用 RepositoryUtils.createQueryForMap（必须使用此模式）
Query query = RepositoryUtils.createQueryForMap(entityManager, hql.toString(), params);
return BeanMapperUtils.mapToList(query.getResultList(), XxxOutputDTO.class);

// ✅ 正确：不分页查询的完整写法
public List<XxxOutputDTO> queryXxx(XxxQueryInputDTO inputDTO) {
    StringBuilder hql = new StringBuilder();
    hql.append("select t.id as xxxId, t.xxxCode as xxxCode, t.xxxName as xxxName ");
    hql.append("from XxxEntity t where t.isDel = 0 ");

    Map<String, Object> params = new HashMap<>();
    // ... 动态拼接条件

    Query query = RepositoryUtils.createQueryForMap(entityManager, hql.toString(), params);
    return BeanMapperUtils.mapToList(query.getResultList(), XxxOutputDTO.class);
}

// ✅ 正确：分页查询的优雅写法
public Pair<Long, List<XxxOutputDTO>> queryXxxList(XxxQueryInputDTO inputDTO) {
    // ... 构建 dataHql, countHql, commonHql, params

    Pair<Long, List<Map<String, Object>>> pair = RepositoryUtils.queryPageList(
        entityManager, pageable, params,
        dataHql.append(commonHql).toString(),
        countHql.append(commonHql).toString());
    return Pair.of(pair.getLeft(), BeanMapperUtils.mapToList(pair.getRight(), XxxOutputDTO.class));
}
```

## 10. 类型规范
- ❌ 禁止原始类型：`List<Map>`、`Pair<Long, List<Map>>`
- ✅ **必须使用泛型**：`List<Map<String, Object>>`
- ❌ **禁止拆分参数**：`queryXxx(List<Long> ids, String keyword)`
- ✅ **使用 DTO 封装入参**：`queryXxx(XxxQueryInputDTO inputDTO)`
- ✅ **自定义 Repository 接口（有 Impl 实现类）必须使用 DTO 入参**：`XxxQueryJpaRepo.queryXxx(XxxQueryInputDTO inputDTO)`
- ✅ **Spring Data JPA 的 JpaRepository 接口使用简单参数**：`findByIdIn(Collection<Long> ids)`、`findByOrgIdAndIsDel(Long orgId, Integer isDel)`

```java
// ❌ 错误：Repository 接口拆分参数（存量代码常见，禁止模仿！）
// 注意：即使现有 Repository 使用拆分参数，新增方法也必须使用 DTO
List<HospitalExternalOutputDTO> queryHospitalExternal(List<Long> orgIds, List<Long> orgTypeCodes, Collection<Long> hospitalSOIDs);

// ✅ 正确：Repository 接口使用 DTO 入参
List<HospitalExternalOutputDTO> queryHospitalExternal(HospitalExternalQueryInputDTO inputDTO);
```

## 11. Endpoint 规范
- ❌ 禁止重复定义 hospitalSOID（同时用 getHospitalSOID() 和 MdmConst.getSoid()）
- ❌ 禁止直接使用未过滤的集合入参
- ❌ 禁止 Endpoint 方法参数缺少 `@Validated` 注解
- ✅ **DTO 有 getHospitalSOID() 直接用，继承 WinRpcRequest 用 MdmConst.getSoid()**
- ✅ **集合入参必须过滤**：`MdmCollectionUtils.filterNullAndDistinct(inputDTO::getOrgIds, inputDTO::setOrgIds);`

## 12. 代码组织
- ❌ 禁止将新增的 `xxxRepository()` 方法放在类末尾或业务方法中间
- ✅ **ServiceFinder 方法放在类开头，常量定义之后，业务方法之前**

## 13. BeanMapperUtils 使用
- ❌ 禁止手动逐字段设置属性：`dto.setXxx(entity.getXxx())`
- ✅ **必须使用 BeanMapperUtils**：
  - 单个对象：`BeanMapperUtils.map(entity, XxxDTO.class)`
  - Map 转对象：`BeanMapperUtils.mapTo(map, XxxDTO.class)`
  - 列表转换：`BeanMapperUtils.mapToList(entities, XxxDTO.class)`
  - 属性合并：`BeanMapperUtils.merge(entity, inputDTO)`

## 14. RepositoryImpl 局部变量提取
- ❌ 禁止多次调用同一个 getter：`inputDTO.getIds()` 出现 2 次以上
- ✅ **方法开头提取局部变量复用**

```java
// ✅ 正确
public List<XxxDTO> queryXxx(XxxQueryInputDTO inputDTO) {
    List<Long> ids = inputDTO.getIds();  // 提取局部变量
    String keyword = inputDTO.getKeyword();

    if (CollectionUtils.isNotEmpty(ids)) {
        hql.append("and t.id in (:ids) ");
        params.put("ids", ids);  // 复用局部变量
    }
}
```

## 15. DTO 联动（equals/hashCode/toString）
- ❌ 禁止新增 DTO 属性后不同步更新 equals/hashCode/toString
- ✅ **三个方法必须包含所有属性**

## 16. 执行控制（防止无限循环）
- ❌ 禁止对同一文件/模式重复搜索超过 2 次
- ❌ 禁止在同一个步骤反复执行相同操作
- ✅ **搜索成功 → 立即读取，继续下一步**
- ✅ **搜索失败 → 用 Grep 搜索代码内容，或直接按模板生成**
- ✅ **单个步骤超过 3 次相同操作 → 停止并询问用户**

## 17. TenancyContext 分层职责与绑定规范
- ❌ **禁止 Service 层重复使用 Controller/Endpoint 已处理的 TenancyContext**
- ❌ **禁止在同步调用链中嵌套 `TenancyContext.getWithSoid`**（Endpoint → Service → Repository 只需 Endpoint 绑定一次）
- ❌ 禁止在异步/线程/线程池执行体中不绑定 `TenancyContext`
- ❌ 禁止在新线程中依赖隐式的 `BizContext` 获取租户
- ✅ **同步调用：Endpoint/Controller 层绑定 TenancyContext，Service 层直接调用 Repository**
- ✅ **异步调用：执行体内必须绑定 `TenancyContext.getWithSoid(() -> {...}, hospitalSOID)`**
- ✅ **无返回值用 `TenancyContext.doWithSoid(() -> {...}, hospitalSOID)`**

```java
// ❌ 错误：Service 层重复 TenancyContext（Controller 已绑定）
// Endpoint
public WinRpcResponse<List<XxxDTO>> queryXxx(InputDTO inputDTO) {
    Long soid = MdmConst.getSoid(inputDTO.getSoid());
    return TenancyContext.getWithSoid(() -> {
        return new WinRpcResponse<>(service.queryXxx(inputDTO));  // 已绑定
    }, soid);
}
// Service（重复绑定！）
public List<XxxDTO> queryXxx(InputDTO inputDTO) {
    return TenancyContext.getWithSoid(() -> {
        return repository.findByIdInAndIsDel(inputDTO.getIds(), 0);
    }, MdmConst.STANDARD_HOSPITAL_SOID);
}

// ✅ 正确：Service 层直接调用 Repository
// Endpoint
public WinRpcResponse<List<XxxDTO>> queryXxx(InputDTO inputDTO) {
    Long soid = MdmConst.getSoid(inputDTO.getSoid());
    return TenancyContext.getWithSoid(() -> {
        return new WinRpcResponse<>(service.queryXxx(inputDTO));
    }, soid);
}
// Service（不再重复绑定）
public List<XxxDTO> queryXxx(InputDTO inputDTO) {
    return repository.findByIdInAndIsDel(inputDTO.getIds(), 0);
}
```

## 18. 异步执行规范
- ❌ 禁止使用 `CompletableFuture.runAsync/supplyAsync`
- ❌ 禁止使用 `Executors.*` 自建线程池执行业务逻辑
- ✅ **必须使用 `CompletableFutureBuilder` 并携带 `hospitalSOID`**

## 19. 分布式 ID 生成
- ❌ 禁止使用 `UUID.randomUUID()` 作为业务主键
- ❌ 禁止自研 Snowflake/IdWorker 等分布式 ID 生成器
- ✅ **必须使用 `DuidAbility.getUid(BizKeys.XXX)`**

## 20. Redis 使用规范
- ❌ 禁止写入 Redis 不设置 TTL（过期时间）
- ❌ 禁止使用 `RedisTemplate`/`Jedis`/`Lettuce` 代替 `RedisAbility`
- ❌ 禁止 TTL 单位错误（**单位是毫秒，不是秒**）
- ✅ **`redisAbility.set(key, value, TimeUnit.HOURS.toMillis(1))`**

## 21. 接口注解规范
- ❌ 禁止使用 Spring 的 `@PostMapping/@GetMapping/@RequestMapping`（RPC 接口）
- ✅ **RPC 接口使用 `@WinPostMapping`**
- ✅ **DTO 字段使用 `@ApiModelProperty(value = "xxx")`**

## 22. AOT 打包原则
- ❌ 禁止使用 `Class.forName(className)` + `Method.invoke` 动态分派
- ❌ 禁止使用 CGLIB/ByteBuddy/动态代理作为业务分派手段
- ❌ 禁止运行时包扫描/子类扫描作为核心发现机制
- ✅ **使用枚举/Map/显式注册进行策略分派**

---

# ⚠️ 存量代码处理规范

**当现有代码与 skill 规范冲突时，必须遵循 skill 规范！**

模型在读取存量代码时可能遇到"坏模式"，这些是历史遗留问题，禁止模仿。

## 禁止模仿的存量代码模式

| 存量代码模式 | 问题 | 正确做法 |
|------------|------|---------|
| Repository 接口拆分参数 | 违反 DTO 封装原则 | 使用 DTO 入参 |
| `JpaUtils.setMapResult()` | 应使用 RepositoryUtils | 使用 `RepositoryUtils.createQueryForMap()` |
| `entityManager.createQuery()` + 手动绑定 | 冗余代码 | 使用 `RepositoryUtils` 封装 |
| 原始类型 `List<Map>` | 缺少泛型 | 使用 `List<Map<String, Object>>` |

## 核心原则

- ❌ **禁止**：看到现有代码使用拆分参数，就跟着用拆分参数
- ❌ **禁止**：看到现有代码使用 `JpaUtils.setMapResult()`，就跟着用
- ✅ **必须**：新增方法严格按照 `references/templates.md` 的模式
- ✅ **必须**：新增方法遵循 skill 22 条禁止事项
- ✅ **必须**：`references/templates.md` 是代码风格的唯一权威来源

**原因**：存量代码可能存在历史包袱，新代码必须符合规范，逐步改善代码质量。

---

# 📋 执行流程

## 步骤1：读取模板
```
必须先 Read references/templates.md
```

⚠️ **重要**：`references/templates.md` 是代码风格的**唯一权威来源**。

- 当现有代码与模板冲突时，**必须遵循模板**
- templates.md 中的模式优先级高于任何存量代码示例
- 即使项目中存在不同的写法，新代码也必须严格按模板生成

## 步骤2：生成前确认（只输出摘要，禁止展示代码）
```
## 生成前确认
- 需求范围：[一句话描述]
- 接口类型：[中台 Endpoint / 前台 Controller]
- 不生成：[不在范围内的事项，无则填"无"]
```

## 步骤3：按模板生成代码
- 严格按 `references/templates.md` 格式
- 遵守所有禁止事项（22条）

## 步骤4：内部检查 + 输出结果

**内部检查（发现问题立即修复，不输出过程）：**

| # | 检查项（与禁止事项一一对应） |
|---|---------------------------|
| 1 | DTO 入参按需求定义，无扩展 |
| 2 | Service 层无 SQL/HQL、无内存过滤、无冗余 if-else Repository 分支 |
| 3 | RpcService 与 Endpoint 同步 |
| 4 | 无未使用的代码、无无意义注释 |
| 5 | 无重复或冲突的 import |
| 6 | Service/Repository 接口有完整 Javadoc |
| 7 | 异常直接抛出、写操作有 @Transactional |
| 8 | 存量代码未破坏 |
| 9 | HQL 查询规范（动态拼接、EXISTS、分批、正确方法） |
| 10 | 类型规范（泛型、DTO 封装、自定义 Repository 接口使用 DTO 入参） |
| 11 | Endpoint 规范（@Validated、hospitalSOID、集合过滤） |
| 12 | ServiceFinder 方法在类开头 |
| 13 | 使用 BeanMapperUtils 转换 |
| 14 | RepositoryImpl 提取局部变量 |
| 15 | DTO 属性同步到 equals/hashCode/toString |
| 16 | 无无限循环 |
| 17 | TenancyContext 分层正确（Service 不重复 Controller 的绑定）、异步执行已绑定 |
| 18 | 异步执行使用 CompletableFutureBuilder（带 soid） |
| 19 | 分布式 ID 使用 DuidAbility |
| 20 | Redis 写入设置 TTL（单位毫秒） |
| 21 | 接口使用 @WinPostMapping，DTO 使用 @ApiModelProperty |
| 22 | 遵循 AOT 原则（无运行时扫描/反射分派） |
| 23 | **存量代码冲突**：新方法未模仿现有"坏模式"（拆分参数、JpaUtils等），严格遵循 templates.md |

**输出结果：**
```
## 代码改动清单

| 文件路径 | 操作 | 说明 |
|---------|------|------|
| `路径/文件名.java` | 新增/修改 | 简要说明 |
```

---

# 📚 完整示例：从需求到代码

## 示例需求

> "帮我写一个查询员工列表的接口，支持按姓名关键字搜索，支持分页"

## 执行过程

### 步骤 1：生成前确认

```
## 生成前确认
- 需求范围：查询员工列表（关键字搜索 + 分页）
- 接口类型：中台 Endpoint
- 不生成：详情查询、批量删除、新增/修改/删除操作
```

### 步骤 2：生成文件清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `EmployeeQueryInputDTO.java` | 新增 | 查询入参 DTO（继承 WinRpcQueryRequest） |
| `EmployeeOutputDTO.java` | 新增 | 查询出参 DTO |
| `EmployeeRpcService.java` | 修改 | 接口新增 queryEmployeeList 方法 |
| `EmployeeEndpointImpl.java` | 修改 | 实现 queryEmployeeList 方法 |
| `EmployeeService.java` | 修改 | 接口新增 queryEmployeeList 方法 |
| `EmployeeServiceImpl.java` | 修改 | 实现 queryEmployeeList 方法 |
| `EmployeeJpaRepoImpl.java` | 修改 | 新增 queryEmployeeList 方法 |

### 步骤 3：核心代码片段

**DTO 入参**：
```java
@ApiModel(value = "EmployeeQueryInputDTO", description = "查询员工列表入参")
public class EmployeeQueryInputDTO extends WinRpcQueryRequest {

    @ApiModelProperty(value = "姓名关键字", name = "keyword")
    private String keyword;

    // getter/setter/equals/hashCode/toString
}
```

**Endpoint 实现**：
```java
@Override
@WinPostMapping(path = ApiPathConst.API_QUERY_EMPLOYEE_LIST)
@ApiOperation(value = "查询员工列表")
@WinningApiInfo(id = "90001", apiVersion = "v1", ...)
public WinRpcResponse<List<EmployeeOutputDTO>> queryEmployeeList(
        @Validated @RequestBody EmployeeQueryInputDTO inputDTO) {
    Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
    return TenancyContext.getWithSoid(() -> {
        return employeeService().queryEmployeeList(inputDTO);
    }, hospitalSOID);
}
```

**Service 实现**：
```java
@Override
public WinRpcResponse<List<EmployeeOutputDTO>> queryEmployeeList(EmployeeQueryInputDTO queryInputDTO) {
    Pair<Long, List<EmployeeOutputDTO>> result = employeeJpaRepoImpl().queryEmployeeList(queryInputDTO);
    return new WinRpcResponse<>(result.getRight(), result.getLeft());
}
```

**Repository 实现**：
```java
public Pair<Long, List<EmployeeOutputDTO>> queryEmployeeList(EmployeeQueryInputDTO inputDTO) {
    String keyword = inputDTO.getKeyword();  // 提取局部变量
    Collection<Long> hospitalSOIDs = MdmConst.getSoids(inputDTO.getSoid());

    StringBuilder dataHql = new StringBuilder();
    dataHql.append("select t.id as employeeId, t.employeeName as employeeName ");
    StringBuilder countHql = new StringBuilder();
    countHql.append("select count(t.id) ");

    StringBuilder commonHql = new StringBuilder();
    commonHql.append("from EmployeeEntity t where t.isDel = 0 and t.hospitalSOID in (:hospitalSOIDs) ");

    Map<String, Object> params = new HashMap<>(4);
    params.put("hospitalSOIDs", hospitalSOIDs);

    if (StringUtils.isNotBlank(keyword)) {
        commonHql.append(" and t.employeeName like :keyword ");
        params.put("keyword", "%" + keyword + "%");
    }

    Pageable pageable = inputDTO.getQueryPageType() == QueryPageType.ALL
        ? Pageable.unpaged()
        : PageRequest.of(inputDTO.getPageNo(), inputDTO.getPageSize());

    Pair<Long, List<Map<String, Object>>> pair = RepositoryUtils.queryPageList(
        entityManager, pageable, params,
        dataHql.append(commonHql).toString(),
        countHql.append(commonHql).toString());

    return Pair.of(pair.getLeft(), BeanMapperUtils.mapToList(pair.getRight(), EmployeeOutputDTO.class));
}
```

### 步骤 4：验证清单

| # | 检查项 | 状态 |
|---|--------|------|
| 1 | DTO 入参只有 keyword，无扩展字段 | ✅ |
| 2 | Service 层无 HQL，调用 Repository | ✅ |
| 3 | RpcService 与 Endpoint 方法签名一致 | ✅ |
| 6 | Repository 接口有 Javadoc | ✅ |
| 11 | Endpoint 有 @Validated、正确获取 hospitalSOID | ✅ |
| 13 | 使用 BeanMapperUtils.mapToList() | ✅ |
| 14 | keyword 提取为局部变量 | ✅ |
| 17 | Endpoint 绑定 TenancyContext，Service 不重复 | ✅ |
| 21 | RPC 接口使用 @WinPostMapping | ✅ |

---

# 快速参考

## 查询方式决策树

```
开始
  │
  ├─ 查询条件是否全部必填？
  │   ├─ 是（所有条件必填）─┬─ 条件数量 ≤ 2？
  │   │                    ├─ 是 → JpaRepository 方法命名查询
  │   │                    │       例：findByIdInAndOrgIdAndIsDel(ids, orgId, 0)
  │   │                    │       ⚠️ 注意：IN 条件传 null/空集合会报错！
  │   │                    │
  │   │                    └─ 否 → RepositoryImpl + HQL
  │   │
  │   └─ 否（有条件可选）→ RepositoryImpl + HQL 动态拼接
  │                        使用 CollectionUtils.isNotEmpty() 判断后拼接
  │
  └─ 是否跨表/复杂关联？
      ├─ 是 → RepositoryImpl + HQL JOIN
      │
      └─ 否 → 继续判断条件是否必填
```

**快速选择表**：

| 场景 | 推荐方式 | 示例 |
|------|---------|------|
| **必填**条件 ≤ 2 | JpaRepository | `findByIdInAndOrgIdAndIsDel(ids, orgId, 0)` |
| **必填**条件 > 2 | RepositoryImpl | HQL 拼接多条件 |
| **可选**条件（任意数量） | RepositoryImpl | `if (isNotEmpty) hql.append(...)` |
| 分页查询 | RepositoryImpl | `RepositoryUtils.queryPageList()` |
| 跨表关联 | RepositoryImpl | HQL JOIN 或子查询 |

> **关键区别**：条件是"必填"还是"可选"决定了使用哪种方式，而不是单纯看条件数量。

## 前台 vs 中台

| 特性 | 前台 Controller | 中台 Endpoint |
|------|----------------|---------------|
| 返回类型 | `WinMvcResponse` | `WinRpcResponse` |
| 路径前缀 | `V1_BASE_APP_CONTEXT` | `V1_BASE_OPEN_CONTEXT` |
| tags | "基础配置-前台-xxx" | "基础配置-中台-xxx" |
| 目录 | `controller/{业务}/controller/` | `controller/{业务}/rest/` |

## 核心原则

| 原则 | 说明 |
|------|------|
| 多租户隔离 | 所有查询包含 hospitalSOID 过滤 |
| 动态服务查找 | `ServiceFinder.find(XxxService.class)` |
| 数据源切换 | `TenancyContext.getWithSoid(() -> {...}, hospitalSOID)` |
| 职责分离 | JpaRepository 基础 CRUD，RepositoryImpl 复杂查询，Service 业务逻辑 |

## 项目信息

- **项目**: winning-winex-basic-frame
- **技术栈**: Java 1.8 + Spring Boot 1.5.8 + JPA/Hibernate + Feign + OAuth2
- **领域**: 医疗卫生信息系统主数据管理

---

## ⚠️ 修改本 Skill 时的注意事项

修改此 skill 时，必须遵守以下原则，避免引入问题：

### 1. 遵守本 skill 自身的规则

**新增的代码示例必须符合本 skill 的规范：**

| 规则 | 常见违规 | 正确做法 |
|------|----------|----------|
| #14 局部变量提取 | `inputDTO.getIds()` 多次调用 | 开头提取 `List<Long> ids = inputDTO.getIds();` |
| #5 导入规范 | 漏写 import 或重复 import | 检查现有 import 后再添加 |
| #6 Javadoc | 新增方法无注释 | 必须包含描述 + @param + @return |

### 2. 保留有价值的现有内容

- **不要删除错误示例**：`❌ 错误` 的示例是重要的反面教材
- **合并而非替换**：新增内容应与现有内容共存，不是覆盖
- **保持结构一致**：`❌ 错误` → `✅ 正确` 的模式要延续

### 3. 修改后自检清单

完成修改后，逐项检查：

- [ ] 新增的代码示例是否遵守 #14（局部变量提取）？
- [ ] 是否删除了原有的错误/正确示例？（不应删除）
- [ ] 禁止事项数量是否与检查表数量一致？
- [ ] 新增规则是否有对应的检查项？

---

## Reference 文件

| 文件 | 用途 |
|------|------|
| `references/templates.md` | 代码模板（生成时必须先阅读） |
| `references/validations.md` | 验证规则（生成后检查用） |
| `references/akso-guidelines.md` | AKSO 框架补充规则（现有规则未覆盖的场景） |
