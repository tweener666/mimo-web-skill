---
name: mimo-web
description: 为通过 ccswitch 等工具接入 MiMo 等第三方模型的 Claude Code 补回联网搜索与网页访问能力。
version: "1.0.0"
---

# MiMo Web — 联网搜索与网页访问

本 skill 通过 MiMo API 为 Claude Code 提供联网能力，支持三种操作：

## 工具路径

```bash
python tools/mimo_web.py <command> [args]
```

## 1. 搜索互联网

```bash
python tools/mimo_web.py search "搜索关键词"
```

可选参数：
- `--limit N` — 返回结果数量（默认 5）
- `--max-keywords N` — 搜索关键词数（默认 3）
- `--no-force` — 不强制搜索，由模型判断是否需要

返回 JSON 格式：
```json
{
  "query": "搜索关键词",
  "answer": "搜索结果摘要...",
  "results": [
    {"title": "...", "url": "...", "site_name": "...", "summary": "...", "publish_time": "..."}
  ],
  "count": 5
}
```

## 2. 访问指定网页

```bash
python tools/mimo_web.py fetch "https://example.com/article"
```

直接抓取指定 URL 的网页正文内容。返回 JSON：
```json
{
  "url": "https://...",
  "content": "网页正文文本...",
  "length": 12345
}
```

内容过长时自动截断为 15000 字符。自动尝试 trafilatura 提取（如已安装），否则用简单 HTML 解析。

## 3. 联网问答

```bash
python tools/mimo_web.py ask "今天武汉天气怎么样"
```

自动搜索并基于搜索结果生成回答，附带引用来源。

## 使用场景

| 用户需求 | 命令 |
|---|---|
| 搜索最新信息 | `search "关键词"` |
| 阅读某篇文章全文 | `fetch "https://..."` |
| 基于实时信息回答问题 | `ask "问题"` |
| 搜索后深入阅读某个结果 | 先 `search`，再 `fetch` 其中一个 URL |

## 注意事项

- 需要 `MIMO_API_KEY` 环境变量（在项目 `.env` 文件中配置）
- 依赖：`openai`、`python-dotenv`、`requests`（可选 `trafilatura`、`beautifulsoup4`）
- `fetch` 命令直接用 HTTP 请求抓取网页，不经过 MiMo API，不消耗 MiMo token
- `search` 和 `ask` 命令通过 MiMo API 调用，会消耗 token
- 网页抓取可能被目标网站拦截（反爬），如遇失败可尝试用 `search` 间接获取信息
