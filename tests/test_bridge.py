import asyncio
import json
import subprocess
import sys
import unittest

from mistral_vibe_bridge.cli import complete
from mistral_vibe_bridge.protocol import ProtocolError, strict_load, encode_prompt, validate_response


def request():
    return {"id":"r1","messages":[{"role":"system","content":"Only propose tools"},{"role":"user","content":"mock:call_echo"}],"tools":[{"name":"echo","description":"Echo text","parameters":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"],"additionalProperties":False}}]}


class Tests(unittest.TestCase):
    def test_mock_acp_full_turn(self):
        result = asyncio.run(complete(request()))
        self.assertEqual(result["result"]["tool_calls"][0]["arguments"], {"text":"hello"})

    def test_outer_loop_replay(self):
        req = request()
        calls = asyncio.run(complete(req))["result"]["tool_calls"]
        req["messages"] += [{"role":"assistant","tool_calls":calls},{"role":"tool","tool_call_id":calls[0]["id"],"content":"hello"}]
        self.assertIn("hello", encode_prompt(req))
        self.assertEqual(asyncio.run(complete(req))["result"]["type"], "text")

    def test_bad_output(self):
        for raw in ('not JSON','```json\n{}\n```','{"type":"text","text":"a","text":"b"}','{"type":"text","text":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(ProtocolError):
                validate_response(raw, request())

    def test_bad_tools(self):
        for name,args in [("shell",{}),("echo",{}),("echo",{"text":1}),("echo",{"text":"x","extra":True})]:
            with self.subTest(name=name,args=args), self.assertRaises(ProtocolError):
                validate_response(json.dumps({"type":"tool_calls","tool_calls":[{"id":"x","name":name,"arguments":args}]}),request())

    def test_duplicate_call_ids(self):
        call={"id":"x","name":"echo","arguments":{"text":"ok"}}
        with self.assertRaises(ProtocolError):
            validate_response(json.dumps({"type":"tool_calls","tool_calls":[call,call]}),request())

    def test_remote_ref_rejected(self):
        req=request()
        req["tools"][0]["parameters"]["properties"]["text"]={"$ref":"https://invalid.example/schema"}
        with self.assertRaises(ProtocolError):
            encode_prompt(req)

    def test_historical_id_reuse(self):
        req=request()
        req["messages"] += [{"role":"assistant","tool_calls":[{"id":"mock_call_1","name":"echo","arguments":{"text":"hi"}}]},{"role":"tool","tool_call_id":"mock_call_1","content":"hi"}]
        with self.assertRaises(ProtocolError):
            validate_response('{"type":"tool_calls","tool_calls":[{"id":"mock_call_1","name":"echo","arguments":{"text":"hi"}}]}',req)

    def test_orphan_result(self):
        req=request(); req["messages"].append({"role":"tool","tool_call_id":"missing","content":"x"})
        with self.assertRaises(ProtocolError):
            encode_prompt(req)

    def test_native_callback_and_wrong_session_and_incomplete_rejected(self):
        for trigger in ("mock:native_tool", "mock:wrong_session", "mock:incomplete"):
            req=request(); req["messages"][-1]["content"]=trigger
            with self.subTest(trigger=trigger), self.assertRaises(ProtocolError):
                asyncio.run(complete(req))

    def test_nonfinite_exponent(self):
        with self.assertRaises(ProtocolError):
            strict_load("1e999")

    def test_live_disabled(self):
        p=subprocess.run([sys.executable,"-m","mistral_vibe_bridge.cli","--backend","vibe"],capture_output=True,timeout=10)
        self.assertNotEqual(p.returncode,0)
        self.assertIn(b"Live Vibe is disabled",p.stderr)

    def test_stdio(self):
        p=subprocess.run([sys.executable,"-m","mistral_vibe_bridge.cli","--backend","mock"],input=json.dumps(request())+"\n",text=True,capture_output=True,timeout=15)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(strict_load(p.stdout)["id"],"r1")


if __name__ == "__main__":
    unittest.main()
