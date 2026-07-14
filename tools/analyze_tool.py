"""LangGraph 자동화 그래프(graph/automation_graph.py) 실행 도구."""

from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

logger = logging.getLogger(__name__)


async def analyze(
    query: str,
    mode: Optional[str] = None,
    skill_ids: Optional[List[str]] = None,
) -> str:
    """자연어 요청을 LangGraph 자동화 그래프로 실행합니다 (plan → check_situation → extract → run → report).

    Args:
        query: 수행할 작업을 자연어로 기술
        mode: "auto" | "semi" | "manual" (미지정 시 config/app_config.yaml의 automation.mode)
        skill_ids: manual 모드에서 사용할 스킬 ID 목록 (선택)
    """
    from core.llm_config import get_mcp_settings
    from core.mcp_client import create_mcp_client
    from graph.automation_graph import run_automation

    mcp_settings = get_mcp_settings()
    mcp_client = create_mcp_client(base_url=mcp_settings["base_url"])
    try:
        result = await run_automation(
            mcp=mcp_client,
            query=query,
            skill_ids=skill_ids or [],
            mode=mode,
        )
    finally:
        await mcp_client.aclose()

    return json.dumps(result, ensure_ascii=False)


TOOLS = [analyze]


def register_analyze_tools(mcp: "FastMCP") -> None:
    """자동화 그래프 도구 등록."""
    for fn in TOOLS:
        mcp.tool()(fn)
    logger.info("자동화 그래프 도구 등록 완료: %s", ", ".join(fn.__name__ for fn in TOOLS))
