# Roadmap

## Phase 0 — offline protocol (implemented)
- Python callable, JSONL stdio frontend, fake ACP subprocess, bounded strict JSON and tool schema validation.
- Fresh transcript per request, synthetic tool proposals, replay of host tool results; test without credentials.

## Phase 1 — live prerequisites (blocked)
- Ask Mistral for authorization and billing interpretation for this model-provider use and distribution.
- Pin supported Vibe release and inspect official ACP capabilities and actual configuration precedence. Establish enforceable no-tools/no-hooks/no-MCP/no-connectors/no-subagents mode, including startup; official support may be required.
- Demonstrate no native tool execution under adversarial prompts, profile/config changes and runtime upgrades; never auto-approve or bypass controls.
- Verify prompt, cancellation, timeout, session teardown, data handling, stop reasons and truthful usage semantics against a supported test setup.
- If isolation or authorization cannot be established, retain mock-only status or use official direct API with appropriate terms.

## Phase 2 — host-specific adapters (proposed, unverified)
- Hermes Agent: inspect provider interface; prefer in-process Python adapter and map tool call IDs, history, stop reasons and failures. Determine provider plugin registration and discovery.
- Pi: inspect custom-provider streaming contract; implement thin TypeScript extension spawning JSONL child, translate message/tool definitions and validated proposals; ensure cancellation and stream end semantics.
- OpenCode: inspect provider SDK/custom fetch extension; if only HTTP endpoint configuration exists, investigate custom provider or UDS transport. No default localhost gateway.
- For each: test real host loop with mock, permissions, parallel calls, tool results, unsupported capabilities, restart/cancellation, no accidental double execution.
- Add CI, versioned protocol, request correlation for errors, bounded schemas, observability and optional cancellation before considering release.
