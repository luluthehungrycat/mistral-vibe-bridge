# mistral-vibe-bridge

**Unofficial, experimental, local-only ACP client/provider adapter for the unmodified Mistral Vibe `vibe-acp` agent.** Not affiliated with or endorsed by Mistral AI.

This project explores interoperability without handling Mistral credentials, replaying tokens, imitating private inference endpoints, or running an HTTP inference proxy. The core transport is **child-process stdio**; no TCP listener is opened by the bridge. The official Vibe process remains responsible for authentication, inference, subscription accounting, agent tools and approvals.

**Status:** experimental proof-of-concept; *not* an OpenAI- or Anthropic-compatible model API, not a fully general Pi/Hermes provider, and not yet tested against a live authenticated Vibe installation. The included CLI sends one text prompt to an ACP session and streams agent messages. The optional JSON-lines stdio mode is a small local adapter protocol for future harness integrations, **not ACP and not an inference API**.

## Why ACP?

Mistral [documents `vibe-acp` for third-party ACP clients](https://docs.mistral.ai/vibe/code/use-vibe-in-other-ides). `vibe -p` has different authentication semantics and is not the subscription-OIDC integration target. Our client launches `vibe-acp` as a child over standard pipes using the [official ACP Python SDK](https://github.com/agentclientprotocol/python-sdk).

```text
Own local program / harness
  └── mistral-vibe-bridge (Python ACP client)
        └── stdin/stdout pipes (no listening socket)
              └── official unmodified vibe-acp
                    └── Vibe-owned authentication, tools and inference
```

**Important:** avoiding a local listener reduces accidental exposure, but it does not prevent the official Vibe process from making normal network requests to Mistral. Nor does it prove subscription usage through a generic adapter is contractually permitted.

## Getting started

Install an official Vibe release and complete sign-in **with Vibe itself**, not through this project. Have `vibe-acp` on your PATH. In an isolated Python 3.10+ environment:

```sh
python -m pip install -e .
mistral-vibe-bridge --cwd /path/to/your/project --prompt "Describe this codebase without making changes"
```

To exercise the local JSON-lines stdio adapter:

```sh
mistral-vibe-bridge --stdio --cwd /path/to/your/project
```

Send one JSON object per line, such as `{"type":"prompt","text":"Describe the project"}`. Output is newline-delimited objects (`update`, `result`, `error`); the process stays alive for multiple turns in one ACP session. Use `{"type":"close"}` to exit. `{"type":"cancel"}` can cancel an active turn. **This interface accepts only one active prompt at a time; it does not offer model-level completion semantics.**

For protocol-local tests that do **not** call Mistral:

```sh
python -m pip install -e '.[test]'
python -m pytest
```

## Explicit safety boundaries

- No key or token management, credential file reads, OIDC extraction, API-key input, or private inference API calls.
- Local stdio only in the initial implementation. Unix-domain sockets are evaluated in [docs/TRANSPORTS.md](docs/TRANSPORTS.md), **not exposed as a network service**.
- Never share a logged-in user's agent with another user or launch a hosted multi-tenant relay.
- Tool requests and permission requests from `vibe-acp` are **denied by default** in this demonstration. A future adapter must forward such approvals to the real interactive local user, with clear tool, path and command details.
- **The agent itself might still have local capabilities according to its configuration.** Run it in an isolated test workspace and verify its own permissions.
- No automatic authentication or switching. If Vibe reports authentication required, follow the official `vibe-acp --setup` or `vibe --setup` procedure outside the bridge, according to your installed version.
- Never claim Vibe-subscription billing is guaranteed, or that official ACP support overrides Mistral's consumer terms.

## Distribution and terms caveat

Mistral explicitly supports Vibe in third-party ACP IDE clients. Its [EEA consumer terms](https://legal.mistral.ai/terms/eu-consumers-terms-of-service/) nevertheless contain a broad restriction on integrating products offered to third parties absent authorization. **Publication of an open-source adapter does not itself settle that issue.** This project is research/prototype software pending clarification. See [docs/LEGAL.md](docs/LEGAL.md).

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [Transport comparison](docs/TRANSPORTS.md) · [Security](SECURITY.md) · [Specification](SPEC.md) · [Roadmap](ROADMAP.md) · [Legal and sources](docs/LEGAL.md) · [Contributing](CONTRIBUTING.md)
