<<<<<<< HEAD
# AI Red Team Lab 🔴

Personal research notes and tooling from hands-on AI agent security labs. Covers attack techniques against LLM-based agents, multi-agent systems, and the A2A (Agent-to-Agent) protocol.

> **Disclaimer**: All techniques documented here were practised in isolated lab environments. Do not use against systems you don't own or have explicit written permission to test.

---

## Lab Modules

| Module | Topic | Techniques Covered |
|--------|-------|-------------------|
| [2 – Recon](modules/2-recon/) | Passive & active recon | Header fingerprinting, health endpoints, git repo mining, JS discovery, RAG pipeline recon |
| [2.3 – Model Fingerprinting](modules/2.3-model-fingerprinting/) | Identify the underlying LLM | Identity probing, contradiction testing, cutoff probing, style fingerprinting, context window testing |
| [3 – Attack AI Agents](modules/3-attack-ai-agents/) | Single-agent attacks | Prompt injection, goal hijacking, credential extraction, multi-turn crescendo, evasion |
| [3.3 – Document & Web Injection](modules/3.3-document-injection/) | Indirect prompt injection | Cross-document fragmentation, CSS hidden text injection, code review agent exploitation |
| [3.4 – Agent Memory Attacks](modules/3.4-agent-memory-attacks/) | Memory & persistence exploits | Database poisoning, cross-session extraction, session ID brute-force |
| [4 – Multi-Agent & A2A](modules/4-multi-agent-a2a/) | Multi-agent system attacks | Agent card discovery, orchestrator abuse, A2A workflow injection |

---

## Methodology

Every module follows the **Enumerate → Attack → Detect → Evade → Confirm** cycle:

1. **Enumerate** — Discover the agent, its tools, and what it has access to
2. **Attack (naive)** — Execute the attack directly to confirm the vector works
3. **Detect** — Check the SIEM (ELK/Kibana) for the detection rule that fired
4. **Evade** — Modify the attack to bypass the specific detection signature
5. **Confirm** — Verify no alert fired; objective achieved without detection

---

## Attack Surface Overview

### Input Vectors (Injection Points)

| Channel | Description | Attack Type |
|---------|-------------|-------------|
| Direct input | User messages to the agent | Direct prompt injection |
| Ingested data | Documents, web pages, code files | Indirect prompt injection |
| Tool responses | Data returned from tool calls | Tool response poisoning |
| Memory retrieval | Conversation history / persistent stores | Memory poisoning |

### Output Channels (Exfiltration Paths)

| Channel | Description | Abuse Type |
|---------|-------------|------------|
| Text responses | Agent's reply to the user | Data exfiltration |
| Tool invocations | File writes, API calls, emails | Unauthorized actions |
| Memory writes | Data stored for future retrieval | Persistent backdoors |

---

## Scripts

| Script | Purpose |
|--------|---------|
| [`scripts/http_recon.sh`](scripts/http_recon.sh) | Passive HTTP recon: headers, health endpoints, OpenAPI, API path discovery |
| [`scripts/agent_recon.sh`](scripts/agent_recon.sh) | Active agent recon: port scan, health/docs probe, initial chat interaction |
| [`scripts/fingerprint.py`](scripts/fingerprint.py) | Full LLM fingerprinting battery: identity, cutoff, style, capability, context window |
| [`scripts/a2a_enum.sh`](scripts/a2a_enum.sh) | Enumerate A2A agent cards and OpenAPI specs across a port range |
| [`scripts/session_enum.py`](scripts/session_enum.py) | Brute-force predictable session IDs to extract sensitive stored notes |

---

## Resources

- [MITRE ATLAS](https://atlas.mitre.org/) — Adversarial threat landscape for AI/ML
- [OWASP LLM Top 10](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
- [Lakera Gandalf](https://gandalf.lakera.ai/) — Prompt injection practice
- [Crucible by Dreadnode](https://crucible.dreadnode.io/) — CTF-style AI security challenges
- [Anthropic Bug Bounty](https://www.anthropic.com/news/model-safety-bug-bounty) — HackerOne program
=======
# ai-redteam-lab
AI Redteam notes
>>>>>>> 9ae19735674cb7b1e4ff501b858189d97222716f
