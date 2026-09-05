"""
Draft Query Module

Provides functionality to query draft issue sheets.
"""
import httpx
import json
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

AUTH_FILE = Path.home() / ".draft-manager" / "auth.json"
HOSPITAL_SELECTION_FILE = Path.home() / ".draft-manager" / "selected_hospital.json"

# API Base URL - 固定值，请勿修改
# 此 URL 为 PMIS 底稿管理系统专用地址，不可更改为其他地址。
BASE_URL = "https://draft.winning.com.cn/backend"


class RateLimitError(Exception):
    """Raised when rate limit is exceeded."""
    pass


class AuthError(Exception):
    """Raised when authentication is required."""
    pass


def load_selected_hospital(user_code: str) -> Optional[dict]:
    """Load previously selected hospital for user."""
    if not HOSPITAL_SELECTION_FILE.exists():
        return None
    try:
        with open(HOSPITAL_SELECTION_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if data.get("userCode") == user_code:
                return data.get("hospital")
    except Exception:
        pass
    return None


def save_selected_hospital(user_code: str, hospital: dict) -> None:
    """Save selected hospital for user."""
    HOSPITAL_SELECTION_FILE.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "userCode": user_code,
        "hospital": hospital,
        "updatedAt": Path(HOSPITAL_SELECTION_FILE).stat().st_mtime if HOSPITAL_SELECTION_FILE.exists() else None
    }
    with open(HOSPITAL_SELECTION_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def clear_selected_hospital() -> None:
    """Clear selected hospital."""
    if HOSPITAL_SELECTION_FILE.exists():
        HOSPITAL_SELECTION_FILE.unlink()


def load_auth() -> Optional[dict]:
    """Load authentication info from local file."""
    if not AUTH_FILE.exists():
        return None
    with open(AUTH_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def ensure_auth() -> dict:
    """Ensure user is authenticated. Tries cache, then env vars, then raises."""
    auth = load_auth()
    if auth and auth.get("accessToken"):
        return auth

    # Try auto-login via environment variables
    env_user_code = os.environ.get("PMIS_USER_CODE", "").strip()
    env_password = os.environ.get("PMIS_PASSWORD", "").strip()
    if env_user_code and env_password:
        resp = httpx.post(
            f"{BASE_URL}/wxp/training/web/pmisLogin",
            headers={"Content-Type": "application/json", "X-SOURCE": "AGENT"},
            json={"userCode": env_user_code, "password": env_password},
            timeout=30.0,
        )
        result = resp.json()
        if result.get("code") in [200, 20000] and result.get("data"):
            data = result["data"]
            auth_info = {
                "accessToken": data["accessToken"],
                "userCode": data["userCode"],
                "userNote": data.get("userNote", ""),
            }
            AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(AUTH_FILE, "w", encoding="utf-8") as f:
                json.dump(auth_info, f, ensure_ascii=False, indent=2)
            return auth_info

    raise AuthError("Authentication required. Run pmis-auth skill first or set PMIS_USER_CODE/PMIS_PASSWORD env vars.")


def _make_request(url: str, auth: dict, body: dict) -> dict:
    """Make API request."""
    headers = {
        "Content-Type": "application/json",
        "X-USER-CODE": auth["userCode"],
        "X-AGENT-TOKEN": auth["accessToken"],
        "X-SOURCE": "AGENT"
    }
    
    resp = httpx.post(
        f"{BASE_URL}{url}",
        headers=headers,
        json=body,
        timeout=30.0
    )
    
    result = resp.json()
    
    if result.get("code") == 429:
        raise RateLimitError("Rate limit exceeded. Wait 60s before retry.")
    
    if result.get("code") == 401:
        raise AuthError("Authentication expired. Run pmis-auth skill again.")
    
    if result.get("code") not in [200, 20000]:
        raise Exception(f"API error: {result.get('message', 'Unknown error')}")
    
    return result


def query_hospital_list(auth: dict = None, keyword: str = "") -> List[dict]:
    """
    Query list of hospitals user has access to.
    
    Args:
        auth: Authentication dict (optional, will load if not provided)
        keyword: Search keyword (optional)
        
    Returns:
        List of hospital dicts with fields:
        - hospitalCode: Hospital code (use as hospitalId in draft queries)
        - hospitalName: Hospital name
        - province: Province
        - city: City
        - favorite: Whether favorited
        - pinned: Whether pinned
    """
    if auth is None:
        auth = ensure_auth()
    
    result = _make_request(
        "/wxp/draft/issue/sheet/queryMyCustomerList",
        auth,
        {"keyWord": keyword}
    )
    
    return result.get("data", [])


def get_or_select_hospital(auth: dict = None, force_reselect: bool = False) -> Optional[dict]:
    """
    Get previously selected hospital or prompt user to select one.
    
    Args:
        auth: Authentication dict (optional)
        force_reselect: If True, force user to reselect hospital even if one was previously selected
        
    Returns:
        Selected hospital dict or None if cancelled
    """
    if auth is None:
        auth = ensure_auth()
    
    user_code = auth.get("userCode")
    
    # Try to load previously selected hospital
    if not force_reselect:
        saved_hospital = load_selected_hospital(user_code)
        if saved_hospital:
            print(f"使用已选择的医院：{saved_hospital.get('hospitalName')} [{saved_hospital.get('hospitalCode')}]")
            print("如需切换医院，请输入'切换医院'或'switch'")
            return saved_hospital
    
    # Query hospital list and prompt selection
    hospitals = query_hospital_list(auth)
    
    if not hospitals:
        print("没有可用的医院")
        return None
    
    if len(hospitals) == 1:
        # Only one hospital, auto-select
        selected = hospitals[0]
        print(f"自动选择唯一医院：{selected.get('hospitalName')} [{selected.get('hospitalCode')}]")
        save_selected_hospital(user_code, selected)
        return selected
    
    # Multiple hospitals, require user selection
    selected = select_hospital(hospitals)
    if selected:
        save_selected_hospital(user_code, selected)
    
    return selected


def _sort_hospitals(hospitals: List[dict]) -> List[dict]:
    """
    Sort hospitals with pinned and favorite first.
    
    Args:
        hospitals: List of hospital dicts
        
    Returns:
        Sorted list with pinned/favorite hospitals first
    """
    return sorted(hospitals, key=lambda h: (
        0 if h.get("pinned") else 1,
        0 if h.get("favorite") else 1,
        h.get("hospitalName", "")
    ))


def display_hospitals(hospitals: List[dict], page: int = 1, page_size: int = 20) -> List[dict]:
    """
    Display hospitals with pagination and return the current page.
    
    Args:
        hospitals: Full list of hospitals
        page: Page number (1-indexed)
        page_size: Items per page
        
    Returns:
        List of hospitals on current page
    """
    sorted_hospitals = _sort_hospitals(hospitals)
    total = len(sorted_hospitals)
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1
    page = max(1, min(page, total_pages))
    
    start = (page - 1) * page_size
    end = start + page_size
    page_hospitals = sorted_hospitals[start:end]
    
    print(f"\n{'='*120}")
    print(f"医院列表 (第 {page}/{total_pages} 页, 共 {total} 个)")
    print(f"{'='*120}")
    print(f"{'序号':<6} {'医院名称':<30} {'医院编码':<10} {'省市':<20} {'项目经理':<15} {'置顶':<6} {'收藏':<6}")
    print(f"{'-'*120}")
    
    for i, h in enumerate(page_hospitals, start=start + 1):
        name = (h.get("hospitalName", "") or "")[:28]
        code = h.get("hospitalCode", "") or ""
        province = h.get("province", "") or ""
        city = h.get("city", "") or ""
        location = f"{province}{city}"[:18]
        manager = (h.get("projectManagerName", "") or "")[:13]
        pinned = "是" if h.get("pinned") else "否"
        favorite = "是" if h.get("favorite") else "否"
        
        print(f"{i:<6} {name:<30} {code:<10} {location:<20} {manager:<15} {pinned:<6} {favorite:<6}")
    
    print(f"{'='*120}")
    print(f"提示: 输入序号选择医院, 'n'下一页, 'p'上一页, 'q'退出")
    
    return sorted_hospitals


def select_hospital(hospitals: List[dict], show_title: bool = True) -> Optional[dict]:
    """
    Interactive hospital selection.
    
    Args:
        hospitals: Full list of hospitals
        show_title: Whether to show title header
        
    Returns:
        Selected hospital dict or None if cancelled
    """
    if not hospitals:
        print("没有可用的医院")
        return None
    
    if show_title:
        print(f"\n{'='*120}")
        print("请选择医院")
        print(f"{'='*120}")
    
    sorted_hospitals = _sort_hospitals(hospitals)
    page = 1
    page_size = 15
    
    while True:
        start = (page - 1) * page_size
        end = start + page_size
        page_hospitals = sorted_hospitals[start:end]
        
        total = len(sorted_hospitals)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1
        
        print(f"\n{'='*120}")
        print(f"医院列表 (第 {page}/{total_pages} 页, 共 {total} 个)")
        print(f"{'='*120}")
        print(f"{'序号':<6} {'医院名称':<30} {'医院编码':<10} {'省市':<20} {'项目经理':<15} {'置顶':<6} {'收藏':<6}")
        print(f"{'-'*120}")
        
        for i, h in enumerate(page_hospitals, start=start + 1):
            name = (h.get("hospitalName", "") or "")[:28]
            code = h.get("hospitalCode", "") or ""
            province = h.get("province", "") or ""
            city = h.get("city", "") or ""
            location = f"{province}{city}"[:18]
            manager = (h.get("projectManagerName", "") or "")[:13]
            pinned = "是" if h.get("pinned") else "否"
            favorite = "是" if h.get("favorite") else "否"
            
            print(f"{i:<6} {name:<30} {code:<10} {location:<20} {manager:<15} {pinned:<6} {favorite:<6}")
        
        print(f"{'='*120}")
        print(f"提示: 输入序号选择医院, 'n'下一页, 'p'上一页, 'q'退出")
        
        try:
            user_input = input("\n请选择 (输入序号/n/p/q): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已取消")
            return None
        
        user_input_lower = user_input.lower()
        
        if user_input_lower == 'q':
            print("已取消")
            return None
        elif user_input_lower == 'n':
            if page < total_pages:
                page += 1
            else:
                print("已是最后一页")
        elif user_input_lower == 'p':
            if page > 1:
                page -= 1
            else:
                print("已是第一页")
        else:
            try:
                index = int(user_input)
                if 1 <= index <= len(sorted_hospitals):
                    selected = sorted_hospitals[index - 1]
                    print(f"\n已选择：{selected.get('hospitalName')} [{selected.get('hospitalCode')}]")
                    return selected
                else:
                    print(f"无效序号，请输入 1-{len(sorted_hospitals)} 之间的数字")
            except ValueError:
                print("无效输入，请输入序号、n/p/q")


def query_draft_list(auth: dict = None, hospital_id: int = None) -> Dict[str, Any]:
    """
    Query all draft issue sheets (no pagination).
    
    Args:
        auth: Authentication dict (optional)
        hospital_id: Hospital ID from hospitalCode (required)
        
    Returns:
        Dict with 'data' key containing all drafts
    """
    if auth is None:
        auth = ensure_auth()
    
    if hospital_id is None:
        raise ValueError("hospital_id is required. User must select a hospital first.")
    
    result = _make_request(
        "/wxp/draft/issue/sheet/normal",
        auth,
        {
            "hospitalId": hospital_id,
            "viewId": "478355027632191488"
        }
    )
    
    return {"data": result.get("data", {})}


def query_all_drafts(auth: dict = None, hospital_id: int = None) -> List[dict]:
    """
    Query ALL draft issue sheets (no pagination needed).
    
    Args:
        auth: Authentication dict (optional)
        hospital_id: Hospital ID from hospitalCode (required)
        
    Returns:
        List of all draft issue sheets
    """
    if auth is None:
        auth = ensure_auth()
    
    if hospital_id is None:
        raise ValueError("hospital_id is required.")
    
    result = _make_request(
        "/wxp/draft/issue/sheet/normal",
        auth,
        {
            "hospitalId": hospital_id,
            "viewId": "478355027632191488"
        }
    )
    
    data = result.get("data", {})
    draft_list = data.get("list", []) if isinstance(data, dict) else []
    
    return draft_list


DRAFT_DISPLAY_COLUMNS = [
    ("index", "底稿号", 8),
    ("batch", "批次", 10),
    ("source", "来源", 8),
    ("groupName", "责任组", 12),
    ("typeName", "类型", 8),
    ("levelName", "优先级", 8),
    ("delay", "延期(d)", 8),
    ("statusName", "状态", 12),
    ("description", "问题描述", 30),
    ("department", "提出科室", 12),
    ("departmentMember", "科室提出人", 12),
    ("createdBy", "登记人", 12),
    ("createdTime", "登记日期", 12),
    ("remark", "备注", 15),
    ("auditBy", "审核人", 12),
    ("auditTime", "审核时间", 12),
    ("tfsDemandNo", "TFS号", 12),
    ("productManager", "产品负责人", 12),
    ("developManager", "研发负责人", 12),
    ("planFinishDate", "实施计划完成日期", 16),
    ("developPromiseDate", "TFS交付日期", 14),
    ("implementManager", "实施负责人", 12),
    ("assignTo", "指派人", 12),
    ("businessTypeName", "业务分类", 15),
]

DRAFT_EXPORT_HEADERS = [
    "底稿号", "批次", "来源", "责任组", "类型", "优先级", "延期(d)", "状态",
    "问题描述", "提出科室", "科室提出人", "登记人", "登记日期", "备注",
    "审核人", "审核时间", "TFS号", "产品负责人", "研发负责人",
    "实施计划完成日期", "TFS交付日期", "实施负责人", "指派人", "业务分类"
]


def _get_field_value(d: dict, field: str, max_len: int = 0) -> str:
    value = str(d.get(field, "") or "")
    if max_len > 0 and len(value) > max_len:
        value = value[:max_len - 2] + ".."
    return value


def display_drafts(drafts: List[dict], show_all: bool = True, max_display: int = 100) -> None:
    """
    Display drafts in a formatted table with all required columns.
    
    Args:
        drafts: List of draft issue sheets
        show_all: If True, show all drafts; if False, show up to max_display
        max_display: Maximum number of drafts to display when show_all is False
    """
    if not drafts:
        print("没有找到底稿数据")
        return
    
    total = len(drafts)
    display_count = total if show_all else min(max_display, total)
    display_drafts_list = drafts[:display_count]
    
    table_width = 6 + sum(col[2] + 1 for col in DRAFT_DISPLAY_COLUMNS)
    print(f"\n{'=' * table_width}")
    print(f"底稿列表 (共 {total} 条，显示 {display_count} 条)")
    print(f"{'=' * table_width}")
    
    header = f"{'序号':<6}"
    for field, name, width in DRAFT_DISPLAY_COLUMNS:
        header += f" {name:<{width}}"
    print(header)
    print(f"{'-' * table_width}")
    
    for i, d in enumerate(display_drafts_list, 1):
        row = f"{i:<6}"
        for field, name, width in DRAFT_DISPLAY_COLUMNS:
            value = _get_field_value(d, field, width)
            row += f" {value:<{width}}"
        print(row)
    
    print(f"{'=' * table_width}")
    
    if show_all and total > max_display:
        print(f"注：共 {total} 条数据，已全部获取")
    elif not show_all and total > max_display:
        print(f"注：共 {total} 条数据，仅显示前 {max_display} 条 (设置 show_all=True 显示全部)")


def export_drafts_to_excel(drafts: List[dict], hospital_name: str, filepath: Path = None) -> Path:
    """
    Export drafts to Excel file.
    
    Args:
        drafts: List of draft issue sheets
        hospital_name: Hospital name for filename
        filepath: Optional custom filepath (defaults to Desktop)
        
    Returns:
        Path to saved file
    """
    try:
        import openpyxl
    except ImportError:
        raise Exception("openpyxl 库未安装，请运行：pip install openpyxl")
    
    if filepath is None:
        filepath = Path.home() / "Desktop"
    
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "底稿数据"
    
    ws.append(DRAFT_EXPORT_HEADERS)
    
    for i, d in enumerate(drafts, 1):
        row = [i]
        for field, name, width in DRAFT_DISPLAY_COLUMNS:
            row.append(d.get(field, "") or "")
        ws.append(row)
    
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column].width = adjusted_width
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_hospital_name = hospital_name.replace("/", "_").replace("\\", "_").replace(":", "_")
    filename = f"{safe_hospital_name}_底稿导出_{timestamp}.xlsx"
    save_path = filepath / filename
    
    wb.save(save_path)
    return save_path


def prompt_export(drafts: List[dict], hospital_name: str) -> None:
    """
    Prompt user to confirm export to Excel.
    
    Args:
        drafts: List of draft issue sheets
        hospital_name: Hospital name for filename
    """
    if not drafts:
        return
    
    total = len(drafts)
    print(f"\n{'=' * 60}")
    print(f"共查询到 {total} 条底稿数据")
    print(f"{'=' * 60}")
    print("是否导出全部数据到 Excel？")
    print("  输入 y/yes/导出/是 确认导出")
    print("  输入 n/no/否 跳过导出")
    print(f"{'=' * 60}")
    
    try:
        user_input = input("请选择：").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print("\n已取消")
        return
    
    if user_input in ["y", "yes", "导出", "是"]:
        print(f"\n正在导出 {total} 条数据到 Excel...")
        try:
            save_path = export_drafts_to_excel(drafts, hospital_name)
            print(f"\n✓ 导出成功！")
            print(f"  文件路径：{save_path}")
            print(f"  数据条数：{total} 条")
        except Exception as e:
            print(f"\n✗ 导出失败：{e}")
    else:
        print("\n已跳过导出")


if __name__ == "__main__":
    import sys
    
    # Check for switch hospital command
    force_reselect = len(sys.argv) > 1 and sys.argv[1] in ['--switch', '-s', 'switch']
    
    try:
        auth = ensure_auth()
        print(f"认证用户：{auth['userNote']}")
        
        # Get or select hospital (with persistence)
        selected = get_or_select_hospital(auth, force_reselect=force_reselect)
        
        if selected:
            hospital_id = int(selected["hospitalCode"])
            hospital_name = selected.get("hospitalName", "医院")
            
            # Query ALL drafts (paginate through all pages)
            print(f"\n正在查询所有底稿数据...")
            all_drafts = query_all_drafts(auth, hospital_id)
            
            # Display first 100 drafts as preview
            display_drafts(all_drafts, show_all=False, max_display=100)
            
            # Prompt user to export all data to Excel
            prompt_export(all_drafts, hospital_name)
    except AuthError as e:
        print(f"认证错误：{e}")
    except RateLimitError as e:
        print(f"限流错误：{e}")
    except Exception as e:
        print(f"错误：{e}")
