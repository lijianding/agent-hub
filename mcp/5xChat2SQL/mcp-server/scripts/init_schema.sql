-- ============================================================
-- 5xChat2SQL 数据字典元数据表 DDL
-- 数据库: THIS4
-- 日期: 2026-07-30
-- ============================================================

USE THIS4;
GO

-- 1. 表级元数据
IF OBJECT_ID('dbo.dict_tables', 'U') IS NOT NULL DROP TABLE dbo.dict_tables;
GO

CREATE TABLE dbo.dict_tables (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    table_name      NVARCHAR(200)   NOT NULL,       -- 表名，如 MZ_YPSF
    chinese_name    NVARCHAR(200)   NULL,            -- 中文名
    db_name         NVARCHAR(50)    NULL,            -- 所属数据库: THIS4 / CIS / EMR
    module          NVARCHAR(50)    NULL,            -- 业务模块: 门诊/住院/药品/医保/...
    description     NVARCHAR(MAX)   NULL,            -- 表用途描述
    key_fields      NVARCHAR(MAX)   NULL,            -- 关键字段（逗号分隔）
    related_tables  NVARCHAR(MAX)   NULL,            -- 关联表（JSON）
    source_file     NVARCHAR(200)   NULL,            -- 来源标记
    created_at      DATETIME        DEFAULT GETDATE(),
    CONSTRAINT uq_dict_tables UNIQUE (table_name, db_name)
);
GO

-- 2. 字段级元数据
IF OBJECT_ID('dbo.dict_columns', 'U') IS NOT NULL DROP TABLE dbo.dict_columns;
GO

CREATE TABLE dbo.dict_columns (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    table_name      NVARCHAR(200)   NOT NULL,
    db_name         NVARCHAR(50)    NULL,
    column_name     NVARCHAR(200)   NOT NULL,
    chinese_name    NVARCHAR(200)   NULL,            -- 中文名
    data_type       NVARCHAR(100)   NULL,            -- 数据类型
    nullable        BIT             NULL,
    is_primary_key  BIT             DEFAULT 0,
    is_foreign_key  BIT             DEFAULT 0,
    description     NVARCHAR(MAX)   NULL,
    enum_values     NVARCHAR(MAX)   NULL,            -- 枚举值 JSON
    related_table   NVARCHAR(200)   NULL,            -- 外键目标表
    related_column  NVARCHAR(200)   NULL,            -- 外键目标字段
    CONSTRAINT uq_dict_columns UNIQUE (table_name, db_name, column_name)
);
GO

-- 3. 表间关系
IF OBJECT_ID('dbo.dict_relationships', 'U') IS NOT NULL DROP TABLE dbo.dict_relationships;
GO

CREATE TABLE dbo.dict_relationships (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    from_table      NVARCHAR(200)   NOT NULL,
    from_column     NVARCHAR(200)   NULL,
    to_table        NVARCHAR(200)   NOT NULL,
    to_column       NVARCHAR(200)   NULL,
    relation_type   NVARCHAR(50)    NULL,            -- 1:1 / 1:N / N:N
    description     NVARCHAR(MAX)   NULL,
    db_name         NVARCHAR(50)    NULL,
    CONSTRAINT uq_dict_rel UNIQUE (from_table, from_column, to_table, to_column)
);
GO

-- 4. 通用字段命名规则
IF OBJECT_ID('dbo.dict_field_rules', 'U') IS NOT NULL DROP TABLE dbo.dict_field_rules;
GO

CREATE TABLE dbo.dict_field_rules (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    field_pattern   NVARCHAR(200)   NOT NULL,        -- 字段名模式
    chinese_name    NVARCHAR(200)   NULL,
    data_type       NVARCHAR(100)   NULL,
    description     NVARCHAR(MAX)   NULL,
    category        NVARCHAR(50)    NULL             -- 分类: 病人标识/代码字段/日期时间/状态标志/...
);
GO

-- 5. 查询模板
IF OBJECT_ID('dbo.dict_query_templates', 'U') IS NOT NULL DROP TABLE dbo.dict_query_templates;
GO

CREATE TABLE dbo.dict_query_templates (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    template_name   NVARCHAR(200)   NOT NULL,
    scenario        NVARCHAR(200)   NULL,
    sql_template    NVARCHAR(MAX)   NULL,
    description     NVARCHAR(MAX)   NULL,
    module          NVARCHAR(50)    NULL,
    db_name         NVARCHAR(50)    NULL
);
GO

-- 索引
CREATE INDEX idx_dict_tables_module ON dbo.dict_tables(module);
CREATE INDEX idx_dict_tables_chinese ON dbo.dict_tables(chinese_name);
CREATE INDEX idx_dict_columns_table ON dbo.dict_columns(table_name, db_name);
CREATE INDEX idx_dict_columns_chinese ON dbo.dict_columns(chinese_name);
CREATE INDEX idx_dict_rel_from ON dbo.dict_relationships(from_table);
CREATE INDEX idx_dict_rel_to ON dbo.dict_relationships(to_table);
GO

PRINT 'dict_* tables created successfully in THIS4.';
