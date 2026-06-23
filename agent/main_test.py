import os
import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def run_agent():
    server_params = StdioServerParameters(
        command="python",
        args=["/app/stdio_server.py"],
        env=None
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            steps = [
                {"tool": "fs_read", "args": {"path": "/workspace/backend/manage.py"}},
                {"tool": "docker_ps", "args": {}}
            ]
            print("Hardcoded steps:", steps)
            for step in steps:
                tool_name = step["tool"]
                tool_args = step.get("args", {})
                print(f"Calling tool: {tool_name} with args {tool_args}")
                result = await session.call_tool(tool_name, tool_args)
                print("Result:", result)
            print("Task completed.")

if __name__ == "__main__":
    asyncio.run(run_agent())
