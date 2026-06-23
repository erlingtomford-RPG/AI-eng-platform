import os, asyncio, subprocess
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ServerCapabilities
from mcp.server.models import InitializationOptions
import psycopg2, redis, requests

server = Server("ai-eng-mcp-stdio")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(name="fs_read", description="Read a file", inputSchema={"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}),
        Tool(name="fs_write", description="Write content to a file", inputSchema={"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}),
        Tool(name="terminal_exec", description="Execute a shell command", inputSchema={"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}),
        Tool(name="docker_ps", description="List running Docker containers", inputSchema={"type":"object","properties":{}}),
        Tool(name="git_status", description="Show git status", inputSchema={"type":"object","properties":{"repo_path":{"type":"string","default":"/workspace"}}}),
        Tool(name="postgres_query", description="Run a PostgreSQL query", inputSchema={"type":"object","properties":{"query":{"type":"string"},"dbname":{"type":"string","default":os.environ.get("POSTGRES_DB","ai_eng")},"user":{"type":"string","default":os.environ.get("POSTGRES_USER","ai_eng_user")},"password":{"type":"string","default":os.environ.get("POSTGRES_PASSWORD","secure_password")},"host":{"type":"string","default":os.environ.get("POSTGRES_HOST","postgres")},"port":{"type":"string","default":os.environ.get("POSTGRES_PORT","5432")}},"required":["query"]}),
        Tool(name="redis_get", description="Get a Redis key", inputSchema={"type":"object","properties":{"key":{"type":"string"}},"required":["key"]}),
        Tool(name="browser_navigate", description="Navigate to URL and return title", inputSchema={"type":"object","properties":{"url":{"type":"string"}},"required":["url"]}),
        Tool(name="browser_action", description="Navigate and execute JavaScript", inputSchema={"type":"object","properties":{"url":{"type":"string"},"script":{"type":"string"}},"required":["url","script"]}),
        Tool(name="browser_click", description="Click element", inputSchema={"type":"object","properties":{"url":{"type":"string"},"selector":{"type":"string"}},"required":["url","selector"]}),
        Tool(name="browser_fill", description="Fill input", inputSchema={"type":"object","properties":{"url":{"type":"string"},"selector":{"type":"string"},"text":{"type":"string"}},"required":["url","selector","text"]}),
        Tool(name="browser_screenshot", description="Take screenshot", inputSchema={"type":"object","properties":{"url":{"type":"string"},"path":{"type":"string"}},"required":["url","path"]}),
        Tool(name="django_test", description="Run Django tests inside the backend container", inputSchema={"type":"object","properties":{"path":{"type":"string","default":""},"args":{"type":"string","default":""}}}),
        Tool(name="npm_test", description="Run npm test", inputSchema={"type":"object","properties":{"cwd":{"type":"string","default":"/workspace/frontend"},"args":{"type":"string","default":""}}}),
        Tool(name="ml_train", description="Train ML model", inputSchema={"type":"object","properties":{"dataset_path":{"type":"string"}},"required":["dataset_path"]}),
        Tool(name="ml_predict", description="Use trained model", inputSchema={"type":"object","properties":{"features":{"type":"array"}},"required":["features"]}),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "fs_read":
        with open(arguments["path"], "r") as f:
            return [TextContent(type="text", text=f.read())]
    elif name == "fs_write":
        with open(arguments["path"], "w") as f:
            f.write(arguments["content"])
        return [TextContent(type="text", text="File written.")]
    elif name == "terminal_exec":
        proc = await asyncio.create_subprocess_shell(arguments["command"], stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        stdout, stderr = await proc.communicate()
        return [TextContent(type="text", text=stdout.decode()+stderr.decode())]
    elif name == "docker_ps":
        proc = await asyncio.create_subprocess_shell("docker ps", stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        stdout, _ = await proc.communicate()
        return [TextContent(type="text", text=stdout.decode())]
    elif name == "git_status":
        cwd = arguments.get("repo_path", "/workspace")
        proc = await asyncio.create_subprocess_shell("git status", stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, cwd=cwd)
        stdout, stderr = await proc.communicate()
        return [TextContent(type="text", text=stdout.decode()+stderr.decode())]
    elif name == "postgres_query":
        conn = psycopg2.connect(dbname=arguments.get("dbname", os.environ.get("POSTGRES_DB")), user=arguments.get("user", os.environ.get("POSTGRES_USER")), password=arguments.get("password", os.environ.get("POSTGRES_PASSWORD")), host=arguments.get("host", os.environ.get("POSTGRES_HOST")), port=arguments.get("port", os.environ.get("POSTGRES_PORT")))
        cur = conn.cursor()
        cur.execute(arguments["query"])
        try: rows = cur.fetchall()
        except: rows = "Query executed."
        cur.close(); conn.close()
        return [TextContent(type="text", text=str(rows))]
    elif name == "redis_get":
        r = redis.Redis(host=os.environ.get("REDIS_HOST","redis"), port=6379, db=0)
        val = r.get(arguments["key"])
        return [TextContent(type="text", text=str(val))]
    elif name == "browser_navigate":
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(arguments["url"], timeout=15000)
            title = await page.title()
            await browser.close()
            return [TextContent(type="text", text=f"Page title: {title}")]
    elif name == "browser_action":
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(arguments["url"], timeout=15000)
            result = await page.evaluate(arguments["script"])
            await browser.close()
            return [TextContent(type="text", text=str(result))]
    elif name == "browser_click":
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(arguments["url"], timeout=15000)
            await page.click(arguments["selector"])
            await browser.close()
            return [TextContent(type="text", text=f"Clicked {arguments['selector']}")]
    elif name == "browser_fill":
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(arguments["url"], timeout=15000)
            await page.fill(arguments["selector"], arguments["text"])
            await browser.close()
            return [TextContent(type="text", text=f"Filled {arguments['selector']} with '{arguments['text']}'")]
    elif name == "browser_screenshot":
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(arguments["url"], timeout=15000)
            await page.screenshot(path=arguments["path"])
            await browser.close()
            return [TextContent(type="text", text=f"Screenshot saved to {arguments['path']}")]
    elif name == "django_test":
        cmd = f"docker exec django_backend python manage.py test {arguments.get('path', '')} {arguments.get('args', '')}"
        proc = await asyncio.create_subprocess_shell(cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        stdout, stderr = await proc.communicate()
        return [TextContent(type="text", text=stdout.decode()+stderr.decode())]
    elif name == "npm_test":
        cwd = arguments.get("cwd", "/workspace/frontend")
        proc = await asyncio.create_subprocess_shell(f"cd {cwd} && npm test -- {arguments.get('args','')}", stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        stdout, stderr = await proc.communicate()
        return [TextContent(type="text", text=stdout.decode()+stderr.decode())]
    elif name == "ml_train":
        resp = requests.get(f"http://ml_service:8001/train?dataset_path={arguments['dataset_path']}")
        return [TextContent(type="text", text=str(resp.json()))]
    elif name == "ml_predict":
        resp = requests.post("http://ml_service:8001/predict", json={"features": arguments["features"]})
        return [TextContent(type="text", text=str(resp.json()))]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read, write):
        init_options = InitializationOptions(server_name="ai-eng-mcp-stdio", server_version="0.1.0", capabilities=ServerCapabilities())
        await server.run(read, write, init_options)

if __name__ == "__main__":
    asyncio.run(main())
