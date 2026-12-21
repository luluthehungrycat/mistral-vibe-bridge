# Source-level feasibility, 2026-12-21

Inspected mistralai/mistral-vibe main using GitHub, Context7 and gh-grep. Main is moving; this is a source review, not a release compatibility certification. No authenticated Vibe run occurred.

| Requirement | Evidence | Conclusion |
|---|---|---|
| ACP transport | [entrypoint.py](https://github.com/mistralai/mistral-vibe/blob/main/vibe/acp/entrypoint.py), official executable expects stdio pipes | Supported |
| Tool filtering | [README](https://github.com/mistralai/mistral-vibe/blob/main/README.md), enabled_tools/disabled_tools glob filters; gh-grep found tool filtering and configuration tests | A wildcard exclusion is plausible for filtered tool sets; empty enabled_tools is NOT a proven deny-all. No end-to-end guarantee. |
| ACP session override | [agent.py](https://github.com/mistralai/mistral-vibe/blob/main/vibe/acp/agent.py) around lines 874–904, 999–1023: new_session discards kwargs; constructs SessionOptions with cwd, workspace roots, projected MCP and internally selected disabled_tools | Cannot pass arbitrary filters or system prompt via new_session in inspected code. Empty mcpServers does not establish absence of configured MCP. |
| Hooks and plugins | [built-in Vibe skill](https://github.com/mistralai/mistral-vibe/blob/main/vibe/plugins/builtins/vibe/skills/vibe/SKILL.md) documents session_start, pre/post_llm, post_agent, etc.; [runtime](https://github.com/mistralai/mistral-vibe/blob/main/vibe/app_server/_runtime.py) loads plugin and connector sources | Tool denial does not prove no hooks/startup side effects. |
| Custom system instructions | runtime uses options.system_prompt or profile prompts, then adds runtime/project guidance. CLI has --system-prompt-file; ACP new_session ignores extras. | User-configured prompt/profile likely affects ACP; not arbitrary per-call system-role override. |
| Structured output | README describes -p --output json as serialized messages, not constrained model generation; ACP prompt streams agent text via session/update | No verified ACP JSON-schema response constraint. Strict prompt + parser is lossy, not guaranteed. |
| Conversation replay | agent.py load_session uses ResumeSessionIntent and replay_session_updates; prompt takes content blocks and session id | Existing Vibe sessions replay their own history, not arbitrary supplied role messages. Fresh session + serialized transcript approximates context; not native replay. |
| External tools | JSON proposal schema is our design; ACP native tool events are reports of Vibe agent activity | Text-based emulation is plausible, reliability unknown on real Vibe. No native model function call passthrough established. |

Do not confuse the internal app-server with the public ACP interface; no private protocol calls are part of this design. Context7 returned configuration, CLI flags, and lifecycle hook docs. gh-grep corroborated enabled_tools filtering; system_prompt search in ACP had no results, several further grep calls failed. Direct source inspection was decisive. Future work should pin release/commit and verify effective runtime behavior via supported APIs and local tests, not infer safety from filtering docs.
