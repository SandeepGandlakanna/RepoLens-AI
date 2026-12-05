import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_mcp_client():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server.server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP server connected successfully")

            tools = await session.list_tools()

            print("\nAvailable tools:")

            for tool in tools.tools:
                print(tool.name)

            result = await session.call_tool(
                "get_repository_info",
                arguments={
                    "repo_url": "https://github.com/fastapi/fastapi"
                }
            )

            print("\nTool response:")

            for content in result.content:
                print(content.text)


if __name__ == "__main__":
    asyncio.run(test_mcp_client())