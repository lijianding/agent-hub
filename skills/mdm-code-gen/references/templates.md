# 代码模板参考

本文件包含所有代码生成模板，当执行 `/mdm-code-gen` 命令时按需查阅。

> **重要**：生成代码前必须先阅读 Skill.md 中的禁止事项（22条），确保生成的代码符合规范。

---

## 目录

1. [变量说明](#变量说明)
2. [RPC服务接口模板](#rpc服务接口模板)
3. [Endpoint实现模板](#endpoint实现模板)
4. [DTO模板](#dto模板)
5. [Entity模板](#entity模板)
6. [Repository模板](#repository模板)
7. [Service接口模板](#service接口模板)
8. [ServiceImpl模板](#serviceimpl模板)
9. [ApiPathConst模板](#apipathconst模板)
10. [前台Controller模板](#前台controller模板)
11. [前台MasService接口模板](#前台masservice接口模板)
12. [前台MasServiceImpl模板](#前台masserviceimpl模板)
13. [前台ApiConstant模板](#前台apiconstant模板)
14. [前台ApiNoConstant模板](#前台apinoconstant模板)
15. [字段类型映射表](#字段类型映射表)

---

## 变量说明

生成代码时替换以下占位符：

| 变量 | 说明 | 示例值 |
|------|------|--------|
| `{ModuleName}` | 模块名（小写） | `orgemp` |
| `{BusinessName}` | 业务名（首字母大写） | `Employee` |
| `{businessName}` | 业务名（首字母小写） | `employee` |
| `{TableName}` | 数据库表名 | `EMPLOYEE_INFO` |
| `{ApiId}` | API 编号 | `90001` |
| `{Date}` | 当前日期 | `2024-01-01` |

---

## RPC服务接口模板

**文件位置**：`winning-mdm-{模块名}-api/src/main/java/com/winning/business/mdm/{业务}/api/XxxRpcService.java`

```java
package com.winning.business.mdm.xxx.api;

import com.winning.base.akso.rpc.WinRpcResponse;
import com.winning.base.akso.tie.ApiTie;
import com.winning.base.akso.tie.Domain;
import com.winning.base.akso.tie.Ties;
import com.winning.business.mdm.xxx.constant.ApiPathConst;
import com.winning.business.mdm.xxx.dto.XxxOutputDTO;
import com.winning.business.mdm.xxx.dto.XxxQueryInputDTO;
import com.winning.business.mdm.xxx.dto.XxxSaveInputDTO;
import com.winning.business.mdm.xxx.dto.XxxDeleteInputDTO;
import com.winning.base.akso.rpc.rest.annotation.WinPostMapping;
import com.winning.util.soid.MdmConst;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.RequestBody;

import java.util.List;

@FeignClient(MdmConst.REGISTRY_SERVICE_NAME)
@ApiTie(value = Ties.MDS, domain = Domain.MDM)
public interface XxxRpcService {

    @WinPostMapping(path = ApiPathConst.API_QUERY_XXX_LIST)
    WinRpcResponse<List<XxxOutputDTO>> queryXxxList(@RequestBody XxxQueryInputDTO inputDTO);

    @WinPostMapping(path = ApiPathConst.API_SAVE_XXX)
    WinRpcResponse<Long> saveXxx(@RequestBody XxxSaveInputDTO inputDTO);

    @WinPostMapping(path = ApiPathConst.API_UPDATE_XXX)
    WinRpcResponse<Void> updateXxx(@RequestBody XxxSaveInputDTO inputDTO);

    @WinPostMapping(path = ApiPathConst.API_DELETE_XXX_BY_ID)
    WinRpcResponse<Void> deleteXxxById(@RequestBody XxxDeleteInputDTO inputDTO);
}
```

---

## Endpoint实现模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/controller/{业务}/rest/XxxEndpointImpl.java`

```java
package com.winning.xxx.mdm.controller.{业务}.rest;

import com.winning.base.akso.rpc.WinRpcResponse;
import com.winning.base.akso.rpc.rest.annotation.WinPostMapping;
import com.winning.base.akso.swagger.info.ApiStatus;
import com.winning.base.akso.swagger.info.WinningApiInfo;
import com.winning.base.akso.utils.tenancy.TenancyContext;
import com.winning.business.mdm.xxx.api.XxxRpcService;
import com.winning.business.mdm.xxx.constant.ApiPathConst;
import com.winning.business.mdm.xxx.dto.*;
import com.winning.service.core.ServiceFinder;
import com.winning.util.soid.MdmConst;
import com.winning.util.MdmCollectionUtils;
import com.winning.xxx.mdm.service.{业务}.internal.XxxService;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@Api(tags = {"基础配置-中台-xxx"})
@RestController
public class XxxEndpointImpl implements XxxRpcService {

    protected XxxService xxxService() {
        return ServiceFinder.find(XxxService.class);
    }

    @Override
    @WinPostMapping(path = ApiPathConst.API_QUERY_XXX_LIST)
    @ApiOperation(value = "查询xxx列表")
    @WinningApiInfo(id = "90001", apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinRpcResponse<List<XxxOutputDTO>> queryXxxList(@Validated @RequestBody XxxQueryInputDTO inputDTO) {
        MdmCollectionUtils.filterNullAndDistinct(inputDTO::getXxxIds, inputDTO::setXxxIds);

        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        return TenancyContext.getWithSoid(() -> {
            return xxxService().queryXxxList(inputDTO);
        }, hospitalSOID);
    }

    @Override
    @WinPostMapping(path = ApiPathConst.API_SAVE_XXX)
    @ApiOperation(value = "保存xxx")
    @WinningApiInfo(id = "90002", apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinRpcResponse<Long> saveXxx(@Validated @RequestBody XxxSaveInputDTO inputDTO) {
        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        return TenancyContext.getWithSoid(() -> {
            Long id = xxxService().saveXxx(inputDTO);
            return new WinRpcResponse<>(id);
        }, hospitalSOID);
    }

    @Override
    @WinPostMapping(path = ApiPathConst.API_UPDATE_XXX)
    @ApiOperation(value = "更新xxx")
    @WinningApiInfo(id = "90003", apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinRpcResponse<Void> updateXxx(@Validated @RequestBody XxxSaveInputDTO inputDTO) {
        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        return TenancyContext.getWithSoid(() -> {
            xxxService().updateXxx(inputDTO);
            return new WinRpcResponse<>();
        }, hospitalSOID);
    }

    @Override
    @WinPostMapping(path = ApiPathConst.API_DELETE_XXX_BY_ID)
    @ApiOperation(value = "根据ID删除xxx")
    @WinningApiInfo(id = "90004", apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinRpcResponse<Void> deleteXxxById(@Validated @RequestBody XxxDeleteInputDTO inputDTO) {
        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        return TenancyContext.getWithSoid(() -> {
            xxxService().deleteXxxById(inputDTO);
            return new WinRpcResponse<>();
        }, hospitalSOID);
    }
}
```

---

## DTO模板

### QueryInputDTO

```java
package com.winning.business.mdm.xxx.dto;

import com.winning.base.akso.rpc.WinRpcQueryRequest;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import javax.validation.constraints.*;
import java.util.List;
import java.util.Objects;

@ApiModel(value = "XxxQueryInputDTO", description = "查询xxx列表的入参")
public class XxxQueryInputDTO extends WinRpcQueryRequest {

    @Size(max = 500, message = "xxx标识列表不能超过500个")
    @ApiModelProperty(value = "xxx标识列表（最大500个）", example = "[1234,3456]", name = "xxxIds")
    private List<Long> xxxIds;

    @ApiModelProperty(value = "关键字", example = "张三", name = "keyword")
    private String keyword;

    public XxxQueryInputDTO() {}
    public List<Long> getXxxIds() { return xxxIds; }
    public void setXxxIds(List<Long> xxxIds) { this.xxxIds = xxxIds; }
    public String getKeyword() { return keyword; }
    public void setKeyword(String keyword) { this.keyword = keyword; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        if (!super.equals(o)) return false;
        XxxQueryInputDTO that = (XxxQueryInputDTO) o;
        return Objects.equals(xxxIds, that.xxxIds) && Objects.equals(keyword, that.keyword);
    }
    @Override
    public int hashCode() { return Objects.hash(super.hashCode(), xxxIds, keyword); }
    @Override
    public String toString() { return "XxxQueryInputDTO{xxxIds=" + xxxIds + ", keyword='" + keyword + "'}"; }
}
```

### SaveInputDTO

```java
package com.winning.business.mdm.xxx.dto;

import com.winning.base.akso.rpc.WinRpcRequest;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import javax.validation.constraints.NotBlank;
import java.util.Objects;

@ApiModel(value = "XxxSaveInputDTO", description = "保存xxx的入参")
public class XxxSaveInputDTO extends WinRpcRequest {

    @ApiModelProperty(value = "xxx标识（更新时必填）", name = "id")
    private Long id;

    @NotBlank(message = "xxx编码不能为空")
    @ApiModelProperty(value = "xxx编码", name = "xxxCode", required = true)
    private String xxxCode;

    @NotBlank(message = "xxx名称不能为空")
    @ApiModelProperty(value = "xxx名称", name = "xxxName", required = true)
    private String xxxName;

    public XxxSaveInputDTO() {}
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getXxxCode() { return xxxCode; }
    public void setXxxCode(String xxxCode) { this.xxxCode = xxxCode; }
    public String getXxxName() { return xxxName; }
    public void setXxxName(String xxxName) { this.xxxName = xxxName; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        if (!super.equals(o)) return false;
        XxxSaveInputDTO that = (XxxSaveInputDTO) o;
        return Objects.equals(id, that.id) && Objects.equals(xxxCode, that.xxxCode) && Objects.equals(xxxName, that.xxxName);
    }
    @Override
    public int hashCode() { return Objects.hash(super.hashCode(), id, xxxCode, xxxName); }
    @Override
    public String toString() { return "XxxSaveInputDTO{id=" + id + ", xxxCode='" + xxxCode + "', xxxName='" + xxxName + "'}"; }
}
```

### DeleteInputDTO

```java
package com.winning.business.mdm.xxx.dto;

import com.winning.base.akso.rpc.WinRpcRequest;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import javax.validation.constraints.NotNull;
import java.util.Objects;

@ApiModel(value = "XxxDeleteInputDTO", description = "删除xxx的入参")
public class XxxDeleteInputDTO extends WinRpcRequest {

    @NotNull(message = "id不能为空")
    @ApiModelProperty(value = "xxx标识", name = "id", required = true)
    private Long id;

    public XxxDeleteInputDTO() {}
    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        if (!super.equals(o)) return false;
        XxxDeleteInputDTO that = (XxxDeleteInputDTO) o;
        return Objects.equals(id, that.id);
    }
    @Override
    public int hashCode() { return Objects.hash(super.hashCode(), id); }
    @Override
    public String toString() { return "XxxDeleteInputDTO{id=" + id + "}"; }
}
```

### OutputDTO

```java
package com.winning.business.mdm.xxx.dto;

import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import java.util.Objects;

@ApiModel(value = "XxxOutputDTO", description = "查询xxx的出参")
public class XxxOutputDTO {

    @ApiModelProperty(value = "xxx标识", name = "xxxId")
    private Long xxxId;

    @ApiModelProperty(value = "xxx编码", name = "xxxCode")
    private String xxxCode;

    @ApiModelProperty(value = "xxx名称", name = "xxxName")
    private String xxxName;

    public XxxOutputDTO() {}
    public Long getXxxId() { return xxxId; }
    public void setXxxId(Long xxxId) { this.xxxId = xxxId; }
    public String getXxxCode() { return xxxCode; }
    public void setXxxCode(String xxxCode) { this.xxxCode = xxxCode; }
    public String getXxxName() { return xxxName; }
    public void setXxxName(String xxxName) { this.xxxName = xxxName; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        XxxOutputDTO that = (XxxOutputDTO) o;
        return Objects.equals(xxxId, that.xxxId) && Objects.equals(xxxCode, that.xxxCode) && Objects.equals(xxxName, that.xxxName);
    }
    @Override
    public int hashCode() { return Objects.hash(xxxId, xxxCode, xxxName); }
    @Override
    public String toString() { return "XxxOutputDTO{xxxId=" + xxxId + ", xxxCode='" + xxxCode + "', xxxName='" + xxxName + "'}"; }
}
```

---

## Entity模板

**文件位置**：`winning-mdm-{模块名}-common/src/main/java/com/winning/{模块}/mdm/common/entity/XxxEntity.java`

```java
package com.winning.xxx.mdm.common.entity;

import com.winning.entity.BaseEntity;
import javax.persistence.*;
import java.util.Objects;

@Entity
@Table(name = "TABLE_NAME")
public class XxxEntity extends BaseEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "ID")
    private Long id;

    @Column(name = "XXX_CODE")
    private String xxxCode;

    @Column(name = "XXX_NAME")
    private String xxxName;

    public XxxEntity() {}

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getXxxCode() { return xxxCode; }
    public void setXxxCode(String xxxCode) { this.xxxCode = xxxCode; }
    public String getXxxName() { return xxxName; }
    public void setXxxName(String xxxName) { this.xxxName = xxxName; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        XxxEntity that = (XxxEntity) o;
        return Objects.equals(id, that.id) && Objects.equals(xxxCode, that.xxxCode) && Objects.equals(xxxName, that.xxxName);
    }

    @Override
    public int hashCode() { return Objects.hash(id, xxxCode, xxxName); }

    @Override
    public String toString() { return "XxxEntity{id=" + id + ", xxxCode='" + xxxCode + "', xxxName='" + xxxName + "'}"; }
}
```

---

## Repository模板

### JpaRepository 接口

**文件位置**：`winning-mdm-{模块名}-common/src/main/java/com/winning/{模块}/mdm/common/repository/XxxJpaRepository.java`

```java
package com.winning.xxx.mdm.common.repository;

import com.winning.xxx.mdm.common.entity.XxxEntity;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.stereotype.Repository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

@Repository
public interface XxxJpaRepository extends JpaRepository<XxxEntity, Long>, JpaSpecificationExecutor<XxxEntity> {

    /**
     * 根据ID和医院SOID集合查询实体
     *
     * @param id 实体标识
     * @param hospitalSOIDs 医院SOID集合
     * @return 实体对象（Optional）
     */
    Optional<XxxEntity> findByIdAndHospitalSOIDIn(Long id, Collection<Long> hospitalSOIDs);

    /**
     * 根据ID集合查询实体列表
     *
     * @param ids 实体标识集合
     * @return 实体列表
     */
    List<XxxEntity> findByIdIn(Collection<Long> ids);
}
```

### 自定义 Repository 接口

**文件位置**：`winning-mdm-{模块名}-common/src/main/java/com/winning/{模块}/mdm/common/repository/XxxQueryJpaRepo.java`

```java
package com.winning.xxx.mdm.common.repository;

import com.winning.business.mdm.xxx.dto.XxxOutputDTO;
import com.winning.business.mdm.xxx.dto.XxxQueryInputDTO;
import com.winning.pts.utils.base.type.Pair;

import java.util.List;

/**
 * xxx查询 Repository
 */
public interface XxxQueryJpaRepo {

    /**
     * 分页查询xxx列表
     *
     * @param queryInputDTO 查询入参
     * @return 分页结果
     */
    Pair<Long, List<XxxOutputDTO>> queryXxxList(XxxQueryInputDTO queryInputDTO);

    /**
     * 根据条件查询xxx列表（不分页）
     *
     * @param inputDTO 查询入参
     * @return xxx列表
     */
    List<XxxOutputDTO> queryXxx(XxxQueryInputDTO inputDTO);
}
```

### RepositoryImpl 实现类

**文件位置**：`winning-mdm-{模块名}-common/src/main/java/com/winning/{模块}/mdm/common/repository/impl/XxxJpaRepoImpl.java`

```java
package com.winning.xxx.mdm.common.repository.impl;

import com.winning.base.akso.rpc.QueryPageType;
import com.winning.business.mdm.xxx.dto.XxxOutputDTO;
import com.winning.business.mdm.xxx.dto.XxxQueryInputDTO;
import com.winning.pts.utils.base.type.Pair;
import org.apache.commons.collections4.CollectionUtils;
import com.winning.util.BeanMapperUtils;
import com.winning.util.RepositoryUtils;
import com.winning.util.soid.MdmConst;
import org.apache.commons.lang3.StringUtils;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Repository;

import javax.persistence.EntityManager;
import javax.persistence.PersistenceContext;
import javax.persistence.Query;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Repository
public class XxxJpaRepoImpl {

    @PersistenceContext(unitName = "primaryPersistenceUnit")
    private EntityManager entityManager;

    /**
     * 分页查询xxx列表
     *
     * @param inputDTO 查询入参
     * @return 分页结果
     */
    public Pair<Long, List<XxxOutputDTO>> queryXxxList(XxxQueryInputDTO inputDTO) {
        // 提取局部变量复用
        List<Long> xxxIds = inputDTO.getXxxIds();
        String keyword = inputDTO.getKeyword();
        Collection<Long> hospitalSOIDs = MdmConst.getSoids(inputDTO.getSoid());

        StringBuilder dataHql = new StringBuilder();
        dataHql.append("select t.id as xxxId, t.xxxCode as xxxCode, t.xxxName as xxxName, ");
        dataHql.append("t.createdAt as createdAt, t.modifiedAt as modifiedAt ");

        StringBuilder countHql = new StringBuilder();
        countHql.append("select count(t.id) as total ");

        StringBuilder commonHql = new StringBuilder();
        commonHql.append("from XxxEntity t where t.isDel = 0 and t.hospitalSOID in (:hospitalSOIDs) ");

        Map<String, Object> params = new HashMap<>(8);
        params.put("hospitalSOIDs", hospitalSOIDs);

        if (CollectionUtils.isNotEmpty(xxxIds)) {
            commonHql.append(" and t.id in (:ids) ");
            params.put("ids", xxxIds);
        }

        if (StringUtils.isNotBlank(keyword)) {
            commonHql.append(" and (t.xxxCode like :keyword or t.xxxName like :keyword) ");
            params.put("keyword", "%" + keyword + "%");
        }

        Pageable pageable = inputDTO.getQueryPageType() == QueryPageType.ALL ? Pageable.unpaged() :
                PageRequest.of(inputDTO.getPageNo(), inputDTO.getPageSize());

        Pair<Long, List<Map<String, Object>>> pair = RepositoryUtils.queryPageList(
                entityManager, pageable, params,
                dataHql.append(commonHql).toString(),
                countHql.append(commonHql).toString());
        return Pair.of(pair.getLeft(), BeanMapperUtils.mapToList(pair.getRight(), XxxOutputDTO.class));
    }

    /**
     * 根据ID查询xxx详情
     *
     * @param id xxx标识
     * @param hospitalSOIDs 医院SOID集合
     * @return xxx详情
     */
    public XxxOutputDTO queryXxxById(Long id, Collection<Long> hospitalSOIDs) {
        StringBuilder dataHql = new StringBuilder();
        dataHql.append("select t.id as xxxId, t.xxxCode as xxxCode, t.xxxName as xxxName ");
        dataHql.append("from XxxEntity t where t.isDel = 0 and t.id = :id and t.hospitalSOID in (:hospitalSOIDs) ");

        Map<String, Object> params = new HashMap<>(4);
        params.put("id", id);
        params.put("hospitalSOIDs", hospitalSOIDs);

        Query query = RepositoryUtils.createQueryForMap(entityManager, dataHql.toString(), params);
        List<Map<String, Object>> list = query.getResultList();
        if (CollectionUtils.isEmpty(list)) {
            return null;
        }
        return BeanMapperUtils.mapTo(list.get(0), XxxOutputDTO.class);
    }

    /**
     * 根据条件查询xxx列表（不分页）
     *
     * @param inputDTO 查询入参
     * @return xxx列表
     */
    public List<XxxOutputDTO> queryXxx(XxxQueryInputDTO inputDTO) {
        // 提取局部变量复用
        List<Long> xxxIds = inputDTO.getXxxIds();
        String keyword = inputDTO.getKeyword();
        Collection<Long> hospitalSOIDs = MdmConst.getSoids(inputDTO.getSoid());

        StringBuilder hql = new StringBuilder();
        hql.append("select t.id as xxxId, t.xxxCode as xxxCode, t.xxxName as xxxName ");
        hql.append("from XxxEntity t where t.isDel = 0 and t.hospitalSOID in (:hospitalSOIDs) ");

        Map<String, Object> params = new HashMap<>(8);
        params.put("hospitalSOIDs", hospitalSOIDs);

        if (CollectionUtils.isNotEmpty(xxxIds)) {
            hql.append(" and t.id in (:ids) ");
            params.put("ids", xxxIds);
        }

        if (StringUtils.isNotBlank(keyword)) {
            hql.append(" and (t.xxxCode like :keyword or t.xxxName like :keyword) ");
            params.put("keyword", "%" + keyword + "%");
        }

        hql.append(" order by t.id ");

        Query query = RepositoryUtils.createQueryForMap(entityManager, hql.toString(), params);
        return BeanMapperUtils.mapToList(query.getResultList(), XxxOutputDTO.class);
    }
}
```

---

## Service接口模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/service/{业务}/internal/XxxService.java`

```java
package com.winning.xxx.mdm.service.xxx.internal;

import com.winning.base.akso.rpc.WinRpcResponse;
import com.winning.business.mdm.xxx.dto.*;
import java.util.List;

public interface XxxService {

    /**
     * 查询xxx列表
     *
     * @param queryInputDTO 查询入参
     * @return xxx列表数据
     */
    WinRpcResponse<List<XxxOutputDTO>> queryXxxList(XxxQueryInputDTO queryInputDTO);

    /**
     * 保存xxx
     *
     * @param inputDTO 保存入参
     * @return 保存后的xxx标识
     */
    Long saveXxx(XxxSaveInputDTO inputDTO);

    /**
     * 更新xxx
     *
     * @param inputDTO 更新入参
     */
    void updateXxx(XxxSaveInputDTO inputDTO);

    /**
     * 根据ID删除xxx
     *
     * @param inputDTO 删除入参
     */
    void deleteXxxById(XxxDeleteInputDTO inputDTO);
}
```

---

## ServiceImpl模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/service/{业务}/internal/impl/XxxServiceImpl.java`

```java
package com.winning.xxx.mdm.service.xxx.internal.impl;

import com.winning.base.akso.exception.BizException;
import com.winning.base.akso.rpc.WinRpcResponse;
import com.winning.business.mdm.xxx.dto.*;
import com.winning.pts.utils.base.type.Pair;
import com.winning.service.core.ServiceFinder;
import com.winning.util.BeanMapperUtils;
import com.winning.factories.EntityFactory;
import com.winning.util.soid.MdmConst;
import com.winning.xxx.mdm.common.entity.XxxEntity;
import com.winning.xxx.mdm.common.repository.XxxJpaRepository;
import com.winning.xxx.mdm.common.repository.impl.XxxJpaRepoImpl;
import com.winning.xxx.mdm.service.xxx.internal.XxxService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Collection;
import java.util.Date;
import java.util.List;

@Service
public class XxxServiceImpl implements XxxService {

    private XxxJpaRepository xxxJpaRepository() { return ServiceFinder.find(XxxJpaRepository.class); }
    private XxxJpaRepoImpl xxxJpaRepoImpl() { return ServiceFinder.find(XxxJpaRepoImpl.class); }

    @Override
    public WinRpcResponse<List<XxxOutputDTO>> queryXxxList(XxxQueryInputDTO queryInputDTO) {
        Pair<Long, List<XxxOutputDTO>> result = xxxJpaRepoImpl().queryXxxList(queryInputDTO);
        return new WinRpcResponse<>(result.getRight(), result.getLeft());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Long saveXxx(XxxSaveInputDTO inputDTO) {
        if (inputDTO == null) {
            throw new BizException("入参不能为空");
        }

        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());

        XxxEntity entity;
        if (inputDTO.getId() == null) {
            entity = BeanMapperUtils.map(inputDTO, XxxEntity.class);
            entity.setHospitalSOID(hospitalSOID);
            EntityFactory.autowireBaseInfoForEntity(entity);
        } else {
            entity = xxxJpaRepository()
                .findByIdAndHospitalSOIDIn(inputDTO.getId(), MdmConst.getSoids(hospitalSOID))
                .orElseThrow(() -> new BizException("数据不存在或无权限"));
            BeanMapperUtils.merge(entity, inputDTO);
            entity.setModifiedAt(new Date());
        }
        XxxEntity savedEntity = xxxJpaRepository().save(entity);
        return savedEntity.getId();
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void updateXxx(XxxSaveInputDTO inputDTO) {
        if (inputDTO == null || inputDTO.getId() == null) {
            throw new BizException("入参或ID不能为空");
        }

        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        XxxEntity entity = xxxJpaRepository()
            .findByIdAndHospitalSOIDIn(inputDTO.getId(), MdmConst.getSoids(hospitalSOID))
            .orElseThrow(() -> new BizException("数据不存在或无权限"));

        BeanMapperUtils.merge(entity, inputDTO);
        entity.setModifiedAt(new Date());
        xxxJpaRepository().save(entity);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteXxxById(XxxDeleteInputDTO inputDTO) {
        if (inputDTO == null || inputDTO.getId() == null) {
            throw new BizException("入参或ID不能为空");
        }

        Long hospitalSOID = MdmConst.getSoid(inputDTO.getSoid());
        XxxEntity entity = xxxJpaRepository()
            .findByIdAndHospitalSOIDIn(inputDTO.getId(), MdmConst.getSoids(hospitalSOID))
            .orElseThrow(() -> new BizException("数据不存在或无权限"));

        entity.setIsDel(1);
        entity.setModifiedAt(new Date());
        xxxJpaRepository().save(entity);
    }
}
```

---

## ApiPathConst模板

**文件位置**：`winning-mdm-{模块名}-api/src/main/java/com/winning/business/mdm/{业务}/constant/ApiPathConst.java`

```java
package com.winning.business.mdm.xxx.constant;

import com.winning.constant.VersionConst;

public final class ApiPathConst {

    private ApiPathConst() {}

    public static final String API_QUERY_XXX_LIST = VersionConst.V1_BASE_OPEN_CONTEXT + "/xxx/query/list";
    public static final String API_SAVE_XXX = VersionConst.V1_BASE_OPEN_CONTEXT + "/xxx/save";
    public static final String API_UPDATE_XXX = VersionConst.V1_BASE_OPEN_CONTEXT + "/xxx/update";
    public static final String API_DELETE_XXX_BY_ID = VersionConst.V1_BASE_OPEN_CONTEXT + "/xxx/delete/by_id";
}
```

---

## 前台Controller模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/controller/{业务}/controller/XxxController.java`

```java
package com.winning.xxx.mdm.controller.xxx.controller;

import com.winning.base.akso.mvc.WinMvcResponse;
import com.winning.base.akso.rpc.rest.annotation.WinPostMapping;
import com.winning.base.akso.swagger.info.ApiStatus;
import com.winning.base.akso.swagger.info.WinningApiInfo;
import com.winning.business.mdm.xxx.dto.*;
import com.winning.xxx.mdm.controller.xxx.controller.constant.ApiConstant;
import com.winning.xxx.mdm.controller.xxx.controller.constant.ApiNoConstant;
import com.winning.xxx.mdm.service.xxx.internal.XxxMasService;
import com.winning.service.core.ServiceFinder;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import java.util.List;

@Api(tags = {"基础配置-前台-xxx"})
@RestController
public class XxxController {

    protected XxxMasService initializeXxxMasService() { return ServiceFinder.find(XxxMasService.class); }

    @WinPostMapping(path = ApiConstant.API_QUERY_XXX_LIST)
    @ApiOperation(value = "查询xxx列表")
    @WinningApiInfo(id = ApiNoConstant.API_XXX_001, apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinMvcResponse<List<XxxOutputDTO>> queryXxxList(@Validated @RequestBody XxxQueryInputDTO inputDTO) {
        List<XxxOutputDTO> list = initializeXxxMasService().queryXxxList(inputDTO);
        return new WinMvcResponse<>(list);
    }

    @WinPostMapping(path = ApiConstant.API_SAVE_XXX)
    @ApiOperation(value = "保存xxx")
    @WinningApiInfo(id = ApiNoConstant.API_XXX_002, apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinMvcResponse<Long> saveXxx(@Validated @RequestBody XxxSaveInputDTO inputDTO) {
        Long id = initializeXxxMasService().saveXxx(inputDTO);
        return new WinMvcResponse<>(id);
    }

    @WinPostMapping(path = ApiConstant.API_UPDATE_XXX)
    @ApiOperation(value = "更新xxx")
    @WinningApiInfo(id = ApiNoConstant.API_XXX_003, apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinMvcResponse<Void> updateXxx(@Validated @RequestBody XxxSaveInputDTO inputDTO) {
        initializeXxxMasService().updateXxx(inputDTO);
        return new WinMvcResponse<>();
    }

    @WinPostMapping(path = ApiConstant.API_DELETE_XXX_BY_ID)
    @ApiOperation(value = "根据ID删除xxx")
    @WinningApiInfo(id = ApiNoConstant.API_XXX_004, apiVersion = "v1", sinceVersion = "1.0.0",
                    createdAt = "2024-01-01", updatedAt = "2024-01-01", apiStatus = ApiStatus.DONE)
    public WinMvcResponse<Void> deleteXxxById(@Validated @RequestBody XxxDeleteInputDTO inputDTO) {
        initializeXxxMasService().deleteXxxById(inputDTO);
        return new WinMvcResponse<>();
    }
}
```

---

## 前台MasService接口模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/service/{业务}/internal/XxxMasService.java`

```java
package com.winning.xxx.mdm.service.xxx.internal;

import com.winning.business.mdm.xxx.dto.*;
import java.util.List;

public interface XxxMasService {

    /**
     * 查询xxx列表
     *
     * @param queryInputDTO 查询入参
     * @return xxx列表
     */
    List<XxxOutputDTO> queryXxxList(XxxQueryInputDTO queryInputDTO);

    /**
     * 保存xxx
     *
     * @param inputDTO 保存入参
     * @return 保存后的xxx标识
     */
    Long saveXxx(XxxSaveInputDTO inputDTO);

    /**
     * 更新xxx
     *
     * @param inputDTO 更新入参
     */
    void updateXxx(XxxSaveInputDTO inputDTO);

    /**
     * 根据ID删除xxx
     *
     * @param inputDTO 删除入参
     */
    void deleteXxxById(XxxDeleteInputDTO inputDTO);
}
```

---

## 前台MasServiceImpl模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/service/{业务}/internal/impl/XxxMasServiceImpl.java`

```java
package com.winning.xxx.mdm.service.xxx.internal.impl;

import com.winning.business.mdm.xxx.api.XxxRpcService;
import com.winning.business.mdm.xxx.dto.*;
import com.winning.service.core.ServiceFinder;
import com.winning.xxx.mdm.service.xxx.internal.XxxMasService;
import com.winning.util.rpc.RpcServiceHelper;
import org.springframework.stereotype.Service;
import java.util.List;

@Service
public class XxxMasServiceImpl implements XxxMasService {

    private XxxRpcService xxxRpcService() { return ServiceFinder.find(XxxRpcService.class); }
    private RpcServiceHelper rpcServiceHelper() { return ServiceFinder.find(RpcServiceHelper.class); }

    @Override
    public List<XxxOutputDTO> queryXxxList(XxxQueryInputDTO queryInputDTO) {
        return rpcServiceHelper().getOriginalDataFromRpcResponse(xxxRpcService().queryXxxList(queryInputDTO));
    }

    @Override
    public Long saveXxx(XxxSaveInputDTO inputDTO) {
        return rpcServiceHelper().getOriginalDataFromRpcResponse(xxxRpcService().saveXxx(inputDTO));
    }

    @Override
    public void updateXxx(XxxSaveInputDTO inputDTO) {
        rpcServiceHelper().getOriginalDataFromRpcResponse(xxxRpcService().updateXxx(inputDTO));
    }

    @Override
    public void deleteXxxById(XxxDeleteInputDTO inputDTO) {
        rpcServiceHelper().getOriginalDataFromRpcResponse(xxxRpcService().deleteXxxById(inputDTO));
    }
}
```

---

## 前台ApiConstant模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/controller/{业务}/controller/constant/ApiConstant.java`

```java
package com.winning.xxx.mdm.controller.xxx.controller.constant;

import com.winning.constant.VersionConst;

public final class ApiConstant {

    private ApiConstant() {}

    public static final String API_QUERY_XXX_LIST = VersionConst.V1_BASE_APP_CONTEXT + "/xxx/query/list";
    public static final String API_SAVE_XXX = VersionConst.V1_BASE_APP_CONTEXT + "/xxx/save";
    public static final String API_UPDATE_XXX = VersionConst.V1_BASE_APP_CONTEXT + "/xxx/update";
    public static final String API_DELETE_XXX_BY_ID = VersionConst.V1_BASE_APP_CONTEXT + "/xxx/delete/by_id";
}
```

---

## 前台ApiNoConstant模板

**文件位置**：`winning-mdm-{模块名}-application/src/main/java/com/winning/{模块}/mdm/controller/{业务}/controller/constant/ApiNoConstant.java`

```java
package com.winning.xxx.mdm.controller.xxx.controller.constant;

import com.winning.constant.VersionConst;

public final class ApiNoConstant {

    private ApiNoConstant() {}

    public static final String API_XXX_001 = VersionConst.APP_ID + "-xxx-001-01";
    public static final String API_XXX_002 = VersionConst.APP_ID + "-xxx-002-01";
    public static final String API_XXX_003 = VersionConst.APP_ID + "-xxx-003-01";
    public static final String API_XXX_004 = VersionConst.APP_ID + "-xxx-004-01";
}
```

---

## 字段类型映射表

**命名转换**：`UPPER_SNAKE_CASE` → `camelCase`（如 `EMPLOYEE_EN_NAME` → `employeeEnName`）

| 数据库类型 | Java类型 | 说明 |
|-----------|----------|------|
| VARCHAR/NVARCHAR/CHAR | String | 字符串 |
| INT/SMALLINT/TINYINT | Integer | 整数 |
| BIGINT | Long | 长整数 |
| DECIMAL/NUMERIC | BigDecimal | 精确小数 |
| FLOAT/DOUBLE | Double | 浮点数 |
| DATE/DATETIME/TIMESTAMP | Date | 日期时间 |
| TEXT/CLOB/NTEXT | String | 大文本 |
| BOOLEAN/BIT/NUMBER(1) | Integer | 布尔(0/1) |

**常见字段**：`EMPLOYEE_ID`(Long) / `EMPLOYEE_EN_NAME`(String) / `CREATED_AT`(Date) / `IS_VALID`(Integer) / `HOSPITAL_SOID`(Long) / `SORT_ORDER`(Integer)
