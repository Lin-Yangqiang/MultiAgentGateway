# Agent Gateway — 裁判执行说明书

多 Agent 引擎可替换架构：一个 Python 网关进程实现赛题《Agent 网关接口规范》（端口 6217），
通过 `--engine` 参数或 `AGENT_ENGINE` 环境变量在以下引擎间切换，接口与消息格式对外完全一致：

| 引擎 ID | 说明 | 运行形态 |
| --- | --- | --- |
| `deepagents` | 基于 deepagents / LangGraph 的内置引擎（默认） | 网关进程内 |
| `opencode` | OpenCode（`opencode serve` headless） | 网关自动拉起子进程 |
| `pi` | pi coding agent（`pi --mode rpc`） | 网关按会话拉起子进程 |
| `fake` | 无模型的脚本引擎，仅用于自检 | 网关进程内 |

三个真实引擎都使用同一个 OpenAI 兼容模型端点（`LLM_BASE_URL` / `LLM_MODEL` / `LLM_API_KEY`）。

---

## 1. 环境准备

### 1.1 系统要求

- Windows 10/11（已在 Windows 11 验证），网络可访问模型服务。
- Python 3.12（`python --version`）。
- Node.js ≥ 20 + npm（仅 `opencode` / `pi` 引擎需要；`deepagents` 引擎不需要 Node）。
- Git for Windows（`opencode` / `pi` 的 bash 工具需要 Git Bash；网关自动探测
  `Git\bin\bash.exe`，也可用 `OPENCODE_GIT_BASH_PATH` 指定）。

### 1.2 一键安装

在 `code/` 目录执行（PowerShell）：

```powershell
cd code
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

脚本做的事：创建 `.venv` → `pip install -e ".[dev]"`（网关 + deepagents + 办公库 python-docx /
python-pptx / pandas / openpyxl / matplotlib）→ `npm install -g opencode-ai @earendil-works/pi-coding-agent`
→ 复制 `.env.example` 为 `.env`。

手动等价命令：

```powershell
cd code
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
npm install -g opencode-ai @earendil-works/pi-coding-agent   # 仅 opencode / pi 引擎需要
copy .env.example .env
```

若 npm 全局目录不在 PATH（默认 `%APPDATA%\npm`），可用 `OPENCODE_BIN` / `PI_BIN` 指定可执行文件完整路径。

### 1.3 模型配置

编辑 `code/.env`（或直接设置同名环境变量；环境变量优先）：

```ini
LLM_BASE_URL=http://models.ascend.huawei.com/v1   # OpenAI 兼容端点
LLM_MODEL=qwen3.6-35b
LLM_API_KEY=sk-1234
```

也接受别名 `OPENAI_BASE_URL` / `OPENAI_API_KEY` / `MODEL_ID`。

### 1.4 自检（可选，不需要真实模型）

```powershell
.\.venv\Scripts\python -m pytest -q                       # 接口契约测试（FakeEngine）
.\.venv\Scripts\python scripts\smoke_all_engines.py       # 启动内置 mock 模型，依次用 4 个引擎跑同一任务
```

`smoke_all_engines.py` 每个引擎输出一行 `==> <engine>: ... -> PASS`，退出码 0 表示全部通过。

---

## 2. 执行方式

### 2.1 启动网关

在 `code/` 目录下，二选一：

```powershell
# 方式一：命令行参数（赛题通用规范）
.\.venv\Scripts\python -m agent_gateway --engine opencode --port 6217
.\.venv\Scripts\python -m agent_gateway --engine pi       --port 6217
.\.venv\Scripts\python -m agent_gateway --engine deepagents --port 6217

# 方式二：环境变量（赛题调测指南）
$env:AGENT_ENGINE="pi"; .\.venv\Scripts\python -m agent_gateway
```

优先级：`--engine` > `AGENT_ENGINE` > 默认 `deepagents`。`--port` > `GATEWAY_PORT` > 默认 6217。
安装后也可直接用 `.\.venv\Scripts\agent-gateway --engine ...`。

网关**立即监听**端口；引擎就绪前 `POST /session` 返回 503。就绪时日志打印
`READY engine=<id>`，`GET /health` 返回 `{"status":"ok","engine":"<id>","ready":true}`。
引擎启动失败时 `/health` 返回 `status=error` 并附带原因。

启动时还会做一次**引擎预检**并打印 `preflight ok|MISS <engine> <详情>`；
`GET /engines` 返回同样的报告（各引擎是否可用、二进制路径与版本、Git Bash 位置、模型端点是否已配置），
用于在跑任务前快速确认环境。示例：

```jsonc
{ "engine": "opencode", "ready": true,
  "model": { "base_url": "...", "model": "qwen3.6-35b", "api_key_set": true },
  "engines": [
    { "id": "deepagents", "available": true,  "detail": "in-process; deepagents 0.7.13, ...", "current": false },
    { "id": "pi",         "available": false, "detail": "executable 'pi' not found on PATH -- npm install -g @earendil-works/pi-coding-agent, or set PI_BIN" }
  ] }
```

（该接口只读、不启动任何引擎，`api_key` 本身不会出现在响应中。）

参数 / 环境变量一览：

| 变量 | 说明 | 默认 |
| --- | --- | --- |
| `AGENT_ENGINE` | 引擎：`deepagents` / `opencode` / `pi` / `fake` | `deepagents` |
| `GATEWAY_HOST` / `GATEWAY_PORT` | 监听地址 / 端口 | `localhost` / `6217` |
| `LLM_BASE_URL` / `LLM_MODEL` / `LLM_API_KEY` | 模型端点（所有引擎共用） | — |
| `GATEWAY_HONOR_REQUEST_MODEL` | `1` 时采用请求体 `model.modelID`，否则忽略并使用 `LLM_MODEL` | `0` |
| `TURN_TIMEOUT_SEC` | 单轮任务硬超时；超时后中止并以 `finish=error` 收尾 | `900` |
| `GATEWAY_DEFAULT_DIRECTORY` | 创建会话未指定 `directory` 时的工作目录 | `./workspace` |
| `GATEWAY_RUNS_DIR` | 每轮结束后落盘的轨迹目录 | `./runs` |
| `OPENCODE_BIN` / `OPENCODE_PORT` / `OPENCODE_BASE_URL` | opencode 可执行文件 / 内部端口 / 复用已有 opencode 服务 | `opencode` / `4096` / — |
| `OPENCODE_GIT_BASH_PATH` | Git Bash 路径（自动探测失败时指定） | 自动 |
| `PI_BIN` | pi 可执行文件 | `pi` |
| `DEEPAGENTS_SHELL_TIMEOUT_SEC` / `DEEPAGENTS_RECURSION_LIMIT` | deepagents 单条命令超时 / 最大步数 | `300` / `200` |

### 2.2 调用顺序（评测脚本视角）

```
POST /session                      {"title": "...", "directory": "D:/eval/case_x"}   -> {"id": "ses_..."}
GET  /event                        (SSE，可选；按 properties.sessionID 过滤)
POST /session/{id}/prompt_async    {"parts":[{"type":"text","text":"<query>"}], "model":{...}}
                                   -> 204，阻塞直到本轮执行结束
GET  /session/{id}/message         -> 完整消息轨迹
GET  /session/status               -> {"ses_...": {"type": "idle"}}
DELETE /session/{id}               -> {"ok": true}
```

- `directory` 可以是任意绝对路径，不存在时自动创建；任务中给出的绝对路径（如 `D:\test_data\x.docx`）会原样使用。
- 请求体 `model` 字段默认忽略（模型统一由 `LLM_MODEL` 指定），避免评测端传入的 providerID/modelID 与本地配置不匹配。
- 同一会话内的多次 `prompt_async` 串行执行；不同会话并发执行、互相隔离。
- `/question` 与 `/permission` 已实现：所有工具权限自动放行，不会产生待人工处理的交互；
  `GET` 返回 `[]`，`POST .../reply` 返回 `{"ok": true}`。
- `POST /session/{id}/abort`（或 `/stop`）可中止当前轮，阻塞中的 `prompt_async` 立即返回。

`scripts/eval_client.py` 是一个与上述流程一致的裁判模拟器：

```powershell
.\.venv\Scripts\python scripts\eval_client.py --query "请在当前目录创建 hello.txt，内容为 hello" --directory D:\eval\demo
.\.venv\Scripts\python scripts\eval_client.py --tasks tasks.json --directory D:\eval --out eval_results
```

`tasks.json` 为评测用例列表（含 `task_id`、`query` 字段）。结果写入 `eval_results/<engine>/<task_id>.json`。

---

## 3. 执行完成判定

1. `POST /session/{id}/prompt_async` 返回 **204** 即表示该轮已结束（接口同步阻塞）。
2. `GET /session/status` 中该会话为 `{"type": "idle"}`（或不出现）。
3. `GET /session/{id}/message` 的最后一条消息满足：
   - `role == "assistant"`
   - `info.finish == "stop"`（中止为 `aborted`，异常/超时为 `error`）
   - `parts` 中包含 `{"type": "step-finish"}`
4. SSE 顺序：`session.status(busy)` → 若干 `message.part.updated` → `session.status(idle)` → `session.idle`；
   引擎异常时另有 `session.error`。
5. 任务要求生成的文件（docx / pptx / md / csv 等）在指定路径存在。

网关保证：无论引擎是否异常，每轮结束时最后一条消息一定是带 `info.finish` 与 `step-finish` 的 assistant 消息，
不会出现挂起或缺少收尾的轨迹。

---

## 4. 生成结果交付件说明

| 交付件 | 位置 | 说明 |
| --- | --- | --- |
| 任务产物 | 会话 `directory` 或任务中指定的绝对路径 | 由引擎按任务要求生成的文件 |
| 消息轨迹（API） | `GET /session/{id}/message` | 统一格式：`user` / `assistant`(含 `tool_calls`、`parts`、`info.finish`) / `tool`(含 `tool_call_id`、`content`) |
| 轨迹落盘 | `code/runs/<session_id>.json` | 每轮结束后写入：引擎、会话、各轮耗时/结束状态、完整消息 |
| 裁判模拟器输出 | `code/eval_results/<engine>/<task_id>.json` | `eval_client.py` 保存的消息 + SSE 事件 + `complete` 判定 |
| 引擎运行时数据 | `code/.gateway/<engine>/` | 自动生成的 opencode.json / pi models.json 等，可删除 |

---

## 5. 源码结构（code/）

```
agent_gateway/
  cli.py                 --engine / --port / --host 解析，启动 uvicorn
  config.py              环境变量 -> Settings
  api/app.py             FastAPI 路由：/session* /event /question* /permission* /health
  core/gateway.py        会话管理、每会话串行锁、超时/中止、轨迹落盘
  core/transcript.py     引擎事件 -> 统一消息模型（info.finish / step-finish 由网关保证）
  core/prompts.py        各引擎共用的办公场景系统提示
  engines/base.py        AgentEngine 抽象接口 + 标准事件（唯一的替换点）
  engines/deepagents_engine.py   deepagents 引擎
  engines/opencode/engine.py     opencode 引擎（子进程 + HTTP/SSE）
  engines/pi/engine.py           pi 引擎（子进程 + JSONL RPC）
  engines/fake.py        测试引擎
  engines/registry.py    引擎注册表（新增引擎只需加一行）
  runtime/process.py     子进程/端口/健康检查/Git Bash 探测
scripts/                 setup.ps1、eval_client.py、mock_llm.py、smoke_all_engines.py
tests/                   pytest 接口契约测试
docs/ARCHITECTURE.md     技术设计文档（架构图 / 引擎接入方式与选型理由）
```

架构设计、PlantUML 架构图、三个引擎的接入方式（opencode 为什么用 `serve` HTTP 而不是 CLI 或 SDK）
详见 **[`code/docs/ARCHITECTURE.md`](code/docs/ARCHITECTURE.md)**。

新增引擎：实现 `AgentEngine` 的 `create_session / delete_session / run_turn / abort`，
在 `run_turn` 中把引擎输出转成 `TextEvent / ToolStartEvent / ToolEndEvent / StepFinishEvent`，
再在 `registry.py` 注册 ID 即可，网关层与 API 无需改动。
