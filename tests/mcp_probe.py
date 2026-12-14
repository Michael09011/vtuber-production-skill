"""Optional local stdio integration. Pass PSD2Live executable, test PSD, new directory."""

import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    script = Path(__file__).resolve().parents[1] / "scripts/production.py"
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(script), "mcp", *sys.argv[1:]],
        env={
            k: os.environ[k]
            for k in ("PATH", "PYTHONPATH", "HOME", "SystemRoot")
            if k in os.environ
        },
    )
    async with stdio_client(server) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        if [t.name for t in tools] != ["rig_local_psd"]:
            raise RuntimeError("unexpected tools")
        reply = await client.call_tool(tools[0].name, {})
        if reply.isError:
            raise RuntimeError("rig failed")
        print(reply.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
