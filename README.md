# win-automation-mcp

Windows 프로그램을 자동화하는 FastMCP 서버입니다.  
MCP 클라이언트(Claude Desktop, Cursor, 자체 오케스트레이터 등)가 `http://localhost:8001/mcp`에 연결해 도구를 직접 호출합니다.

---

## 목차

1. [요구사항](#요구사항)
2. [빠른 시작](#빠른-시작-5분)
3. [설정 파일 상세 설명](#설정-파일-상세-설명)
4. [스킬 사용법](#스킬-사용법)
5. [자동화 그래프 (`analyze` 도구)](#자동화-그래프-analyze-도구)
6. [예약 실행](#예약-실행)
7. [아키텍처 개요](#아키텍처-개요)
8. [MCP 서버 실행](#mcp-서버-실행)
9. [라이선스](#라이선스)

---

## 요구사항

| 항목 | 버전 |
|------|------|
| Python | 3.10 이상 |
| OS | Windows 10 / 11 |
| pip | 최신 버전 권장 |

> **주의**: `pywinauto`, `winocr`는 Windows 전용입니다. Linux/macOS에서는 MCP 서버 기동과 단위 테스트만 가능합니다.

---

## 빠른 시작 (5분)

### 1단계 — 저장소 클론

```bash
git clone https://github.com/relighting123/win_automation_mcp.git
cd win_automation_mcp
```

### 2단계 — 의존성 설치

```bash
pip install -r requirements.txt
pip install -e .
```

> OCR 기능(`winocr`)은 Windows 전용입니다. 설치 중 오류가 나면 `pip install -r requirements.txt --ignore-requires-python`으로 건너뛸 수 있습니다.

### 3단계 — 설정 파일 복사

```bash
copy .env.example .env
copy config\app_config.yaml.example config\app_config.yaml
copy config\skills.yaml.example config\skills.yaml
copy config\oracle_databases.yaml.example config\oracle_databases.yaml
copy skills\daily_work_summary\report_config.yaml.example skills\daily_work_summary\report_config.yaml
```

> Linux/macOS: `cp` 사용

### 4단계 — 앱 경로 설정

`config/app_config.yaml`을 열어 자동화할 프로그램 경로를 입력합니다:

```yaml
application:
  connect_path: "C:\\Program Files\\YourApp\\app.exe"
  process_name: "app.exe"
  backend: "uia"
  startup_timeout: 30
```

### 5단계 — API 키 설정

`.env` 파일을 열어 LLM API 키를 입력하거나, `config/app_config.yaml`의 `llm.api_key`에 직접 입력합니다:

```dotenv
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=mixtral-8x7b-32768
```

### 6단계 — MCP 서버 실행

```bash
python mcp_server.py --transport http --host 127.0.0.1 --port 8001 --path /mcp
```

```
http://localhost:8001/mcp 에서 MCP 서버가 대기합니다.
```

이제 MCP 클라이언트(Claude Desktop, Cursor, 자체 오케스트레이터 등)를 `http://localhost:8001/mcp`에 연결해 도구를 직접 호출하면 됩니다.

---

## 설정 파일 상세 설명

### `config/app_config.yaml`

앱 경로, 타임아웃, LLM 프로필, 파일/API 접근 정책, 보고서 경로를 설정합니다.

```yaml
application:
  connect_path: "C:\\Program Files\\YourApp\\app.exe"
  process_name: "app.exe"
  backend: "uia"
  startup_timeout: 30

timeouts:
  default_wait: 10
  long_wait: 60
  short_wait: 3

automation:
  mode: "semi"   # auto | semi | manual

file_access:
  allow_workspace: true
  allowed_paths:
    - "D:\\개발\\폴더"

api_access:
  enabled: false

reports:
  daily_dir: "reports/daily"
  weekly_dir: "reports/weekly"
  config_file: "skills/daily_work_summary/report_config.yaml"

llm:
  provider: "openai_compatible"
  base_url: "https://api.groq.com/openai/v1"
  model: "mixtral-8x7b-32768"
  profiles:
    execution: { base_url: "...", model: "..." }
    planning:  { base_url: "...", model: "..." }
    analysis:  { base_url: "...", model: "..." }
    reporting: { base_url: "...", model: "..." }
```

**우선순위**: `config/app_config.yaml` > 환경변수(`.env`) > 코드 기본값

### `config/oracle_databases.yaml`

Oracle DB 다중 접속 설정입니다. `config/oracle_databases.yaml.example`을 복사해 사용합니다.

```yaml
default_db: prd

databases:
  - alias: prd
    user: prod_user
    password: secret
    host: db-prod.example.com
    port: 1521
    service_name: ORCL_PROD
```

### `config/skills.yaml` (레거시, 선택)

`skills/<id>/skill.yaml` 폴더 방식을 권장합니다. 레거시 단일 파일에만 정의된 스킬(`analyze_copied_table`, `open_guide_based_rule` 등)이 있을 때 복사합니다.

### `.env`

```dotenv
MCP_BASE_URL=http://localhost:8001/mcp
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_API_KEY=sk-xxxxxxxx
OPENAI_MODEL=mixtral-8x7b-32768
```

---

## 스킬 사용법

스킬은 YAML에 정의된 도구 시퀀스를 하나의 MCP 도구로 묶은 고수준 작업 단위입니다.

### 스킬 확인

각 스킬은 스킬 ID와 동일한 이름의 MCP 도구로 등록됩니다. MCP 클라이언트의 tool-list 조회(`tools/list`)로 전체 목록과 인자 스키마를 확인할 수 있습니다.

### 폴더 기반 스킬 (`skills/<id>/skill.yaml`)

| 스킬 ID | 설명 | MCP 도구 호출 예 |
|---------|------|-------------|
| `query_oracle_db` | Oracle SELECT 조회 | `query_oracle_db(sql="SELECT * FROM t WHERE ROWNUM <= 10")` |
| `daily_work_summary` | 일일 업무 MD 보고서 생성 | `daily_work_summary()` |
| `weekly_report` | 일일 보고서를 모아 주간 보고서 생성 | `weekly_report()` |
| `demo_full_flow_tools` | 앱 실행→입력→클릭→종료 데모 | `demo_full_flow_tools(username="홍길동", confirm_keyword="확인")` |
| `demo_mixed_args` | 고정/AI 인자 혼합 데모 | `demo_mixed_args(interval=0.05, keyword="확인")` |

#### `query_oracle_db`

사전 설정: `config/oracle_databases.yaml` 또는 `.env`의 Oracle 접속 정보

```
query_oracle_db(sql="SELECT * FROM employees WHERE ROWNUM <= 10")
query_oracle_db(sql="SELECT * FROM t WHERE id=:id", db="prd", bind_params={"id": 1})
```

- `sql` (필수): SELECT/WITH 쿼리
- `db` (선택): DB 별칭 (기본 `default_db`)
- `max_rows` (선택, 기본 100)
- `bind_params` (선택): 바인드 변수 dict

상세: `skills/query_oracle_db/skill.md`

#### `daily_work_summary`

사전 설정: `skills/daily_work_summary/report_config.yaml`

```
daily_work_summary()
daily_work_summary(report_date="2026-06-16")
```

출력: `reports/daily/YYYY-MM-DD.md`

상세: `skills/daily_work_summary/skill.md`

#### `weekly_report`

일일 보고서가 `reports/daily/`에 있어야 합니다.

```
weekly_report()
weekly_report(start_date="2026-06-10", end_date="2026-06-16")
```

출력: `reports/weekly/weekly_YYYY-MM-DD_YYYY-MM-DD.md`

상세: `skills/weekly_report/skill.md`

### 레거시 스킬 (`config/skills.yaml`)

`config/skills.yaml`을 복사한 경우 추가로 등록됩니다.

| 스킬 ID | 설명 | MCP 도구 호출 예 |
|---------|------|-------------|
| `demo_app_mgmt_tools` | 앱 실행/연결/종료 도구 데모 | `demo_app_mgmt_tools()` |
| `demo_app_control_tools` | 클릭/OCR/입력 도구 데모 | `demo_app_control_tools(keyword="Save", username="test")` |
| `analyze_copied_table` | Ctrl+C 복사 데이터를 DataFrame으로 분석 | `analyze_copied_table()` |
| `open_guide_based_rule` | 가이드 기반 .rul 파일 실행 | `open_guide_based_rule()` |

### 스킬 정의 방식

**권장: 폴더 기반**

```
skills/
  my_skill/
    skill.yaml    # 도구 시퀀스 정의
    skill.md      # 사용법 문서
```

```yaml
# skills/my_skill/skill.yaml
description: "스킬 설명"
tools:
  - tool: launch_application
  - tool: type_app_text
    args:
      text: { mode: "ai" }           # MCP 도구 호출 시 인자로 전달
      interval: { mode: "fixed", value: 0.03 }
```

인자 `mode`:
- `fixed`: YAML 값 고정
- `ai`: 도구 호출 인자 또는 LLM이 값 생성 (스킬 도구, `analyze` 도구에서 사용)

**레거시: 단일 파일**

```yaml
# config/skills.yaml
skills:
  my_legacy_skill:
    description: "설명"
    tools:
      - tool: wait
        args:
          seconds: 1.0
```

### 복합 자동화에서 스킬 사용

단일 스킬이 아닌 여러 스킬을 조합할 때는 `analyze` 도구를 사용합니다.

```
analyze(query="오늘 일일 보고서 생성해줘", mode="semi")
analyze(query="dev DB에서 직원 수 조회해줘", mode="manual")
```

---

## 자동화 그래프 (`analyze` 도구)

복잡한 다단계 자동화는 `analyze` MCP 도구(`tools/analyze_tool.py`)로 LangGraph 오케스트레이터를 호출합니다. 내부적으로 `graph/automation_graph.py`의 `run_automation()`을 실행하며, 이 함수는 자기 자신(MCP 서버)에 다시 접속하는 MCP 클라이언트를 통해 다른 도구(스킬 등)를 호출합니다.

### 모드

| 모드 | 설명 |
|------|------|
| `auto` | LLM이 스킬을 자유롭게 계획·조합 |
| `semi` | 스킬 순차 실행 + 상황별 LLM 개입 (기본값) |
| `manual` | 질의로 스킬 선택, YAML 단계 엄격 실행 |

### 사용 예

```
analyze(query="메모장 열어서 오늘 날짜 입력해줘")
analyze(query="로그인 후 재무 분석 실행하고 결과보내기", mode="semi")
analyze(query="상황을 판단해서 최적의 분석 방법으로 실행해줘", mode="auto")
analyze(query="dev DB에서 직원 목록 조회해줘", mode="manual")
```

### 실행 중 제어 오버레이 (Windows)

`analyze` 실행 시 대상 프로그램 상단에 제어 HUD가 표시됩니다.

- **일시정지/재개**, **다음**(스킬 스킵), **중지**
- `auto` / `semi` / `manual` 모든 모드에서 동작

### 그래프 흐름

```
query → plan → check_situation → extract → run → next/report
```

상세 프롬프트·운영 가이드: `graph/guide.md`

---

## 예약 실행

Windows 작업 스케줄러에 일일/주간 보고서 작업을 등록하는 로직은 `core/windows_scheduler.py`에 있습니다. 현재는 MCP 도구로 노출되어 있지 않으며, `scripts/run_daily_summary.py`, `scripts/run_weekly_report.py`를 Windows 작업 스케줄러 또는 (Linux/macOS의 경우) cron에 직접 등록해 사용합니다. MCP 도구로 노출하려면 `tools/analyze_tool.py`와 동일한 패턴으로 새 도구를 추가하면 됩니다.

---

## 아키텍처 개요

```
MCP 클라이언트 (Claude Desktop, Cursor, 자체 오케스트레이터 등)
    │  MCP Protocol
    ▼
┌──────────────────────────────────────────┐
│           FastMCP Server (mcp_server.py) │
│  ┌────────────────────────────────────┐  │
│  │  Tools (tools/*.py)                │  │
│  │  app_mgmt | app_control | oracle   │  │
│  │  report | skill | api_call | analyze │
│  └────────────────────────────────────┘  │
│                    │                     │
│                    ▼                     │
│  ┌────────────────────────────────────┐  │
│  │  Actions (actions/app_ui_action.py)│  │
│  └────────────────────────────────────┘  │
│                    │                     │
│                    ▼                     │
│  ┌────────────────────────────────────┐  │
│  │  Core (core/*.py)                  │  │
│  │  app_session | app_launcher | ...  │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
                    │
                    │ pywinauto (backend="uia")
                    ▼
          Windows Application
```

LangGraph (`graph/`)는 `analyze` 도구 호출 시 스킬 계획·상황 판단·인자 추출을 담당합니다.

### 프로젝트 구조

```
win_automation_mcp/
├── mcp_server.py             # FastMCP 서버 진입점
├── pyproject.toml
├── requirements.txt
│
├── config/
│   ├── app_config.yaml.example
│   ├── skills.yaml.example
│   ├── oracle_databases.yaml.example
│   └── locator.yaml
│
├── core/                     # 설정, MCP 허브, 스케줄러, 정책
├── tools/                    # MCP 도구 정의
├── actions/                  # UI/OCR 조작 로직
├── skills/                   # 폴더 기반 스킬 정의
├── graph/                    # LangGraph 오케스트레이터
├── scripts/                  # 예약 실행 스크립트
├── tests/
└── errors/
```

---

## MCP 서버 실행

```bash
python mcp_server.py --transport http --host 127.0.0.1 --port 8001 --path /mcp
python mcp_server.py --transport sse --port 8001 --reload
python mcp_server.py --log-level DEBUG
```

Claude Desktop, Cursor, 자체 오케스트레이터 등 MCP 클라이언트에서 `http://localhost:8001/mcp`로 연결할 수 있습니다.

---

## 라이선스

MIT License
