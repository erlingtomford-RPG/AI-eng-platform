import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def main():
    server_params = StdioServerParameters(command='python', args=['/app/stdio_server.py'])
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            res = await session.call_tool('browser_screenshot', {
                'url': 'http://frontend:3000',
                'path': '/workspace/ui_test.png'
            })
            print(res)

asyncio.run(main())
