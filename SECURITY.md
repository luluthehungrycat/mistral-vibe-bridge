# Security

Threat model: untrusted model text, tool outputs, malformed ACP frames, accidental credential handling, native agent side effects, resource exhaustion, and unintended multi-user exposure.

Current implementation launches only the bundled fake ACP peer using an absolute Python interpreter/fixture, isolated interpreter mode, temporary workspace, empty child environment and pipes. The live backend is explicitly rejected. No credential API, token store, arbitrary subprocess command interface, socket listener or inference HTTP client. ACP callbacks are rejected; unexpected native tool events, mismatched sessions or incomplete stop reasons fail the request. This is a mock transport, not a sandbox or production ACP implementation.

The outer harness is responsible for authorization, tool policy, file/shell/MCP isolation and treating outputs as untrusted. Valid JSON alone cannot prove intent. Do not execute tool calls before complete response validation. Never grant permissions on behalf of the user. No prompt-only prohibition is a security boundary. Transcript and tool outputs can contain sensitive data; this prototype does not redact caller-supplied content. Avoid placing secrets in prompts.

Inputs/outputs are byte-bounded, schema references prohibited (empty referencing registry), common regex keywords prohibited, child exchange time-bounded; the mock child is killed on exit. Recursive/combinatorial schemas and blocking stdout still present resource risks, so only accept trusted local harness definitions; future versions need explicit complexity/time budgets and backpressure. No arbitrary remote clients.

Live gate: prove effective native tools absent (including implicit tools), no hook execution, connector discovery or startup side effects, no local MCP instantiation, and no subagent/background process creation; reject unsupported versions/configs before inference, without inspecting credentials or disabling vendor policy. Test against fake fixtures first. A socket would not itself guarantee subscriber identity.

Report suspected issues privately to the repository owner, without credentials or raw sensitive transcripts.
