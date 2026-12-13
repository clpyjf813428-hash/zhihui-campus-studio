<#
.SYNOPSIS
    智绘校园（ZhiHui Campus Studio）一键启动脚本
.DESCRIPTION
    自动核验 FFmpeg、初始化 Python 虚拟环境（支持国内清华 PyPI 镜像回退）、构建前端静态产物，
    并在单端口启动 FastAPI 服务（同时提供 Web UI、易班轻应用嵌入视图与 1080p 渲染 API）。
    绝不会打印或复制任何 .env.local 密钥信息。
#>
param(
    [int]$Port = 8000,
    [switch]$Rebuild
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

Write-Host ""
Write-Host "============================================================" -ForegroundColor Yellow
Write-Host "  智绘校园（ZhiHui Campus Studio）一键启动" -ForegroundColor Cyan
Write-Host "  曲阜师范大学校赛 · 第九届全国大学生网络文化节 · 数智新技艺" -ForegroundColor Gray
Write-Host "============================================================" -ForegroundColor Yellow
Write-Host ""

# 0. 前置检查 FFmpeg（仅影响本地 1080p MP4 导出，缺失时给出清晰中文指引）
$ffmpegCmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpegCmd) {
    Write-Host "[提示] 未在系统 PATH 中检测到 FFmpeg。" -ForegroundColor Yellow
    Write-Host "       预览、编辑与合规留痕报告仍可正常使用；如需导出 1080p MP4 成片，请先运行：" -ForegroundColor Yellow
    Write-Host "       winget install Gyan.FFmpeg   （安装后重新打开终端即可）" -ForegroundColor Cyan
    Write-Host ""
} else {
    Write-Host "[0/3] 已检测到 FFmpeg：$($ffmpegCmd.Source)（1080p MP4 渲染就绪）" -ForegroundColor DarkGreen
}

# 1. Python 虚拟环境与后端依赖（支持校园网清华 PyPI 镜像自动回退）
$VenvPython = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "[1/3] 正在创建 Python 虚拟环境 .venv 并安装后端依赖..." -ForegroundColor Green
    python -m venv .venv
    try {
        & $VenvPython -m pip install -r backend\requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
    } catch {
        Write-Host "      清华镜像拉取异常，自动切换默认 PyPI 源重试..." -ForegroundColor Yellow
        & $VenvPython -m pip install -r backend\requirements.txt
    }
} else {
    Write-Host "[1/3] 检测到 Python 虚拟环境 .venv，跳过重复安装。" -ForegroundColor DarkGreen
}

# 2. 前端生产产物构建（单端口直接托管）
$DistIndex = Join-Path $RootDir "frontend\dist\index.html"
if ($Rebuild -or -not (Test-Path $DistIndex)) {
    Write-Host "[2/3] 正在构建前端界面（frontend/dist）..." -ForegroundColor Green
    Push-Location (Join-Path $RootDir "frontend")
    try {
        if (-not (Test-Path "node_modules")) {
            npm.cmd install --no-audit --no-fund
        }
        npm.cmd run build
    } finally {
        Pop-Location
    }
} else {
    Write-Host "[2/3] 检测到前端构建产物 frontend/dist，跳过重复构建（如需重编译可加 -Rebuild）。" -ForegroundColor DarkGreen
}

# 3. 启动 FastAPI + Uvicorn（同时托管前端与 API）
Write-Host "[3/3] 正在启动智绘校园创作工坊：http://127.0.0.1:$Port" -ForegroundColor Cyan
Write-Host "      易班轻应用嵌入视图：http://127.0.0.1:$Port/?embed=yiban" -ForegroundColor Cyan
Write-Host "      按 Ctrl+C 停止服务。无需 API Key 亦可完整体验与导出 1080p MP4。" -ForegroundColor Gray
Write-Host ""

& $VenvPython -m uvicorn backend.app.main:app --host 127.0.0.1 --port $Port
