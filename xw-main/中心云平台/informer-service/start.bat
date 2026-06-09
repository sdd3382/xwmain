@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not defined NPU_PROJECT_ROOT (
  set "NPU_PROJECT_ROOT=D:\postgraduate\50suo\NPU\NPU"
)
if not defined INFORMER_FORCE_CPU (
  set "INFORMER_FORCE_CPU=1"
)

echo NPU_PROJECT_ROOT=%NPU_PROJECT_ROOT%
echo INFORMER_FORCE_CPU=%INFORMER_FORCE_CPU%
echo 启动 Informer 服务 http://0.0.0.0:8002
python run.py
