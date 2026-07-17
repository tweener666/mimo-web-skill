@echo off
chcp 65001 >nul
echo 🔍 MiMo Web Skill 安装脚本
echo ==========================

REM 安装依赖
echo.
echo 📦 安装 Python 依赖...
pip install -r requirements.txt

REM 配置 .env
if not exist .env (
    copy .env.example .env >nul
    echo.
    echo 🔑 请输入你的 MiMo API Key (从 https://mimo.mi.com 获取):
    set /p api_key="> "
    if defined api_key (
        powershell -Command "(Get-Content .env) -replace 'sk-xxxxxxxxxxxxxxxx', '%api_key%' | Set-Content .env"
        echo ✅ API Key 已写入 .env
    ) else (
        echo ⚠️  未输入 Key，请手动编辑 .env 文件
    )
) else (
    echo ✅ .env 已存在，跳过配置
)

REM 测试
echo.
echo 🧪 运行测试...
python tools/mimo_web.py search "hello" --limit 1 >nul 2>&1 && echo ✅ 联网搜索测试通过！ || echo ❌ 测试失败，请检查 API Key

echo.
echo 🎉 安装完成！使用方式：
echo    python tools/mimo_web.py search "搜索关键词"
echo    python tools/mimo_web.py fetch "https://example.com"
echo    python tools/mimo_web.py ask "你的问题"
echo.
echo    或在本目录启动 Claude Code 自动获得联网能力：
echo    claude

pause
