# chatRTD — Windows Automation Scheduler

Windows 프로그램을 자동화하는 MCP 기반 에이전트입니다.  
`chatRTD` CLI를 실행하면 MCP 서버가 자동으로 시작되고, 자연어로 자동화를 지시할 수 있습니다.

---

## 목차

1. [요구사항](#요구사항)
2. [빠른 시작](#빠른-시작-5분)
3. [설정 파일 상세 설명](#설정-파일-상세-설명)
4. [chatRTD CLI 사용법](#chatrtd-cli-사용법)
5. [스킬 사용법](#스킬-사용법)
6. [자동화 그래프 (`/analyze`)](#자동화-그래프-analyze)
7. [예약 실행 (`/schedule`)](#예약-실행-schedule)
8. [아키텍처 개요](#아키텍처-개요)
9. [MCP 서버 단독 실행](#mcp-서버-단독-실행)
10. [라이선스](#라이선스)

---

## 요구사항

| 항목 | 버전 |
|------|------|
| Python | 3.10 이상 |
| OS | Windows 10 / 11 |
| pip | 최신 버전 권장 |

> **주의**: `pywinauto`, `winocr`는 Windows 전용입니다. Linux/macOS에서는 MCP 서버 실행 및 CLI 테스트만 가능합니다.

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

또는 CLI에서 `/models add`로 등록할 수 있습니다.

### 6단계 — chatRTD 실행

```bash
chatRTD
```

MCP 서버가 자동으로 백그라운드에서 시작됩니다.

```
┌─────────────────────────────────────────────────────────┐
│       chatRTD   Automation Scheduler   v0.1.0          │
│   Server : http://localhost:8001/mcp                    │
│   Model  : (none)   /models add 로 등록하세요           │
│   /help 도움말  |  Ctrl+C 종료                          │
└─────────────────────────────────────────────────────────┘
[task] >
```

### 7단계 — 모델 등록 및 첫 실행

```
[task] > /models add groq --api-key sk-xxx --base-url https://api.groq.com/openai/v1 --model mixtral-8x7b-32768
[task] > /models select groq
[task] > /skills
[task] > 메모장을 열어서 오늘 날짜를 입력해줘
```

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

### `~/.chatRTD/config.json` (CLI 전용)

`/models add`로 등록한 모델과 MCP URL이 저장됩니다.

---

## chatRTD CLI 사용법

### 실행 옵션

```bash
chatRTD                            # 대화형 (저장된 모델 사용)
chatRTD "메모장에 hello 써줘"      # 단일 명령 실행 후 종료
chatRTD --no-server                # MCP 서버 자동 시작 안 함
chatRTD --server-url http://...    # 이 세션만 MCP URL 변경
chatRTD --model groq               # 이 세션만 모델 변경
```

### 슬래시 명령어

| 명령어 | 설명 |
|--------|------|
| `/help` | 도움말 출력 |
| `/exit`, `/quit` | 종료 |
| `/clear` | 대화 초기화 |
| `/tools` | 사용 가능한 MCP 도구 목록 |
| `/skills` | 등록된 스킬 목록 (사용 예 포함) |
| `/skill help` | 모든 스킬 사용법 출력 |
| `/skill help <id>` | 특정 스킬 사용법 출력 |
| `/skill <id> [key=value ...]` | 스킬 직접 실행 |
| `/models` | 등록된 모델 목록 |
| `/models add/select/remove` | 모델 등록·전환·삭제 |
| `/analyze [모드] <작업>` | LangGraph 자동화 그래프 실행 |
| `/schedule` | Windows 예약 작업 목록/등록 |
| `/config` | MCP URL 등 설정 확인 |
| `/files add/remove` | 파일 접근 허용 경로 관리 |

---

## 스킬 사용법

스킬은 YAML에 정의된 도구 시퀀스를 하나의 MCP 도구로 묶은 고수준 작업 단위입니다.

### 스킬 확인

```
[task] > /skills
[task] > /skill help
[task] > /skill help query_oracle_db
```

### 폴더 기반 스킬 (`skills/<id>/skill.yaml`)

| 스킬 ID | 설명 | CLI 사용 예 |
|---------|------|-------------|
| `query_oracle_db` | Oracle SELECT 조회 | `/skill query_oracle_db sql="SELECT * FROM t WHERE ROWNUM <= 10"` |
| `daily_work_summary` | 일일 업무 MD 보고서 생성 | `/skill daily_work_summary` |
| `weekly_report` | 일일 보고서를 모아 주간 보고서 생성 | `/skill weekly_report` |
| `demo_full_flow_tools` | 앱 실행→입력→클릭→종료 데모 | `/skill demo_full_flow_tools username=홍길동 confirm_keyword=확인` |
| `demo_mixed_args` | 고정/AI 인자 혼합 데모 | `/skill demo_mixed_args interval=0.05 keyword=확인` |

#### `query_oracle_db`

사전 설정: `config/oracle_databases.yaml` 또는 `.env`의 Oracle 접속 정보

```
/skill query_oracle_db sql="SELECT * FROM employees WHERE ROWNUM <= 10"
/skill query_oracle_db sql="SELECT * FROM t WHERE id=:id" db=prd bind_params={"id": 1}
```

- `sql` (필수): SELECT/WITH 쿼리
- `db` (선택): DB 별칭 (기본 `default_db`)
- `max_rows` (선택, 기본 100)
- `bind_params` (선택): 바인드 변수 dict

상세: `skills/query_oracle_db/skill.md`

#### `daily_work_summary`

사전 설정: `skills/daily_work_summary/report_config.yaml`

```
/skill daily_work_summary
/skill daily_work_summary report_date=2026-06-16
```

출력: `reports/daily/YYYY-MM-DD.md`

상세: `skills/daily_work_summary/skill.md`

#### `weekly_report`

일일 보고서가 `reports/daily/`에 있어야 합니다.

```
/skill weekly_report
/skill weekly_report start_date=2026-06-10 end_date=2026-06-16
```

출력: `reports/weekly/weekly_YYYY-MM-DD_YYYY-MM-DD.md`

상세: `skills/weekly_report/skill.md`

### 레거시 스킬 (`config/skills.yaml`)

`config/skills.yaml`을 복사한 경우 추가로 등록됩니다.

| 스킬 ID | 설명 | CLI 사용 예 |
|---------|------|-------------|
| `demo_app_mgmt_tools` | 앱 실행/연결/종료 도구 데모 | `/skill demo_app_mgmt_tools` |
| `demo_app_control_tools` | 클릭/OCR/입력 도구 데모 | `/skill demo_app_control_tools keyword=Save username=test` |
| `analyze_copied_table` | Ctrl+C 복사 데이터를 DataFrame으로 분석 | `/skill analyze_copied_table` |
| `open_guide_based_rule` | 가이드 기반 .rul 파일 실행 | `/skill open_guide_based_rule` |

### 스킬 정의 방식

**권장: 폴더 기반**

```
skills/
  my_skill/
    skill.yaml    # 도구 시퀀스 정의
    skill.md      # 사용법 문서 (CLI /skill help 에 반영)
```

```yaml
# skills/my_skill/skill.yaml
description: "스킬 설명"
tools:
  - tool: launch_application
  - tool: type_app_text
    args:
      text: { mode: "ai" }           # CLI에서 key=value 로 전달
      interval: { mode: "fixed", value: 0.03 }
```

인자 `mode`:
- `fixed`: YAML 값 고정
- `ai`: CLI 인자 또는 LLM이 값 생성 (`/skill`, `/analyze`에서 사용)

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

단일 스킬이 아닌 여러 스킬을 조합할 때는 `/analyze`를 사용합니다.

```
/analyze semi 오늘 일일 보고서 생성해줘
/analyze manual dev DB에서 직원 수 조회해줘
```

---

## 자동화 그래프 (`/analyze`)

복잡한 다단계 자동화는 `/analyze`로 LangGraph 오케스트레이터를 호출합니다.

### 모드

| 모드 | 설명 |
|------|------|
| `auto` | LLM이 스킬을 자유롭게 계획·조합 |
| `semi` | 스킬 순차 실행 + 상황별 LLM 개입 (기본값) |
| `manual` | 질의로 스킬 선택, YAML 단계 엄격 실행 |

### 사용 예

```
/analyze 메모장 열어서 오늘 날짜 입력해줘
/analyze semi 로그인 후 재무 분석 실행하고 결과보내기
/analyze auto 상황을 판단해서 최적의 분석 방법으로 실행해줘
/analyze manual dev DB에서 직원 목록 조회해줘
```

### 실행 중 제어 오버레이 (Windows)

`/analyze` 실행 시 대상 프로그램 상단에 제어 HUD가 표시됩니다.

- **일시정지/재개**, **다음**(스킬 스킵), **중지**
- `auto` / `semi` / `manual` 모든 모드에서 동작

### 그래프 흐름

```
query → plan → check_situation → extract → run → next/report
```

상세 프롬프트·운영 가이드: `graph/guide.md`

---

## 예약 실행 (`/schedule`)

Windows 작업 스케줄러에 일일/주간 보고서 작업을 등록합니다.

```
/schedule add daily 18:00
/schedule add weekly 18:30 FRI
/schedule
/schedule run daily
/schedule remove chatRTD-DailySummary
```

Linux/macOS에서는 `scripts/run_daily_summary.py`, `scripts/run_weekly_report.py`를 cron으로 등록합니다.

---

## 아키텍처 개요

```
chatRTD CLI (chatrtd_cli.py)
    │  자연어 / /skill / /analyze
    ▼
┌──────────────────────────────────────────┐
│           FastMCP Server (mcp_server.py) │
│  ┌────────────────────────────────────┐  │
│  │  Tools (tools/*.py)                │  │
│  │  app_mgmt | app_control | oracle   │  │
│  │  report | skill | api_call | ...   │  │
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

LangGraph (`graph/`)는 `/analyze` 시 스킬 계획·상황 판단·인자 추출을 담당합니다.

### 프로젝트 구조

```
win_automation_mcp/
├── chatrtd_cli.py            # chatRTD CLI 진입점
├── mcp_server.py             # FastMCP 서버
├── mcp_client.py             # MCP 클라이언트 shim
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

## MCP 서버 단독 실행

```bash
python mcp_server.py --transport http --host 127.0.0.1 --port 8001 --path /mcp
python mcp_server.py --transport sse --port 8001 --reload
python mcp_server.py --log-level DEBUG
```

Claude Desktop, Cursor 등 MCP 클라이언트에서 `http://localhost:8001/mcp`로 연결할 수 있습니다.

---

## 라이선스

MIT License
