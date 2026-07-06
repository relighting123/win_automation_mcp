from typing import Callable, Dict


def get_skill_tool_registry() -> Dict[str, Callable]:
    """SequenceSkill에서 사용할 MCP tool 호출 맵을 반환합니다.

    각 tools/*.py 모듈의 TOOLS 목록(= FastMCP에 등록되는 것과 동일한 목록)에서
    직접 만들기 때문에, 새 도구를 TOOLS에 추가하기만 하면 여기에도 자동 반영됩니다.
    """
    from tools import (
        api_call_tool,
        app_control_tool,
        app_mgmt_tool,
        daily_report_tool,
        data_analysis_tool,
        oracle_db_tool,
        report_file_tool,
        source_edit_tool,
    )

    all_tools = [
        *app_mgmt_tool.TOOLS,
        *app_control_tool.TOOLS,
        *data_analysis_tool.TOOLS,
        *oracle_db_tool.TOOLS,
        *source_edit_tool.TOOLS,
        *report_file_tool.TOOLS,
        *daily_report_tool.TOOLS,
        *api_call_tool.TOOLS,
    ]

    registry: Dict[str, Callable] = {fn.__name__: fn for fn in all_tools}
    # 하위 호환 별칭 (기존 skill.yaml이 이 이름을 참조할 수 있음)
    registry["right_click_at_focus"] = app_control_tool.click_at_focus
    return registry
