# References

## Multi-agent patterns from Spotify's Ads AI platform

Pratik Rasam (Spotify Ads), QCon AI Boston 2026, on InfoQ:
https://www.infoq.com/presentations/spotify-multi-agent-ai-architecture/

What we take from it (in our own words):

- **Patterns to compare.** The talk names a basic agent with tools, a sequential pipeline, a router, parallel fan-out/fan-in, and a generator–critic loop with a cap on rounds. Our designs A to E map to these, so the arena is a small independent test of patterns used in production.
- **Its trade-offs are our hypotheses.** Chains are slower and break when an early step fails; parallel agents don't share context and use more tokens; routers add delay and are a single point of failure; critic loops multiply cost. We measure how big each effect is.
- **Tracing before evals.** Evals without traces don't tell you much. Build telemetry first.
- **Three levels of evaluation.** Tool steps, deterministic checks, and an AI judge limited to what code can't check.
- **Judges find, checks prevent.** Every problem a judge finds becomes a new check in code.
- **Code where AI isn't needed.** Interpretation goes to agents; rules and data go to code that can be unit-tested. Run cheap checks first and return early to save tokens.
- **Tool design is prompt design.** Tool descriptions are read by the model; tools should match what the agent is trying to do, and errors should be structured so the agent can act on them. Fewer tools is safer.
- **Safeguards outside the agents**, so every agent runs under the same rules.
- Not useful for us: their Java, Google ADK, Bazel and team-ownership setup, which solves problems of a large organisation.

## InfoQ Software Architecture and Design Trends Report 2026

https://www.infoq.com/articles/architecture-trends-2026/ (published 24 December 2026; Rafał Gancarz, Thomas Betts, Leela Kumili, Daniel Bryant, Eran Stiller, Matt Foster). Summarised from the search preview and coverage elsewhere, because the article itself couldn't be opened; check against the article.

- Innovators: AI gateways, harness engineering, continuous AI evaluation, AI and quantum security threats, AI software factories, sovereign cloud, CALM.
- Early adopters: context and knowledge architecture, production agentic AI architectures, MCP/A2A interoperability, spec-driven development, durable execution, small language models.
- Early majority: RAG, AI-assisted development, modular monoliths. Late majority: LLMs.
- Main theme: harness engineering, meaning the focus moves from the model's output to the infrastructure around it.

What we take from it: tufty-lab is a small harness engineering and continuous evaluation project; add a small-local-model design (F); label the "spec first" build approach as spec-driven development; describe the architecture in FINOS CALM. The report links "Architecture as Code for the Agentic AI Era: Lessons from FINOS CALM" for how CALM supports AI coding agents.

## Badge documentation

- Badgeware docs: https://badgewa.re/docs (first app, networking, buttons, time, filesystem, API reference)
- Firmware, examples and install steps: https://github.com/pimoroni/tufty2350
- Product page: https://shop.pimoroni.com/products/tufty-2350

## Data

- Open-Meteo forecast API (free, no key): https://open-meteo.com
