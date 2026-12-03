# Contributing to Oddly Llama

Oddly Llama is a studio research project by Oddly Software. It is developed in-house for one hardware target, the Intel Arc B580, and does not take outside code contributions at this stage.

## Reports are welcome

Open an issue in this repository if you:

- run Oddly Llama on an Arc card and see a crash, a wrong answer or a slowdown;
- have measurements from another Arc card or system that you are willing to share.

Please include the card, driver and kernel versions, the model file, the exact command and the log output. Results are most useful with the run profile in `research-handover/runtime-env.sh`.

## Problems with llama.cpp itself

If a problem also happens with the original [llama.cpp](https://github.com/ggml-org/llama.cpp), report it there, following their [contributing guide](https://github.com/ggml-org/llama.cpp/blob/master/CONTRIBUTING.md). Their guide also describes the code style we follow, so that our changes stay easy to merge and to offer back.

## How the studio works on this repository

The working rules (evidence standards, experimental switches, records and git) are in [AGENTS.md](AGENTS.md) and [research-handover/README.md](research-handover/README.md). How updates from llama.cpp are brought in is in [research-handover/docs/UPSTREAM-SYNC.md](research-handover/docs/UPSTREAM-SYNC.md).
