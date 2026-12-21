"""Parent-child JSONL provider demonstration. No server, no credential options."""
import argparse
import asyncio
import sys
from .acp import mock_turn
from .protocol import MAX_BYTES, ProtocolError, strict_load, dump, encode_prompt, validate_response


async def complete(request):
    raw = await mock_turn(encode_prompt(request))
    return {"id":request["id"],"result":validate_response(raw,request)}


def main():
    parser = argparse.ArgumentParser(description="Mock-only local provider protocol")
    parser.add_argument("--backend", choices=["mock", "vibe"], required=True)
    args = parser.parse_args()
    if args.backend == "vibe":
        parser.error("Live Vibe is disabled: tool isolation and authorization gates unresolved")
    while True:
        line = sys.stdin.buffer.readline(MAX_BYTES + 1)
        if not line:
            break
        if len(line) > MAX_BYTES:
            print('{"error":"frame too large; closing"}', flush=True)
            return 2
        try:
            request = strict_load(line)
            result = asyncio.run(complete(request))
            print(dump(result), flush=True)
        except (ProtocolError, TimeoutError, OSError, ValueError, RecursionError):
            print('{"error":"request rejected"}', flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
