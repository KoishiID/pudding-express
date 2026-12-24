"""Run a complete local client/server demo without contacting a model or changing config."""

import argparse
import asyncio
import base64
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

EXAMPLE = Path(__file__).resolve().parents[1] / "skills/pudding-creator/examples/moonlight.json"


async def demo(root):
    root.mkdir(exist_ok=True, parents=True)
    params = StdioServerParameters(
        command=sys.executable,
        args=["-I", "-m", "pudding_express.agent", "--workspace", str(root)],
    )
    async with stdio_client(params) as (rx, tx), ClientSession(rx, tx) as client:
        await client.initialize()
        names = {item.name for item in (await client.list_tools()).tools}
        need = {
            "pudding_from_chat",
            "pudding_prepare",
            "pudding_draw",
            "pudding_revise",
            "pudding_inspect",
        }
        if not need <= names:
            raise RuntimeError("Update the installed agent tools")
        drawing = json.loads(EXAMPLE.read_text(encoding="utf8"))
        result = await client.call_tool("pudding_from_chat", drawing)
        if result.isError:
            raise RuntimeError(result.content[0].text)
        info = json.loads(result.content[0].text)
        work_id = info["work_id"]
        review = await client.call_tool("pudding_inspect", {"work_id": work_id})
        if review.isError:
            raise RuntimeError(review.content[0].text)
        folder = root / "works" / work_id
        if (
            base64.b64decode(result.content[1].data) != (folder / "proof.png").read_bytes()
            or base64.b64decode(review.content[-1].data)
            != (folder / "pudding.png").read_bytes()
            or not (folder / "Pudding.html").is_file()
        ):
            raise RuntimeError("Unexpected image or delivery")
        print("Connected:", ", ".join(sorted(names)))
        print("Work ID:", work_id)
        print("Inspect:", folder / "proof.png")
        print("Open:", folder / "Pudding.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path("private/agent-demo"))
    asyncio.run(demo(parser.parse_args().workspace.resolve()))
