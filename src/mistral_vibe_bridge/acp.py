"""Minimal ACP stdio wire experiment against the bundled mock only.

No arbitrary executable, live agent, authentication, or network transport.
"""
from __future__ import annotations

import asyncio
import sys
import tempfile
from pathlib import Path
from .protocol import MAX_BYTES, ProtocolError, dump, strict_load


async def mock_turn(prompt: str, *, timeout: float = 10.0) -> str:
    # Absolute interpreter and fixture, isolated mode, empty child environment.
    # This transport intentionally cannot dispatch to vibe-acp.
    fixture = str(Path(__file__).with_name("mock_agent.py").resolve())
    with tempfile.TemporaryDirectory(prefix="vibe-bridge-test-") as cwd:
        proc = await asyncio.create_subprocess_exec(
            sys.executable, "-I", fixture, cwd=cwd, env={},
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=MAX_BYTES + 1,
        )
        chunks = []
        size = 0

        async def send(msg):
            proc.stdin.write((dump(msg) + "\n").encode())
            await proc.stdin.drain()

        async def ask(number, method, params, session=None):
            nonlocal size
            await send({"jsonrpc":"2.0","id":number,"method":method,"params":params})
            while True:
                data = await proc.stdout.readline()
                if not data:
                    raise ProtocolError("ACP peer closed")
                msg = strict_load(data)
                if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
                    raise ProtocolError("invalid ACP frame")
                if "method" in msg:
                    # Any callback is rejected. Never forward a native tool.
                    if "id" in msg:
                        await send({"jsonrpc":"2.0","id":msg["id"],"error":{"code":-32601,"message":"Unsupported"}})
                        raise ProtocolError("unexpected ACP callback")
                    if msg["method"] != "session/update":
                        raise ProtocolError("unexpected ACP notification")
                    params = msg.get("params", {})
                    update = params.get("update", {})
                    if params.get("sessionId") != session or update.get("sessionUpdate") != "agent_message_chunk":
                        raise ProtocolError("unexpected ACP update")
                    content = update.get("content", {})
                    if content.get("type") != "text" or not isinstance(content.get("text"), str):
                        raise ProtocolError("unexpected ACP content")
                    text = content["text"]
                    size += len(text.encode())
                    if size > MAX_BYTES:
                        raise ProtocolError("response too large")
                    chunks.append(text)
                    continue
                if msg.get("id") != number or "error" in msg or "result" not in msg:
                    raise ProtocolError("ACP request failed")
                return msg["result"]

        async def exchange():
            init = await ask(1, "initialize", {"protocolVersion":1,"clientCapabilities":{},"clientInfo":{"name":"mistral-vibe-bridge-mock","version":"0.1.0"}})
            if init.get("protocolVersion") != 1:
                raise ProtocolError("unsupported protocol")
            sid = (await ask(2, "session/new", {"cwd":cwd,"mcpServers":[]})).get("sessionId")
            if not isinstance(sid, str) or not sid:
                raise ProtocolError("invalid session")
            reply = await ask(3, "session/prompt", {"sessionId":sid,"prompt":[{"type":"text","text":prompt}]}, sid)
            if reply.get("stopReason") != "end_turn":
                raise ProtocolError("incomplete ACP turn")
            return "".join(chunks)

        try:
            return await asyncio.wait_for(exchange(), timeout)
        finally:
            if proc.returncode is None:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
            await proc.wait()
