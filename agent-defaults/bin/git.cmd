@echo off
rem agent-defaults git shim for cmd.exe, PowerShell, and other non-bash
rem callers on Windows. It runs the bash git wrapper that sits next to this
rem file (bin\git) under Git for Windows' bash, so commits from these shells
rem go through the same AI attribution checks as commits from Git Bash.
rem Installed by agent-defaults/install.py; see SETUP.md, section "Windows".
rem
rem Bash lookup order: GIT_WRAPPER_BASH, then the system-wide Git for
rem Windows install, then the per-user install.
setlocal
set "AGENT_DEFAULTS_BASH=%GIT_WRAPPER_BASH%"
if not defined AGENT_DEFAULTS_BASH if exist "%ProgramFiles%\Git\bin\bash.exe" set "AGENT_DEFAULTS_BASH=%ProgramFiles%\Git\bin\bash.exe"
if not defined AGENT_DEFAULTS_BASH if exist "%LOCALAPPDATA%\Programs\Git\bin\bash.exe" set "AGENT_DEFAULTS_BASH=%LOCALAPPDATA%\Programs\Git\bin\bash.exe"
if not defined AGENT_DEFAULTS_BASH goto :nobash
"%AGENT_DEFAULTS_BASH%" --noprofile --norc "%~dp0git" %*
exit /b %ERRORLEVEL%

:nobash
echo git-wrapper shim: Git for Windows bash.exe not found. Set GIT_WRAPPER_BASH to its path. 1>&2
exit /b 127
