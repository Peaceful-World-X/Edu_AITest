@echo off
setlocal EnableExtensions DisableDelayedExpansion

REM Encoding: UTF-8 without BOM, using CRLF line endings.
REM Keep this initialization block ASCII-only so CMD can switch code pages safely.
for /f "tokens=2 delims=:" %%I in ('chcp') do set "ORIGINAL_CODE_PAGE=%%I"
set "ORIGINAL_CODE_PAGE=%ORIGINAL_CODE_PAGE: =%"

chcp 65001 >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Unable to switch the console to UTF-8.
    endlocal
    exit /b 1
)

REM 统一 Python、uv 和子进程的文本输出编码，并关闭可能乱码的动态进度条
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "UV_NO_PROGRESS=1"
set "NO_COLOR=1"

REM ==================================================
REM 获取目录
REM ==================================================

REM setup.bat 所在目录，用于读取项目配置
for %%I in ("%~dp0.") do set "SETUP_DIR=%%~fI"

REM setup.bat 的上一级目录，也就是项目根目录
for %%I in ("%~dp0..") do set "PROJECT_DIR=%%~fI"

REM 将虚拟环境固定创建在项目根目录
set "UV_PROJECT_ENVIRONMENT=%PROJECT_DIR%\.venv"

echo ==================================================
echo          智能测试培训环境一键安装脚本
echo ==================================================
echo.

echo 安装脚本目录：
echo %SETUP_DIR%
echo.

echo 项目根目录：
echo %PROJECT_DIR%
echo.


REM ==================================================
REM 1. 安装 uv
REM ==================================================
echo [1/6] 正在安装 uv...
echo.

powershell -NoLogo -NoProfile -ExecutionPolicy Bypass -Command ^
"$utf8 = [System.Text.UTF8Encoding]::new($false); [Console]::InputEncoding = $utf8; [Console]::OutputEncoding = $utf8; $OutputEncoding = $utf8; iex (irm 'https://astral.sh/uv/install.ps1')"

if errorlevel 1 (
    echo.
    echo [错误] uv 安装失败！
    echo 请检查网络连接后重新运行本脚本。
    goto :failed
)

echo.
echo uv 安装完成。
echo.


REM ==================================================
REM 2. 配置 uv PATH
REM ==================================================
echo [2/6] 正在配置 uv 环境变量...
echo.

set "UV_BIN=%USERPROFILE%\.local\bin"
set "PATH=%UV_BIN%;%PATH%"

if not exist "%UV_BIN%\uv.exe" (
    echo [错误] 未找到 uv.exe！
    echo.
    echo 预期位置：
    echo %UV_BIN%\uv.exe
    echo.
    goto :failed
)

echo uv 安装目录：
echo %UV_BIN%
echo.

echo 当前 uv 版本：
uv --version

if errorlevel 1 (
    echo.
    echo [错误] uv 命令无法正常使用！
    goto :failed
)

echo.


REM ==================================================
REM 3. 配置清华 PyPI 镜像源
REM ==================================================
echo [3/6] 正在配置清华大学 PyPI 镜像源...
echo.

set "UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple/"

powershell -NoLogo -NoProfile -ExecutionPolicy Bypass -Command ^
"$utf8 = [System.Text.UTF8Encoding]::new($false); [Console]::InputEncoding = $utf8; [Console]::OutputEncoding = $utf8; $OutputEncoding = $utf8; [Environment]::SetEnvironmentVariable('UV_DEFAULT_INDEX', 'https://pypi.tuna.tsinghua.edu.cn/simple/', 'User')"

if errorlevel 1 (
    echo.
    echo [错误] 清华 PyPI 镜像源配置失败！
    goto :failed
)

echo 当前 Python 软件包下载源：
echo %UV_DEFAULT_INDEX%
echo.


REM ==================================================
REM 4. 安装 Python 3.11
REM ==================================================
echo [4/6] 正在安装 Python 3.11...
echo.

uv python install 3.11

if errorlevel 1 (
    echo.
    echo [错误] Python 3.11 安装失败！
    goto :failed
)

echo.
echo 当前可用的 Python 版本：
uv python list
echo.

echo Python 3.11 版本：
uv run --python 3.11 python --version

if errorlevel 1 (
    echo.
    echo [错误] Python 3.11 检查失败！
    goto :failed
)

echo.


REM ==================================================
REM 5. 在 setup.bat 上一级目录创建项目环境
REM ==================================================
echo [5/6] 正在安装课程项目和 Mini-Agent 所需的 Python 依赖...
echo.

REM 配置文件位于 setup.bat 所在目录
cd /d "%SETUP_DIR%"

echo 项目配置目录：
echo %CD%
echo.

REM 检查项目配置文件
if not exist "%SETUP_DIR%\uv.lock" (
    echo.
    echo [错误] 未找到 uv.lock！
    echo.
    echo 预期位置：
    echo %SETUP_DIR%\uv.lock
    echo.
    goto :failed
)

if not exist "%SETUP_DIR%\pyproject.toml" (
    echo.
    echo [错误] 未找到 pyproject.toml！
    echo.
    echo 预期位置：
    echo %SETUP_DIR%\pyproject.toml
    echo.
    goto :failed
)

echo 已找到项目配置文件：
echo   %SETUP_DIR%\pyproject.toml
echo   %SETUP_DIR%\uv.lock
echo.

echo 正在创建虚拟环境：
echo   %UV_PROJECT_ENVIRONMENT%
echo.

echo 正在安装项目依赖，请勿关闭窗口...
echo.

uv sync --frozen --python 3.11

if errorlevel 1 (
    echo.
    echo [错误] 项目依赖安装失败！
    goto :failed
)

echo.
echo 项目依赖安装完成。
echo.


REM ==================================================
REM 6. 最终环境检查
REM ==================================================
echo [6/6] 正在进行最终环境检查...
echo.

echo --------------------------------------------------
echo uv 版本：
uv --version

echo.
echo Python 版本：
uv run python --version

echo.
echo 虚拟环境中的 Python：

if exist "%UV_PROJECT_ENVIRONMENT%\Scripts\python.exe" (
    "%UV_PROJECT_ENVIRONMENT%\Scripts\python.exe" --version
) else (
    echo [错误] 未找到 .venv 虚拟环境！
    goto :failed
)

echo --------------------------------------------------
echo.
echo ==================================================
echo               环境安装成功！
echo ==================================================
echo.

echo 项目目录：
echo %PROJECT_DIR%
echo.

echo Python 虚拟环境目录：
echo %UV_PROJECT_ENVIRONMENT%
echo.

echo 如果需要在 PowerShell 中手动进入虚拟环境，可以执行：
echo .\.venv\Scripts\activate
echo.

echo ==================================================
echo 环境配置已全部完成，可以开始课程学习。
echo ==================================================
echo.

pause
set "EXIT_CODE=0"
goto :finish

:failed
pause
set "EXIT_CODE=1"

:finish
REM 恢复用户原来的控制台代码页，避免脚本结束后影响当前终端
if defined ORIGINAL_CODE_PAGE chcp %ORIGINAL_CODE_PAGE% >nul 2>&1
endlocal & exit /b %EXIT_CODE%
