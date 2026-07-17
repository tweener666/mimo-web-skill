# MiMo Web Skill 🔍

> 为通过 [ccswitch](https://github.com/nicepkg/ccswitch) 等工具接入第三方模型（如 [MiMo](https://mimo.mi.com)）的 Claude Code，补回联网搜索和网页访问能力。

## 背景

Claude Code 原生支持联网搜索。但当你通过 **ccswitch** 等网关工具将 Claude Code 的后端切换为 MiMo 等第三方模型时，这些模型默认没有启用联网功能，导致 Claude 无法搜索互联网、无法获取实时信息。

本项目利用 MiMo API 自带的 `web_search` 联网搜索能力，以 **Claude Code Skill** 的形式将其接入，让你的 Claude Code 重新拥有实时搜索、网页抓取和联网问答的能力。

## 功能

| 命令 | 功能 | 消耗 MiMo Token |
|---|---|---|
| `search "关键词"` | 搜索互联网，返回结构化结果 | ✅ |
| `fetch "https://..."` | 访问指定 URL，提取网页正文 | ❌ (纯 HTTP) |
| `ask "问题"` | 搜索 + AI 回答，附引用来源 | ✅ |

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/tweener666/mimo-web-skill.git
cd mimo-web-skill
```

### 2. 配置 API Key

前往 [MiMo 开放平台](https://mimo.mi.com) 获取 API Key，然后：

```bash
# 复制模板
cp .env.example .env

# 编辑 .env，填入你的 Key
# MIMO_API_KEY=sk-xxxxxxxxxxxxxxxx
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 开始使用

```bash
# 搜索
python tools/mimo_web.py search "2026世界人工智能大会"

# 访问网页
python tools/mimo_web.py fetch "https://news.qq.com"

# 联网问答
python tools/mimo_web.py ask "今天武汉天气怎么样"
```

## 作为 Claude Code Skill 使用

本项目内置了 Claude Code Skill 配置。在项目目录下启动 Claude Code 后，Claude 会自动加载 `.claude/skills/mimo-web.md`，在需要联网信息时自动调用这些工具。

```bash
cd mimo-web-skill
claude
# 现在你可以问 Claude 需要联网才能回答的问题了
```

## 命令详解

### `search` — 搜索互联网

```bash
python tools/mimo_web.py search "搜索关键词" [--limit N] [--max-keywords N] [--no-force]
```

返回 JSON：
```json
{
  "query": "搜索关键词",
  "answer": "AI 生成的摘要...",
  "results": [
    {"title": "...", "url": "...", "site_name": "...", "summary": "...", "publish_time": "..."}
  ],
  "count": 5
}
```

### `fetch` — 访问指定网页

```bash
python tools/mimo_web.py fetch "https://example.com/article"
```

直接用 HTTP 抓取网页并提取正文（不经过 MiMo API，不消耗 token）。返回 JSON：
```json
{
  "url": "https://...",
  "content": "网页正文文本...",
  "length": 12345
}
```

### `ask` — 联网问答

```bash
python tools/mimo_web.py ask "问题" [--limit N]
```

自动搜索并基于结果生成带引用来源的回答。

## 项目结构

```
mimo-web-skill/
├── .claude/
│   └── skills/
│       └── mimo-web.md    ← Claude Code Skill 定义
├── tools/
│   └── mimo_web.py        ← 核心工具脚本
├── .env.example            ← API Key 模板
├── .gitignore
├── CLAUDE.md               ← Claude Code 项目配置
├── README.md
├── requirements.txt
├── setup.sh                ← Linux/Mac 一键安装
├── setup.bat               ← Windows 一键安装
└── LICENSE
```

## 依赖

- **必需**：`openai`、`python-dotenv`、`requests`
- **可选**：`trafilatura`（更好的网页正文提取）、`beautifulsoup4`

## Contributing

Contributions are welcome! Feel free to open issues and pull requests.

## Contributors

- [tweener666](https://github.com/tweener666) — Creator & Maintainer

## 许可证

[MIT License](LICENSE)
