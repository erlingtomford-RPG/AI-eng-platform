import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def main():
    server_params = StdioServerParameters(command='python', args=['/app/stdio_server.py'])
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
            # The result is an object with .tools (list of Tool)
            for t in result.tools:
                print(t.name)

asyncio.run(main())
