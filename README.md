# mistral-vibe-bridge

Unofficial, **mock-only** research prototype of a credential-blind ACP-to-model-provider adapter for local AI harnesses. Not affiliated with Mistral AI.

Unlike an agent delegation adapter, the outer harness owns the full conversation, tools, MCP servers, approvals, execution and agent loop. The proposed future backend is the official, unmodified `vibe-acp` process, communicating over anonymous child-process pipes. No credential handling, private inference endpoints, network listener or quota reclassification.

**Live Vibe is intentionally disabled.** Source inspection found configuration-level tool filters but no reliable ACP-level attestation that all native tools, hooks, plugins and connectors are inactive. Moreover, billing documentation expressly places third-party harness usage on the API allowance. Obtain written authorization for this particular use before enabling live integration. See [findings](docs/UPSTREAM.md) and [legal notes](docs/LEGAL.md).

## Current working prototype

```text
Outer harness -> JSONL stdio or Python complete(request)
             -> strict schema validation and transcript serialization
             -> fresh mock ACP child over stdio (initialize/new/prompt)
             <- text chunks / stop reason
             <- validated text or tool-call proposals
Outer harness alone decides whether to execute tool calls.
```

Install on Python 3.10+ and try the offline fixture:

```bash
python -m pip install -e .
mistral-vibe-bridge --backend mock
```

Send one JSON object per line (no HTTP):
```json
{"id":"r1","messages":[{"role":"user","content":"mock:call_echo"}],"tools":[{"name":"echo","description":"Echo text","parameters":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"],"additionalProperties":false}}]}
```
The fake ACP peer produces a proposal for `echo`, which is validated against the declared schema. Nothing executes it. Feed the returned call and your own tool result back in a new full transcript. The mock is deterministic and does no inference.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

See [SPEC](SPEC.md), [SECURITY](SECURITY.md), [ROADMAP](ROADMAP.md), [transport design](docs/TRANSPORTS.md), [upstream evidence](docs/UPSTREAM.md).

There is no Pi, Hermes or OpenCode plugin yet. No streaming model deltas, live token accounting, or OpenAI-compatible API is claimed. JSON output is buffered until validated; tool proposals must never execute from a partial response.
