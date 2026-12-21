# Transport

Preferred: direct Python adapter (Hermes-like), or parent-child stdin/stdout IPC (language agnostic). Both avoid a listener, with the latter providing process lifecycle separation. ACP itself uses pipes to the agent. The current mock supports both interfaces.

Unix domain sockets: only research if a harness genuinely requires a separately running process. Use a private 0700 runtime directory, mode 0600 socket, verified same-UID peers on Linux, secure creation and cleanup; avoid socket forwarding and shared mounts. Same UID is not proof of subscription ownership; neither pipes nor a socket prevent a compromised owner process from relaying its own traffic. Inherited socketpairs may avoid a pathname/listener altogether. No TCP or HTTP listener planned for the seed. Local IPC does not make Vibe inference offline.
