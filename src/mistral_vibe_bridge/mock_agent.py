"""Deterministic fake ACP peer, no credentials, tools or network."""
import json
import sys


def send(value):
    print(json.dumps({"jsonrpc":"2.0", **value}), flush=True)


for line in sys.stdin:
    frame = json.loads(line)
    method, rid = frame["method"], frame["id"]
    if method == "initialize":
        result = {"protocolVersion":1,"agentCapabilities":{},"authMethods":[]}
    elif method == "session/new":
        result = {"sessionId":"mock-session"}
    elif method == "session/prompt":
        payload = frame["params"]["prompt"][0]["text"].split("\nREQUEST_JSON:\n", 1)[1]
        request = json.loads(payload)
        trigger = request["messages"][-1].get("content")
        if trigger == "mock:native_tool":
            send({"method":"session/request_permission","id":"callback","params":{"sessionId":"mock-session"}})
            continue
        if trigger == "mock:wrong_session":
            send({"method":"session/update","params":{"sessionId":"other","update":{"sessionUpdate":"agent_message_chunk","content":{"type":"text","text":"bad"}}}})
            continue
        if trigger == "mock:incomplete":
            send({"id":rid,"result":{"stopReason":"cancelled"}})
            continue
        # A deterministic fixture, NOT model inference. Propose a tool when
        # the caller asks for it; the outer harness remains the executor.
        if request["messages"][-1].get("content") == "mock:call_echo":
            answer = {"type":"tool_calls","tool_calls":[{"id":"mock_call_1","name":"echo","arguments":{"text":"hello"}}]}
        else:
            answer = {"type":"text","text":"Mock response; no inference performed."}
        raw = json.dumps(answer)
        for part in (raw[:len(raw)//2], raw[len(raw)//2:]):
            send({"method":"session/update","params":{"sessionId":"mock-session","update":{"sessionUpdate":"agent_message_chunk","content":{"type":"text","text":part}}}})
        result = {"stopReason":"end_turn"}
    else:
        send({"id":rid,"error":{"code":-32601,"message":"Unsupported"}})
        continue
    send({"id":rid,"result":result})
