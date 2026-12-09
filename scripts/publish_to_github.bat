@echo off
setlocal
cd /d "%~dp0\.."
where gh >nul 2>&1 || (echo GitHub CLI not found. Install from https://cli.github.com & pause & exit /b 1)
gh auth status >nul 2>&1 || gh auth login
if not exist ".git" (git init -b main & git add -A & git commit -m "Initial build of Ocho Rios AI Workbench")
gh repo create ocho-rios-ai-workbench-lab --public --source . --push --description "AI agents, copilot and workflows for Procurement, HR and Legal - FastAPI, React, Angular, Azure OpenAI"
echo.
echo Done. CI runs automatically on GitHub Actions.
pause
