# Claude Code 项目配置

## 联网能力

本项目通过 MiMo API 提供联网搜索和网页访问能力。

- Skill 文件：`.claude/skills/mimo-web.md`
- 工具脚本：`tools/mimo_web.py`
- API 配置：`.env` 中的 `MIMO_API_KEY`

### 可用命令

```bash
# 搜索
python tools/mimo_web.py search "关键词"

# 访问网页
python tools/mimo_web.py fetch "https://example.com"

# 联网问答
python tools/mimo_web.py ask "问题"
```
