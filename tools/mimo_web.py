"""
MiMo Web Tools — 给 Claude Code 提供联网能力的工具集

用法:
    python tools/mimo_web.py search "搜索关键词"
    python tools/mimo_web.py fetch "https://example.com"
    python tools/mimo_web.py ask "基于搜索回答这个问题"

需要环境变量:
    MIMO_API_KEY — MiMo API 密钥
    可通过 .env 文件加载
"""

import os
import sys
import json
import argparse
import io
from urllib.parse import urlparse

# Windows 终端 UTF-8 输出
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# 加载 .env（从项目根目录）
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except ImportError:
    pass

BASE_URL = "https://api.xiaomimimo.com/v1"
MODEL = "mimo-v2.5-pro"


def get_client():
    """获取 OpenAI 客户端（每次重新读取环境变量，确保 .env 已加载）。"""
    api_key = os.environ.get("MIMO_API_KEY")
    if not api_key:
        print("ERROR: MIMO_API_KEY 未设置。", file=sys.stderr)
        print("请在项目根目录的 .env 文件中配置：MIMO_API_KEY=sk-xxxxxxxx", file=sys.stderr)
        print("或设置环境变量：export MIMO_API_KEY=sk-xxxxxxxx", file=sys.stderr)
        sys.exit(1)
    from openai import OpenAI
    return OpenAI(api_key=api_key, base_url=BASE_URL)


# ── 搜索 ──────────────────────────────────────────────────────

def cmd_search(query: str, limit: int = 5, max_keywords: int = 3, force: bool = True):
    """调用 MiMo 联网搜索，返回结构化结果。"""
    client = get_client()

    completion = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": f"搜索: {query}"}],
        max_completion_tokens=2048,
        tools=[{
            "type": "web_search",
            "max_keyword": max_keywords,
            "force_search": force,
            "limit": limit,
            "user_location": {
                "type": "approximate",
                "country": "China",
            }
        }],
        tool_choice="auto",
        extra_body={"thinking": {"type": "disabled"}},
    )

    msg = completion.choices[0].message

    results = []
    if msg.annotations:
        for ref in msg.annotations:
            results.append({
                "title": getattr(ref, "title", "") or "",
                "url": getattr(ref, "url", "") or "",
                "site_name": getattr(ref, "site_name", "") or "",
                "summary": getattr(ref, "summary", "") or "",
                "publish_time": getattr(ref, "publish_time", "") or "",
            })

    output = {
        "query": query,
        "answer": msg.content or "",
        "results": results,
        "count": len(results),
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


# ── 抓取网页 ──────────────────────────────────────────────────

def fetch_url_content(url: str) -> str:
    """抓取网页并提取正文文本。"""
    import requests
    from html.parser import HTMLParser

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        resp = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        html = resp.text
    except Exception as e:
        return f"ERROR: 无法访问 {url} — {e}"

    # 优先用 trafilatura（如果安装了的话）
    try:
        import trafilatura
        text = trafilatura.extract(html, include_comments=False, include_tables=True)
        if text and len(text) > 100:
            return text
    except ImportError:
        pass

    # 回退：简单提取
    class TextExtractor(HTMLParser):
        def __init__(self):
            super().__init__()
            self.result = []
            self.skip_tags = {"script", "style", "nav", "header", "footer", "aside"}
            self._skip_depth = 0

        def handle_starttag(self, tag, attrs):
            if tag in self.skip_tags:
                self._skip_depth += 1

        def handle_endtag(self, tag):
            if tag in self.skip_tags and self._skip_depth > 0:
                self._skip_depth -= 1

        def handle_data(self, data):
            if self._skip_depth == 0:
                text = data.strip()
                if text:
                    self.result.append(text)

    extractor = TextExtractor()
    extractor.feed(html)
    text = "\n".join(extractor.result)

    # 截断过长内容
    if len(text) > 15000:
        text = text[:15000] + "\n\n... (内容已截断，共 {} 字符)".format(len(text))

    return text


def cmd_fetch(url: str):
    """抓取指定 URL 的网页内容。"""
    parsed = urlparse(url)
    if not parsed.scheme:
        url = "https://" + url

    content = fetch_url_content(url)

    output = {
        "url": url,
        "content": content,
        "length": len(content),
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


# ── 提问（搜索+回答） ────────────────────────────────────────

def cmd_ask(question: str, limit: int = 5):
    """搜索后基于结果回答问题。"""
    client = get_client()

    completion = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个联网助手。请根据搜索结果回答用户问题。"
                    "回答时引用来源，格式为 [来源名](URL)。"
                    "如果搜索结果不足以回答，如实说明。"
                )
            },
            {"role": "user", "content": question}
        ],
        max_completion_tokens=4096,
        tools=[{
            "type": "web_search",
            "max_keyword": 5,
            "force_search": True,
            "limit": limit,
            "user_location": {
                "type": "approximate",
                "country": "China",
            }
        }],
        tool_choice="auto",
    )

    msg = completion.choices[0].message

    results = []
    if msg.annotations:
        for ref in msg.annotations:
            results.append({
                "title": getattr(ref, "title", "") or "",
                "url": getattr(ref, "url", "") or "",
                "site_name": getattr(ref, "site_name", "") or "",
            })

    output = {
        "question": question,
        "answer": msg.content or "",
        "sources": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


# ── CLI ───────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="MiMo Web Tools — 为 Claude Code 提供联网搜索与网页抓取能力"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # search
    p_search = sub.add_parser("search", help="搜索互联网")
    p_search.add_argument("query", help="搜索关键词")
    p_search.add_argument("--limit", type=int, default=5, help="结果数量 (默认5)")
    p_search.add_argument("--max-keywords", type=int, default=3, help="最大关键词数 (默认3)")
    p_search.add_argument("--no-force", action="store_true", help="不强制搜索")

    # fetch
    p_fetch = sub.add_parser("fetch", help="访问指定URL并提取内容")
    p_fetch.add_argument("url", help="要访问的网页URL")

    # ask
    p_ask = sub.add_parser("ask", help="联网搜索并回答问题")
    p_ask.add_argument("question", help="要问的问题")
    p_ask.add_argument("--limit", type=int, default=5, help="搜索结果数量 (默认5)")

    args = parser.parse_args()

    if args.command == "search":
        cmd_search(args.query, limit=args.limit, max_keywords=args.max_keywords, force=not args.no_force)
    elif args.command == "fetch":
        cmd_fetch(args.url)
    elif args.command == "ask":
        cmd_ask(args.question, limit=args.limit)


if __name__ == "__main__":
    main()
