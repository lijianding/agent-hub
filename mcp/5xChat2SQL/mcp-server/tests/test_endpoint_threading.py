import inspect

from src.api.endpoints import query, stored_procedures, validation, views


def test_database_endpoints_are_synchronous_for_fastapi_threadpool():
    """同步 ODBC 调用应交给 FastAPI 线程池，不能阻塞主事件循环。"""
    endpoints = [
        query.execute_query,
        query.get_table_schema,
        query.get_object_definition,
        query.get_helptext,
        query.search_objects,
        views.generate_view,
        views.execute_view,
        views.list_views,
        stored_procedures.generate_stored_procedure,
        stored_procedures.execute_stored_procedure,
        stored_procedures.list_stored_procedures,
        validation.validate_data,
    ]

    assert all(not inspect.iscoroutinefunction(endpoint) for endpoint in endpoints)
