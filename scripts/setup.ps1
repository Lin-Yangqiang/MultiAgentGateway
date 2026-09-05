# One-shot environment setup for the Agent Gateway (Windows PowerShell).
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1 [-SkipNode]
# Installs the Python package (+ deepagents engine deps) into .venv and the
# opencode / pi CLIs globally via npm.
param([switch]$SkipNode)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "== Python venv + package ==" -ForegroundColor Cyan
if (-not (Test-Path ".venv")) { python -m venv .venv }
& .\.venv\Scripts\python -m pip install --upgrade pip
& .\.venv\Scripts\python -m pip install -e ".[dev]"

if (-not $SkipNode) {
    Write-Host "== opencode + pi (npm -g) ==" -ForegroundColor Cyan
    if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
        Write-Warning "npm not found: skipping opencode/pi. Install Node.js >= 20 and rerun, or use --engine deepagents."
    } else {
        npm install -g opencode-ai @earendil-works/pi-coding-agent
    }
}

if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "created .env from .env.example -- edit LLM_BASE_URL / LLM_MODEL / LLM_API_KEY" -ForegroundColor Yellow
}

Write-Host "== verify ==" -ForegroundColor Cyan
& .\.venv\Scripts\python -c "import agent_gateway, deepagents, langchain_openai; print('python deps ok')"
foreach ($bin in @("opencode", "pi")) {
    $cmd = Get-Command $bin -ErrorAction SilentlyContinue
    if ($cmd) { Write-Host "$bin -> $($cmd.Source)" } else { Write-Warning "$bin not on PATH (set OPENCODE_BIN / PI_BIN or add %APPDATA%\npm to PATH)" }
}
Write-Host "done. start with:  .\.venv\Scripts\python -m agent_gateway --engine deepagents" -ForegroundColor Green
