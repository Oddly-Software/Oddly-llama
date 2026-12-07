# Paper archive, 7 December 2026

69 arXiv papers (40 in the first review, 16 in a second search the same day, 13 from a third search on NVIDIA topics) plus Strata's own paper.

Papers reviewed for the arXiv research review (Claude Doc "Oddly Llama: arXiv research review (Dec 2026)",
https://claude.ai/artifact/CjD9TVt2KY7i18kW7UJ2E9). Each file is named by its arXiv id and was downloaded from
https://arxiv.org/pdf/<id> on 7 December 2026. `Strata-Paper.pdf` is from github.com/Niko1221/Strata (docs/paper).
Speed figures in the review are the authors' own, mostly on NVIDIA hardware; none were measured on our B580.

Fit: Ready = uses what we have or llama.cpp supports; Weeks = we would build it for the Intel card; Experimental = needs
retrained models, new hardware, or is unproven.

| arXiv id | Title | Topic | Fit |
| --- | --- | --- | --- |
| 2601.11580 | Speculative Decoding: Performance or Illusion? | Draft-and-check | Ready |
| 2604.02047 | Goose: Anisotropic Speculation Trees for Training-Free Speculative Decoding | Draft-and-check | Weeks |
| 2511.21699 | Cacheback: Speculative Decoding With Nothing But Cache | Draft-and-check | Ready |
| 2606.27550 | EntMTP: Entropy Guided Multi Token Prediction | Draft-and-check | Weeks |
| 2610.38331 | Multi-Token Prediction Done Right | Draft-and-check | Experimental |
| 2602.06019 | Multi-Token Prediction via Self-Distillation | Draft-and-check | Experimental |
| 2607.08690 | A Practical Investigation of Training-free Relaxed Speculative Decoding | Draft-and-check | Experimental |
| 2608.15018 | S2-MoE: Self-Speculative Decoding for MoE on Edge Devices (llama.cpp) | Expert models | Ready |
| 2612.01990 | RIVET: Router-Informed Expert Tailoring for MoE Self-Speculative Decoding | Expert models | Weeks |
| 2602.16052 | MoE-Spec: Expert Budgeting for Efficient Speculative Decoding | Expert models | Weeks |
| 2605.00342 | EVICT: Adaptive Verification for MoE Speculative Decoding | Expert models | Weeks |
| 2512.21911 | Accelerate Speculative Decoding with Sparse Computation in Verification | Expert models | Experimental |
| 2511.04477 | SpQt: Practical activation sparsity for quantized LLMs on personal devices (llama.cpp) | Compression | Weeks |
| 2611.26157 | NariQ: Sub-3-Bit Quantization for Long-Horizon Agentic Tasks (llama.cpp fork) | Compression | Ready |
| 2601.14277 | Which Quantization Should I Use? llama.cpp quantization evaluation | Compression | Ready |
| 2611.33080 | Shifter Quantization: Compact Representations for Native Integer Computation | Compression | Weeks |
| 2603.27914 | ITQ3_S: 3-bit Interleaved Ternary Quantization with Rotation-Domain Smoothing | Compression | Weeks |
| 2610.30779 | ProQuant: Ultra-Low-Bit Quantization of Mixture-of-Experts Models | Compression | Experimental |
| 2610.08403 | SSR: Sparse Segment Reduction for Ternary GEMM Acceleration | Compression (ternary) | Experimental |
| 2502.11880 | Bitnet.cpp: Efficient Edge Inference for Ternary LLMs | Compression (ternary) | Experimental |
| 2502.04420 | KVTuner: Layer-Wise Mixed-Precision KV Cache Quantization | Long conversations | Ready |
| 2512.16391 | Kascade: A Practical Sparse Attention Method for Long-Context Inference | Long conversations | Weeks |
| 2611.10634 | Coverage-Verified Sparse Attention for Long-Context Decoding | Long conversations | Weeks |
| 2502.10424 | QuantSpec: Self-Speculative Decoding with Hierarchical Quantized KV Cache | Long conversations | Weeks |
| 2510.05373 | KVLinC: KV Cache Quantization with Hadamard Rotation and Linear Correction | Long conversations | Experimental |
| 2607.05399 | Benchmarking KV-Cache Optimizations for Long-Context Serving | Long conversations | Ready |
| 2605.17672 | PUMA: Semantic-Preserving Early Exit for Reasoning Models | Thinking less | Weeks |
| 2611.07552 | SPARE: Recurrent Memory Compression for Hybrid Language Models | New model types | Experimental |
| 2609.04531 | PlaidQ: Distilled Continuous Diffusion Language Models Write Code in Few Steps | New model types | Experimental |
| 2601.07372 | Engram: Conditional Memory via Scalable Lookup | Qwen 4 | Ready |
| 2610.35985 | GateRQ: Per-Lookup Precision for Quantized Conditional Memory | Qwen 4 | Weeks |
| 2512.16473 | Efficient CPU-GPU Collaborative Inference for MoE LLMs on Memory-Limited Systems | Qwen 4 / offloading | Weeks |
| 2601.17063 | FlashMoE: ML-Based Cache Replacement for MoE Inference from SSD | Qwen 4 / offloading | Weeks |
| 2609.18063 | Edge0: Serving 35B MoEs from SSD with Trained Routing Prediction | Qwen 4 / offloading | Experimental |
| 2611.28550 | CCAMoE: Cache-Conditioned Adaptive Inference for Offloaded MoE | Qwen 4 / offloading | Experimental |
| 2611.03768 | Multi-layer Indexer: Overlapping Selection and Attention in DeepSeek Sparse Attention | Qwen 4 / sparse attention | Weeks |
| 2604.22312 | Guess-Verify-Refine: Data-Aware Top-K for Sparse-Attention Decoding | Qwen 4 / sparse attention | Weeks |
| 2607.11976 | LiteTopK: Fused Indexer-TopK Kernel for Long-Context Sparse Attention | Qwen 4 / sparse attention | Weeks |
| 2608.30310 | Tail-Replay: Prefix Caching for Hybrid LLMs | Qwen 4 / hybrid models | Weeks |
| 2611.14246 | SinkState: On-the-Fly SVD of Recurrent States for Hybrid LLM Serving | Qwen 4 / hybrid models | Experimental |
| 2605.29752 | From Roofline to Ruggedness: GEMM performance landscape (measured on Arc B580) | Intel card tuning | Ready |
| 2605.26118 | Xe-Forge: LLM-Powered Kernel Optimization for Intel GPU | Intel card tuning | Weeks |
| 2610.26945 | Emulating DGEMM with INT8 Matrix Engines on Intel Arc (Xe2) | Intel card tuning | Reference |
| 2610.07219 | Cascadia: Resident 975B MoE (Inkling) on Eleven AI PCs with Arc iGPUs | Intel card tuning | Reference |
| 2611.00486 | Integer-Exact Microscaling: 4-Bit Weight Formats for INT8 Matrix Units | Expert maths | Weeks |
| 2609.04244 | MonoMoE: Fused Mega-kernel for Quantized MoE Decoding | Expert maths | Weeks |
| 2607.23099 | Decoding the Skew: Distribution-Aware MoE Kernel Dispatch | Expert maths | Weeks |
| 2605.23911 | Cross-Platform Fused MoE Dispatch in Triton | Expert maths | Weeks |
| 2606.24031 | A 35B Hybrid MoE (Qwen3.6-35B-A3B) on a 6GB 2011 GPU | Big models on small cards | Weeks |
| 2610.01950 | MoE-CORE: Coordinated Expert Offloading and Residency | Big models on small cards | Weeks |
| 2611.32039 | FlashQLA: Efficient Context Parallelism for Gated DeltaNet | Linear-memory models | Weeks |
| 2609.00097 | Faster Than Flash: Attention Sparsity for Long-Context Decoding | Long conversations | Weeks |
| 2609.33889 | Where Activation Sparsity and KV-Cache Sparsity Cross in LLM Decoding | Long conversations | Ready |
| 2607.17979 | Harness Engineering for LLM-Driven GPU Kernel Generation | AI-written card code | Ready |
| 2610.36623 | Enforcing Batch Invariance in Agentic Kernel Generation | AI-written card code | Ready |
| 2608.02712 | Don't Regenerate, Debug: Repairing Near-Miss Accelerator Kernels | AI-written card code | Weeks |
| (Strata) | Strata-Paper.pdf: the Strata engine's own paper | Strata comparison | Reference |

## Third search: NVIDIA topics (7 December 2026)

Picked from arXiv searches for NVIDIA plus quantization, speculative decoding and mixture-of-experts inference, then read
in full. Per-paper notes, figures and verdicts are in `review-20261207-nvidia-search.md`. Verdict: Do = worth doing now;
Later = when that model becomes a target; Rule = a rule to keep, no work; Reference = background only; No = not for us.

| arXiv id | Title | Topic | Verdict |
| --- | --- | --- | --- |
| 2612.01085 | Where Greedy Evaluation Noise Comes From (vLLM, Blackwell) | Testing | Do (test practice) |
| 2607.04244 | Quantize the Target, Quantize the Drafter (Qwen3.5-4B) | Draft-and-check | Do (4-bit Mellum helper test) |
| 2608.28113 | H-Scale: Hessian-Guided Scale Refinement for NVFP4 | Compression | Do (file-maker change) |
| 2609.23900 | LumoTree: Path-Parallel Speculative Verification for Hybrid Models | Draft-and-check | Later (use built-in MTP; tree itself No) |
| 2610.20503 | ReaDy: Recurrent States as Context for Speculative Drafting | Draft-and-check | Later (Qwen 3.8 DSpark drafter; reader itself No) |
| 2609.38166 | LeapQuant: Recurrent State Quantization for Linear Attention | Long conversations | Rule (keep recurrent state F32) |
| 2610.31479 | Evaluating LLM Inference Optimizations on Apple Silicon | Non-NVIDIA reality check | Rule (measure before building) |
| 2606.21428 | Does Mixture-of-Experts Help on Consumer and Edge Hardware? | Expert models | Reference |
| 2607.16673 | SpecLA: Speculative Decoding for Linear-Attention Models | Draft-and-check | No (our copy already rolls back state) |
| 2611.01704 | MatMoE: Dynamic Mixed-Precision Experts (llama.cpp) | Compression | No |
| 2608.15383 | ExactMoE: Memory-Efficient W4A16 Expert Caching | Big models on small cards | No |
| 2610.38210 | GAAC: Lossless KV Compression on Personal Devices | Long conversations | No |
| 2612.01823 | Dual-Band Attention: Block-Sparse Prefill | Long conversations | No |

## Full re-read of the first 57 papers (7 December 2026)

All 56 arXiv papers above plus Strata's paper were re-read in full; notes in `review-20261207-full-reread.md`. The Fit column above is the earlier review's label; this is the verdict after the full read (same verdict words as the third-search table).

| arXiv id | Verdict after full read |
| --- | --- |
| 2601.11580 | Rule (measure draft cost and per-position acceptance; keep chains short) |
| 2604.02047 Goose | Later (context-copy chain only, days; no 60-node tree) |
| 2511.21699 Cacheback | No (already covered by ngram-cache) |
| 2606.27550 EntMTP | No (idea exists as p_min) |
| 2610.38331 | No (training-side) |
| 2602.06019 | No (lossy, needs training) |
| 2607.08690 | Rule (tune lossless draft length before any relaxation; relaxation breaks the accuracy rule) |
| 2608.15018 S2-MoE | Later (after expert offload exists; its reuse gating is lossy) |
| 2612.01990 RIVET | Later, low (fixed fewer-experts self-draft for models without MTP) |
| 2602.16052 MoE-Spec | No (lossy verify); rule: verify cost grows with experts touched |
| 2605.00342 EVICT | Later (chain form: choose draft length from a measured cost table; hours to a day) |
| 2512.21911 | No (approximate verify, no speed numbers) |
| 2605.17672 PUMA | Later, low (try a simple thinking budget and loop stop first) |
| 2511.04477 SpQt | Park (only a cheap offline KL test on dense Qwen 3.8 27B) |
| 2611.26157 NariQ | Reference + rules (not Ready: new trellis format and NVIDIA kernels; its KL is the target for our 2-3 bit files) |
| 2601.14277 | Rule, weak |
| 2611.33080 Shifter | Reference |
| 2603.27914 ITQ3_S | No (doubtful paper) |
| 2610.30779 ProQuant | Rule + reference (perplexity hides generation collapse at 2-3 bit MoE; avoid 1-bit experts) |
| 2610.08403 SSR | No (CPU-only, ternary) |
| 2502.11880 Bitnet.cpp | Reference (our Q2_0 SYCL path covers Bonsai) |
| 2502.04420 KVTuner | Later (not Ready: one KV type per cache; no-code test of -ctk q8_0 -ctv q4_0 first) |
| 2512.16391 Kascade | Later, low (only if attention is a large share of decode) |
| 2611.10634 CVSA | Reference (how to guard sparse attention) |
| 2502.10424 QuantSpec | No |
| 2510.05373 KVLinC | No |
| 2607.05399 | Rule (test KV choices per task type, incl. summarisation) |
| 2609.00097 FFD | Later (after measuring attention share) |
| 2609.33889 ByteCross | Rule (byte formula decides weights-skip vs KV-skip; weights-skip is weakest for us) |
| 2601.07372 Engram | Reference (already implemented in qwen4exp, lazily read from main memory) |
| 2610.35985 GateRQ | No |
| 2512.16473 CPU-GPU MoE | Later (design sketch for idea 3) |
| 2601.17063 FlashMoE | Reference (recency + frequency beats LRU; no trained net) |
| 2609.18063 Edge0 | No |
| 2611.28550 CCAMoE | Later (after an expert cache exists) |
| 2606.24031 | Rule/reference (prefix snapshots already exist as llama-server context checkpoints) |
| 2610.01950 MoE-CORE | Later (reference design for idea 3: history-aware eviction, one-expert prefetch) |
| 2611.03768 MLI | Reference |
| 2604.22312 GVR | No |
| 2607.11976 LiteTopK | No |
| 2608.30310 Tail-Replay | Reference (approximate; exact checkpoints exist) |
| 2611.14246 SinkState | No |
| 2611.32039 FlashQLA | Later (profile Gated DeltaNet share of prompt time first; not for LFM2.5) |
| 2611.07552 SPARE | No |
| 2609.04531 PlaidQ | No |
| 2605.29752 Roofline | Later, low (its +30% is against a library we do not use; one-day oneDNN check) |
| 2605.26118 Xe-Forge | Rule (harness separation) |
| 2610.26945 Ozaki II | Reference (oneMKL INT8 traps on Battlemage) |
| 2610.07219 Cascadia | Reference |
| 2611.00486 Integer-Exact | Reference (helps prefill only; decode already uses int8 dot products) |
| 2609.04244 MonoMoE | Later (measure kernel count and idle gaps per MoE layer only; no port) |
| 2607.23099 Skew | No |
| 2605.23911 TritonMoE | Later, low (fused gate/up already on decode) |
| 2607.17979 | Rule (full-shape gates; replay top-k style kernels with many seeds) |
| 2610.36623 | Rule + an hours-sized test (does a verify window or busy slot change logits) |
| 2608.02712 | Rule (full coverage, anti-fallback check, rollback) |
| Strata | Reference (design: adaptive expert cache, byte-sized slots, DMA of some misses; paper numbers are CUDA/RTX 5070) |
