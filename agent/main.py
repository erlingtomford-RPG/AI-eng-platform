import os, json, asyncio, requests, re
from openai import OpenAI
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
from memory import load_memory

LLM_BASE = os.environ["LLM_API_BASE"]
LLM_MODEL = os.environ["LLM_MODEL"]
LLM_API_KEY = os.environ["LLM_API_KEY"]

client = OpenAI(base_url=LLM_BASE, api_key=LLM_API_KEY)
BROADCAST_URL = "http://backend:8000/api/broadcast/"

def broadcast(msg_type, payload):
    try:
        requests.post(BROADCAST_URL, json={"type": msg_type, "payload": payload}, timeout=2)
    except:
        pass

def format_tool_spec(tool):
    props = tool.inputSchema.get("properties", {})
    required = tool.inputSchema.get("required", [])
    args = [f"{n}: {i.get('type','any')}{' (required)' if n in required else ''}" for n, i in props.items()]
    return f"{tool.name}({', '.join(args)}) - {tool.description}"

def clean_code(raw_code: str) -> str:
    code = raw_code.strip()
    if code.startswith("```"):
        lines = code.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        code = "\n".join(lines)
    return code

def parse_steps(raw_text, valid_tool_names):
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3]
    # Remove single-line comments (//) from JSON text
    text = re.sub(r'//[^\n]*', '', text)
    try:
        items = json.loads(text)
    except:
        print("JSON parse failed. Raw:", raw_text)
        return None
    if isinstance(items, dict):
        items = items.get("steps") or items.get("plan") or [items]
    if not isinstance(items, list):
        print("Not a list:", items)
        return None
    steps = []
    for item in items:
        if not isinstance(item, dict):
            continue
        tool = None
        args = {}
        for key, value in item.items():
            if key in valid_tool_names:
                tool = key
                if isinstance(value, dict):
                    args = value
                break
        if not tool:
            tool = item.get("tool") or item.get("action") or item.get("name")
            if not tool:
                keys = [k for k in item.keys() if k not in ("args","parameters","params","content","path")]
                if len(keys) == 1:
                    tool = keys[0]
                else:
                    print("Cannot find tool name in:", item)
                    continue
            args = item.get("args") or item.get("parameters") or item.get("params") or {}
        if not isinstance(args, dict):
            args = {}
        for key, value in item.items():
            if key not in ("tool","action","name","args","parameters","params","content","path") and key != tool:
                args[key] = value
        if "path" in item and "path" not in args:
            args["path"] = item["path"]
        if "content" in item and "content" not in args:
            args["content"] = item["content"]
        if tool == "fs_write" and "content" in args:
            args["content"] = clean_code(args["content"])
        if tool not in valid_tool_names:
            if "path" in args and "content" in args:
                tool = "fs_write"
            else:
                print(f"Unknown tool '{tool}', skipping")
                continue
        steps.append({"tool": tool, "args": args})
    return steps

async def run_agent(initial_task):
    server_params = StdioServerParameters(command="python", args=["/app/stdio_server.py"], env=None)
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            tool_list = tools_result.tools
            tool_specs = "\n".join([format_tool_spec(t) for t in tool_list])
            valid_tool_names = {t.name for t in tool_list}

            memory = load_memory()
            print("Past fixes loaded:", len(memory["fixes"]))

            task = initial_task
            for attempt in range(3):
                print(f"\n--- Attempt {attempt+1} ---")
                broadcast("agent_start", {"agent": "Planner"})

                planner_prompt = (
                    f"You have these tools:\n{tool_specs}\n\n"
                    f"Task: {task}\n"
                    f"Return ONLY a JSON array with the necessary steps. Use the exact tool names. Do NOT include comments in the JSON."
                )
                resp = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=[{"role":"system","content":"You are a planner. Output JSON only. No comments in JSON."},
                              {"role":"user","content":planner_prompt}],
                    temperature=0.1, max_tokens=1000
                )
                raw = resp.choices[0].message.content.strip()
                print("RAW:", raw[:500])
                steps = parse_steps(raw, valid_tool_names)
                if steps is None or len(steps) == 0:
                    print("No valid steps, retrying...")
                    continue
                print("Steps:", steps)

                for step in steps:
                    tn = step["tool"]
                    ta = step["args"]
                    print(f"Calling {tn} with {ta}")
                    broadcast("agent.log", {"message": f"Calling {tn}"})
                    result = await session.call_tool(tn, ta)
                    print(result)
                    broadcast("agent.log", {"message": str(result)[:300]})

                broadcast("agent_end", {"agent": "Planner"})
                print("Task completed successfully.")
                break
            else:
                print("Max retries reached.")

if __name__ == "__main__":
    # Change this task to whatever you want the AI to build
    task = "Use the browser_navigate tool to go to http://example.com, then use the browser_screenshot tool to save a screenshot to /workspace/screenshot.png"
    asyncio.run(run_agent(task))
