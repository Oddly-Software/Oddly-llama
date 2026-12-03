# Security

Oddly Llama is research software for running AI models on your own computer. It is not hardened for use as a public service. If you run `llama-server`, keep it on your own machine or a trusted network.

## Reporting a problem

- **In the original llama.cpp code:** report it to the llama.cpp project privately, as described in their [security policy](https://github.com/ggml-org/llama.cpp/blob/master/SECURITY.md). We bring in their fixes as described in [UPSTREAM-SYNC.md](research-handover/docs/UPSTREAM-SYNC.md).
- **In code Oddly Software added** (mostly under `ggml/src/ggml-sycl/` and `research-handover/`): contact Oddly Software through [oddly.oddsoul.net](https://oddly.oddsoul.net) rather than opening a public issue. Please include the version or commit, steps to reproduce and the impact.

Untrusted model files can make llama.cpp misbehave. Only load models from sources you trust.
