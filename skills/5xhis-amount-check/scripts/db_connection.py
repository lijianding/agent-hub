"""
5xHIS SQL Server 数据库连接管理模块

功能：
- 配置文件加载
- 连接池管理
- 自动重连机制
- 连接状态检测
- 安全查询执行
"""

import os
import yaml
import time
import logging
from typing import Optional, Dict, Any, List
from contextlib import contextmanager
from dataclasses import dataclass, field
import threading

# SQL Server 驱动（需要安装：pip install pymssql 或 pyodbc）
try:
    import pymssql
    DRIVER = 'pymssql'
except ImportError:
    try:
        import pyodbc
        DRIVER = 'pyodbc'
    except ImportError:
        DRIVER = None
        logging.warning("未检测到 SQL Server 驱动，请安装 pymssql 或 pyodbc")


@dataclass
class ConnectionConfig:
    """数据库连接配置"""
    profile: str = 'default'
    host: str = 'localhost'
    port: int = 1433
    database: str = 'HIS'
    schema: str = 'dbo'
    username: str = ''
    password: str = ''
    auth_type: str = 'sql'
    application_intent: str = 'ReadOnly'
    encrypt: bool = True
    trust_server_certificate: bool = False
    
    # 连接池配置
    pool_min: int = 1
    pool_max: int = 5
    idle_timeout: int = 300
    connection_timeout: int = 30
    max_lifetime: int = 3600
    
    # 重连配置
    retry_count: int = 3
    retry_delay: int = 5
    
    # 安全配置
    readonly_only: bool = True
    default_top: int = 500
    max_top: int = 1000
    query_timeout: int = 30
    lock_timeout: int = 5000


@dataclass
class PoolStats:
    """连接池统计"""
    total_created: int = 0
    active_connections: int = 0
    idle_connections: int = 0
    failed_connections: int = 0
    last_validation_time: float = 0


class DatabaseConnectionManager:
    """数据库连接管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config: Optional[ConnectionConfig] = None
        self._pool: List[Any] = []
        self._pool_lock = threading.Lock()
        self._stats = PoolStats()
        self._logger = logging.getLogger('db_connection')
        
        if config_path:
            self.load_config(config_path)
    
    def load_config(self, config_path: str) -> ConnectionConfig:
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            raw = yaml.safe_load(f)
        
        # 解析配置
        self.config = ConnectionConfig(
            profile=raw.get('profile', 'default'),
            host=raw.get('server', {}).get('host', 'localhost'),
            port=raw.get('server', {}).get('port', 1433),
            database=raw.get('database', {}).get('name', 'HIS'),
            schema=raw.get('database', {}).get('schema', 'dbo'),
            username=raw.get('auth', {}).get('username', ''),
            password=self._get_password(raw),
            auth_type=raw.get('auth', {}).get('auth_type', 'sql'),
            application_intent=raw.get('server', {}).get('application_intent', 'ReadOnly'),
            encrypt=raw.get('server', {}).get('encrypt', True),
            trust_server_certificate=raw.get('server', {}).get('trust_server_certificate', False),
            pool_min=raw.get('pool', {}).get('min_size', 1),
            pool_max=raw.get('pool', {}).get('max_size', 5),
            idle_timeout=raw.get('pool', {}).get('idle_timeout_seconds', 300),
            connection_timeout=raw.get('pool', {}).get('connection_timeout_seconds', 30),
            max_lifetime=raw.get('pool', {}).get('max_lifetime_seconds', 3600),
            retry_count=raw.get('pool', {}).get('retry_count', 3),
            retry_delay=raw.get('pool', {}).get('retry_delay_seconds', 5),
            readonly_only=raw.get('safety', {}).get('readonly_only', True),
            default_top=raw.get('safety', {}).get('default_top', 500),
            max_top=raw.get('safety', {}).get('max_top', 1000),
            query_timeout=raw.get('safety', {}).get('query_timeout_seconds', 30),
            lock_timeout=raw.get('safety', {}).get('lock_timeout_ms', 5000),
        )
        
        self._logger.info(f"配置已加载: profile={self.config.profile}, host={self.config.host}")
        return self.config
    
    def _get_password(self, raw: Dict) -> str:
        """获取密码（优先从环境变量）"""
        password_env = raw.get('auth', {}).get('password_env', '')
        if password_env:
            return os.environ.get(password_env, '')
        return raw.get('auth', {}).get('password', '')
    
    def _build_connection_string(self) -> str:
        """构建连接字符串"""
        if DRIVER == 'pymssql':
            # pymssql 连接参数
            return {
                'server': self.config.host,
                'port': self.config.port,
                'database': self.config.database,
                'user': self.config.username,
                'password': self.config.password,
                'charset': 'utf8',
                'timeout': self.config.connection_timeout,
            }
        elif DRIVER == 'pyodbc':
            # pyodbc 连接字符串
            parts = [
                f"DRIVER={{ODBC Driver 17 for SQL Server}}",
                f"SERVER={self.config.host},{self.config.port}",
                f"DATABASE={self.config.database}",
                f"UID={self.config.username}",
                f"PWD={self.config.password}",
            ]
            if self.config.application_intent == 'ReadOnly':
                parts.append("ApplicationIntent=ReadOnly")
            if self.config.encrypt:
                parts.append("Encrypt=yes")
            if self.config.trust_server_certificate:
                parts.append("TrustServerCertificate=yes")
            return ';'.join(parts)
        else:
            raise RuntimeError("未安装 SQL Server 驱动")
    
    def create_connection(self) -> Any:
        """创建新连接"""
        if not self.config:
            raise ValueError("未加载配置")
        
        retry = 0
        while retry < self.config.retry_count:
            try:
                if DRIVER == 'pymssql':
                    params = self._build_connection_string()
                    conn = pymssql.connect(**params)
                elif DRIVER == 'pyodbc':
                    conn_str = self._build_connection_string()
                    conn = pyodbc.connect(conn_str, timeout=self.config.connection_timeout)
                else:
                    raise RuntimeError("未安装 SQL Server 驱动")
                
                self._stats.total_created += 1
                self._logger.info(f"连接创建成功: retry={retry}")
                return conn
                
            except Exception as e:
                retry += 1
                self._stats.failed_connections += 1
                self._logger.warning(f"连接失败: retry={retry}, error={e}")
                if retry < self.config.retry_count:
                    time.sleep(self.config.retry_delay)
        
        raise ConnectionError(f"连接失败，重试{retry}次后仍无法建立连接")
    
    def get_connection(self) -> Any:
        """从连接池获取连接"""
        with self._pool_lock:
            # 检查空闲连接
            for i, conn in enumerate(self._pool):
                if self._is_connection_valid(conn):
                    self._pool.pop(i)
                    self._stats.idle_connections -= 1
                    self._stats.active_connections += 1
                    return conn
            
            # 创建新连接（不超过池上限）
            if len(self._pool) < self.config.pool_max:
                conn = self.create_connection()
                self._stats.active_connections += 1
                return conn
        
        raise ConnectionError("连接池已满，无法获取新连接")
    
    def release_connection(self, conn: Any) -> None:
        """释放连接回连接池"""
        with self._pool_lock:
            if self._is_connection_valid(conn):
                self._pool.append(conn)
                self._stats.active_connections -= 1
                self._stats.idle_connections += 1
            else:
                self._close_connection(conn)
    
    def _is_connection_valid(self, conn: Any) -> bool:
        """检测连接状态"""
        try:
            if DRIVER == 'pymssql':
                return conn.connected
            elif DRIVER == 'pyodbc':
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                return True
        except:
            return False
    
    def _close_connection(self, conn: Any) -> None:
        """关闭连接"""
        try:
            conn.close()
            self._stats.active_connections -= 1
        except:
            pass
    
    @contextmanager
    def connection(self):
        """连接上下文管理器"""
        conn = self.get_connection()
        try:
            yield conn
        finally:
            self.release_connection(conn)
    
    def validate_pool(self) -> PoolStats:
        """验证连接池状态"""
        with self._pool_lock:
            valid_conns = []
            for conn in self._pool:
                if self._is_connection_valid(conn):
                    valid_conns.append(conn)
                else:
                    self._close_connection(conn)
            
            self._pool = valid_conns
            self._stats.idle_connections = len(valid_conns)
            self._stats.last_validation_time = time.time()
        
        return self._stats
    
    def close_all(self) -> None:
        """关闭所有连接"""
        with self._pool_lock:
            for conn in self._pool:
                self._close_connection(conn)
            self._pool = []
            self._stats.idle_connections = 0
        self._logger.info("所有连接已关闭")
    
    def get_stats(self) -> PoolStats:
        """获取连接池统计"""
        return self._stats


# 全局连接管理器实例
_manager: Optional[DatabaseConnectionManager] = None


def get_manager(config_path: Optional[str] = None) -> DatabaseConnectionManager:
    """获取全局连接管理器"""
    global _manager
    if _manager is None:
        default_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'config', 'database.local.yaml'
        )
        if config_path is None and os.path.exists(default_path):
            config_path = default_path
        _manager = DatabaseConnectionManager(config_path)
    return _manager


def test_connection(config_path: Optional[str] = None) -> Dict[str, Any]:
    """测试数据库连接"""
    result = {
        'success': False,
        'message': '',
        'stats': None,
        'server_info': None,
    }
    
    try:
        manager = get_manager(config_path)
        
        with manager.connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT @@VERSION, @@SERVERNAME, DB_NAME()")
            row = cursor.fetchone()
            
            result['success'] = True
            result['message'] = '连接成功'
            result['stats'] = manager.get_stats()
            result['server_info'] = {
                'version': row[0] if row else '',
                'server': row[1] if row else '',
                'database': row[2] if row else '',
            }
            
    except Exception as e:
        result['message'] = f'连接失败: {e}'
    
    return result


if __name__ == '__main__':
    # 测试连接
    import json
    print(json.dumps(test_connection(), indent=2, ensure_ascii=False))
