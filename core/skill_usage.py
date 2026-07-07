"""CLI 및 문서용 스킬 사용법 헬퍼."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from tools.skill_tool import (
    _load_skill_definitions,
    _load_skill_steps,
    extract_skill_ai_param_specs,
)

_PROJECT_ROOT = Path(__file__).resolve().parent.parent

_BUILTIN_EXAMPLES: Dict[str, List[str]] = {
    "query_oracle_db": [
        '/skill query_oracle_db sql="SELECT * FROM employees WHERE ROWNUM <= 10"',
        '/skill query_oracle_db sql="SELECT * FROM t WHERE id=:id" db=prd bind_params={"id": 1}',
    ],
    "daily_work_summary": [
        "/skill daily_work_summary",
        "/skill daily_work_summary report_date=2026-06-16",
    ],
    "weekly_report": [
        "/skill weekly_report",
        "/skill weekly_report start_date=2026-06-10 end_date=2026-06-16",
    ],
    "demo_full_flow_tools": [
        "/skill demo_full_flow_tools username=홍길동 confirm_keyword=확인",
    ],
    "demo_mixed_args": [
        "/skill demo_mixed_args interval=0.05 keyword=확인",
    ],
    "analyze_copied_table": [
        "/skill analyze_copied_table",
    ],
    "open_guide_based_rule": [
        "/skill open_guide_based_rule",
        "/analyze semi 데이터 할당 작업 실행",
    ],
    "demo_app_mgmt_tools": [
        "/skill demo_app_mgmt_tools",
    ],
    "demo_app_control_tools": [
        "/skill demo_app_control_tools keyword=Save username=testuser",
    ],
    "edit_source_by_find_replace": [
        "/skill edit_source_by_find_replace file_path=C:\\src\\app.py search_text=old replace_text=new",
    ],
}


def list_skill_ids(config_path: str = "config/skills.yaml") -> List[str]:
    return sorted(_load_skill_definitions(config_path).keys())


def get_skill_description(skill_id: str, config_path: str = "config/skills.yaml") -> str:
    skills = _load_skill_definitions(config_path)
    info = skills.get(skill_id, {})
    return str(info.get("description") or skill_id)


def get_skill_param_specs(
    skill_id: str, config_path: str = "config/skills.yaml"
) -> Dict[str, Dict[str, Any]]:
    steps = _load_skill_steps(skill_id, config_path)
    return extract_skill_ai_param_specs(steps)


def _skill_md_path(skill_id: str) -> Path:
    return _PROJECT_ROOT / "skills" / skill_id / "skill.md"


def _extract_md_usage_section(skill_id: str) -> Optional[str]:
    md_path = _skill_md_path(skill_id)
    if not md_path.is_file():
        return None

    lines = md_path.read_text(encoding="utf-8").splitlines()
    section_lines: List[str] = []
    in_section = False

    for line in lines:
        if line.startswith("## "):
            heading = line[3:].strip().lower()
            if heading.startswith(("사용", "예시", "usage", "examples")):
                in_section = True
                continue
            if in_section:
                break
            continue
        if in_section:
            section_lines.append(line)

    body = "\n".join(section_lines).strip()
    return body or None


def _examples_from_md(skill_id: str) -> List[str]:
    body = _extract_md_usage_section(skill_id)
    if not body:
        return []

    examples: List[str] = []
    in_codeblock = False
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_codeblock = not in_codeblock
            continue
        if in_codeblock and stripped.startswith("/skill"):
            examples.append(stripped)
        elif stripped.startswith("/skill"):
            examples.append(stripped)
        elif stripped.startswith("/analyze"):
            examples.append(stripped)
        elif stripped.startswith("/schedule"):
            examples.append(stripped)
    return examples


def _generated_example(skill_id: str, param_specs: Dict[str, Dict[str, Any]]) -> Optional[str]:
    if not param_specs:
        return f"/skill {skill_id}"

    parts = [f"/skill {skill_id}"]
    for name, spec in param_specs.items():
        if not spec["required"]:
            continue
        if name == "sql":
            parts.append('sql="SELECT 1 FROM dual"')
        elif name.endswith("_date") or name == "report_date":
            parts.append(f"{name}=2026-06-16")
        elif name == "db":
            parts.append("db=prd")
        elif name == "bind_params":
            continue
        else:
            parts.append(f"{name}=...")
    return " ".join(parts)


def get_skill_examples(skill_id: str, config_path: str = "config/skills.yaml") -> List[str]:
    examples = _examples_from_md(skill_id)
    if not examples:
        examples = list(_BUILTIN_EXAMPLES.get(skill_id, []))

    if not examples:
        generated = _generated_example(skill_id, get_skill_param_specs(skill_id, config_path))
        if generated:
            examples = [generated]

    return examples


def get_skill_usage_summary(skill_id: str, config_path: str = "config/skills.yaml") -> str:
    examples = get_skill_examples(skill_id, config_path)
    if examples:
        return examples[0]
    return f"/skill {skill_id}"


def format_skill_param_lines(skill_id: str, config_path: str = "config/skills.yaml") -> List[str]:
    specs = get_skill_param_specs(skill_id, config_path)
    if not specs:
        return ["  (인자 없음 — /skill <id> 만 입력)"]

    lines: List[str] = []
    for name, spec in specs.items():
        if spec["required"]:
            lines.append(f"  - {name} (필수)")
        else:
            lines.append(f"  - {name} (선택, 기본값={spec['default']!r})")
    return lines


def format_skill_help(skill_id: str, config_path: str = "config/skills.yaml") -> str:
    description = get_skill_description(skill_id, config_path)
    lines = [
        f"{skill_id}",
        f"  {description}",
        "",
        "인자:",
        *format_skill_param_lines(skill_id, config_path),
    ]

    examples = get_skill_examples(skill_id, config_path)
    if examples:
        lines.extend(["", "사용 예:"])
        lines.extend(f"  {example}" for example in examples)

    md_usage = _extract_md_usage_section(skill_id)
    if md_usage:
        compact = re.sub(r"\n{3,}", "\n\n", md_usage.strip())
        if compact and not examples:
            lines.extend(["", "참고:", f"  {compact.replace(chr(10), chr(10) + '  ')}"])

    notes_path = _skill_md_path(skill_id)
    if notes_path.is_file():
        lines.append("")
        lines.append(f"  상세: skills/{skill_id}/skill.md")

    return "\n".join(lines)


def format_all_skills_help(config_path: str = "config/skills.yaml") -> str:
    skill_ids = list_skill_ids(config_path)
    if not skill_ids:
        return "등록된 스킬이 없습니다."

    blocks = [format_skill_help(skill_id, config_path) for skill_id in skill_ids]
    return "\n\n".join(blocks)
