# Split-model copy fix (10 December 2026)

Branch `split-model-host-copy-20261210`, commits `9f3ba549a` (fix) and `58b437141` (comment tidy). One file: `ggml/src/ggml-sycl/ggml-sycl.cpp`, 32 lines added, 19 removed.

## The problem

When a model is bigger than the card, some of its expert weights stay in main memory. When the model reads a prompt, llama.cpp copies the experts it needs onto the card for that batch, and upstream's expert cache (`--moe-cache-mib`) copies experts the same way. Both copies use `ggml_backend_tensor_set_async`, straight from the model file mapped into memory with `mmap()`.

The SYCL backend handed that file-mapped address directly to the card's copy engine, but the copy engine on the B580 cannot read ordinary pageable memory. The driver reported `Engine memory CAT error [18]: class=bcs` and reset the copy engine, and the server died with `UR_RESULT_ERROR_DEVICE_LOST`. It happened on the first 512-token request with Qwen 4 35B-A3B and with Gemma 4 26B-A4B (8 and 10 December).

The plain load path (`set_tensor`) already copied through pinned memory for exactly this reason. The asynchronous path did not.

## The fix

- The existing pinned-memory staging loop moves into one helper, `ggml_sycl_staged_upload`.
- `set_tensor_async` now checks the source with `sycl::get_pointer_type`. If the device does not know the memory (pageable, such as the mapped model file), it copies through the buffer's pinned slots.
- Card memory and pinned memory still take the direct copy as before, so models that fit on the card take the same path as before.

## What was checked (B580, fix build, 10 December 2026)

- **Backend tests:** MUL_MAT 2,725, MUL_MAT_ID 1,615, GET_ROWS 239 and CPY 430 all pass. Run again for the expert formats of the newly tested models (IQ2_S, IQ3_S, IQ3_XXS, IQ4_XS, Q4_K): MUL_MAT_ID 207/207 and MUL_MAT 355/355 pass.
- **Five models bigger than the card run with no card error:** Gemma 4 26B-A4B, Qwen 4 35B-A3B (IQ1_M and IQ2_M), Qwen 3.6 35B-A3B and MiniCPM-V 4.7 35B-A3B. Every card run was watched by the kernel monitor and kept below the 11,300 MiB safety limit.
- **Speed:** prompt reading with expert offload on is 3.7x faster than turning offload off, the workaround needed before the fix. With the expert cache, answers on all 12 showcase prompts ran 26% faster (Gemma) and 3.5x faster (Qwen 4 IQ1_M) than without the cache.
- **Accuracy:** with the cache against without it, mean KL is 0.000000 and top-token agreement 100% on all four models measured. Greedy chat answers can change wording after 40-130 words. Moving experts between card and processor without any cache does the same, so this is rounding, not a fault.
- **Stability:** Qwen 3.6 at its everyday 32K setting answered 110 requests over 33 minutes with no error, at a steady 41 tokens/s.
- **Not rechecked:** Inkling 2 Mini, the release model that fits on the card. Oddsoul selected no recheck, because the fix only changes the path for memory the device does not know, which Inkling does not use.

## Everyday settings (32K chat memory, Q8_0)

| Model | Layers' experts in main memory | Expert cache | Answers at 32K |
|---|---|---|---|
| Gemma 4 26B-A4B UD-Q3_K_XL | 16 | 1,750 MiB | 32.1 tokens/s |
| Qwen 4 35B-A3B UD-IQ1_M | 16 | 3,000 MiB | 34.2 |
| Qwen 4 35B-A3B UD-IQ2_M | 26 | 3,250 MiB | 30.5 |
| Qwen 3.6 35B-A3B UD-IQ3_S | 24 | 3,250 MiB | 38.5 |
| MiniCPM-V 4.7 35B-A3B IQ3_M | 24 | 3,000 MiB | 33.6 |

## Upstream

Any machine using SYCL with a model loaded through `mmap()` and split between card and main memory can hit this. The fix is self-contained and could be offered to llama.cpp; Oddsoul decides.

Records: `PROJECT-HANDOVER.md` (10 December entries), logs `Testing/logs/big-models-20261210/`.
