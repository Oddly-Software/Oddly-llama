# Flavour notes: what was found along the way

"Flavour text" is the owner's name for the short notes written during the work: what was found, then what it means or what it could have broken (rule in `AGENTS.md`, 8 December 2026). Most of these were written in the chat sessions between steps and never reached the other records. This file collects them, gathered on 8 December 2026 from every Oddly Llama chat session from 3 to 8 December 2026. Dates are AWST. Notes keep what was known at the time; where a later record settles the point, it is named.

Left out: routine status lines (watch timeouts, "still running"), and the side work on the website, the zeus home server and the timer app.

## 3 December 2026: first upstream update

- Upstream renamed the helper our code uses to read the attention bias, but kept the old name working. Our files were switched to the new names, so nothing depends on a wrapper upstream may later remove.
- One upstream change only reordered steps without changing the maths, so it was not expected to move any results.
- The soak script resets the program folder to the old build when it starts, so running it as written would have tested the old build. The soak was run inline instead.
- Saving the research site's data file reformatted all of it (a 28,000-line change). It was redone in the original layout so only the new entry shows as changed, which keeps the site history readable.
- The site checker rejected the roadmap, but the commit and push still went through because the failed check did not stop the chain of commands. The roadmap was fixed straight after.

## 3 December 2026: showcase benchmark

- Inkling is a thinking model: it reasons before it writes, so each showcase page takes a while at about 16 words a second. Thinking length is recorded separately so it is not mistaken for answer length.
- Thinking effort 0.1 cut the pelican prompt from 18 minutes to under 3 (2,213 words instead of 16,162). The setting was checked to have really reached the model before the full set ran, because a setting that silently fails to apply would make every page look the same.
- Hidden Brave copies used for screenshots were being left behind and running during the benchmark. They were cleared, the owner's own Brave was checked to be unaffected, and the benchmark was checked for slowdown from them.

## 3-4 December 2026: quick set and Mellum v0.5.1

- The quick set picks its 11 problems with a fixed random seed, so nobody hand-picks them and the same choice can be repeated.
- Switching Mellum to F16 or BF16 precision let its main expert types use the grouped route: prompt reading went from about 1,377 to about 2,300 tokens a second, with answer speed and accuracy unchanged.
- Q5_0 weights are never reordered, so they stay in their plain layout; the widened "type OK" check was confirmed not to be used outside the grouped route, so the change could not leak into other paths.
- The first Q5_0 code had a C++ type mix-up (unsigned arithmetic wrapping round). The new tests caught it before any model run used the switch, which is the reason tests ship with the code.

## 6 December 2026: new model downloads

- The Bonsai Q2_0 file is 7.67 GB, not the 7.25 GB first quoted. The 7.25 GB file is a different version our llama.cpp cannot run. The larger file leaves about 4 GB of card memory for conversation instead of 4.5 GB.
- The disk tool showed the files as smaller (7.2 for Bonsai) only because it counts in slightly bigger units; the files are full size and their checksums are in `/mnt/Data/Projects/Models/new-candidates-2026-12-06.sha256`.
- LFM2.5, Bonsai's Qwen 3.5 design and MiniCPM5 already load in our llama.cpp, so the work was making them run fully and fast on the B580, not adding support. The one known gap was Bonsai's Q2_0 row lookup.
- The existing Q2_0 conversion code already produced the layout the lookup expects, so the lookup fix was two small additions, and built-in tests already covered it.

## 6 December 2026: second upstream update and overnight run

- A command run from the home folder instead of `llama-master` could not find the script, and a kernel monitor started there would write to the wrong log, so the scripts refuse to run. The commands now use full paths.
- Bash reads a running script as it goes, so editing a script during a run can break it partway. Compiling during a run also loads the processor and skews speed figures. Both wait until the run ends.
- 89% same top word (Strata's Compact pack) would mean a different word about once every nine, against once every fifty at our 98% limit. Small slips build up over long code or long chats. The owner kept 98% (7 December).
- The two Qwen 4 versions share their lookup-table half, stored once and linked into both folders, so together they take about 37 GB.

## 7 December 2026: Mellum helper (speculative decoding)

- The helper made short coding replies about 34% faster (106.8 against 79.8 words a second), but gave no gain on a 32,000-word code review (74.1 against 74.0). Its guesses were right 56% of the time there against about 76% on short requests, so it helps everyday replies, not long reading-heavy jobs.
- The test script builds its own helper settings, so once the helper became the default it would have been switched on twice. The script now removes the default first, so "no helper" still means no helper.

## 7 December 2026: smaller-than-8-bit paper review

- Roadmap idea 5 (faster chat follow-ups on Qwen-style models) turned out to be mostly built already: llama-server saves conversation-state snapshots and reuses them. What is left is a test on the Qwen chat formats, hours rather than weeks.
- The expert-layer maths that roadmap idea 3 planned to fuse is already mostly fused for single-word answers.
- NariQ's 2.5-bit Qwen 3.8 files need a new file format and new card code, so they are not "Ready" as the earlier review said. Their accuracy figures are still a target for our own 2-3 bit files.
- KVTuner is not "Ready" either: our code can only use one chat memory setting for every layer. The no-code part (keys at 8-bit, values at 4-bit) can be tried, but the card's fastest attention code needs both the same, so speed would need measuring.

## 7 December 2026: Mellum v0.5.6 (Q5 files)

- The main test logs did not record which parts run on the card and which fall back to the processor. That matters for the two untuned formats in the Q5 files, so a separate route check was run after the main run.
- Q5_K_M with the helper still warned "does not fit" at 32K, so it is not a safe combination at any useful window.
- A failed run was a quoting mistake in the command (the folder path has spaces), not a code fault; it was rerun.

## 7 December 2026: Inkling re-check and the Mellum launcher mix-up

- The Mellum launcher was quietly using the older 3 December build, so everyday Mellum was missing its Q5 card routes, and the first 40-minute check ran on the wrong build. The owner's acceptance of Mellum rested partly on that run, so it was rerun on the right build, and the launcher check now records which program actually ran (see "v0.5.9 record and the launcher build mix-up" in the handover).

## 7-8 December 2026: third upstream update and Strata

- Git merged our old row loop into upstream's new lookup code by itself, giving a mix of both. The whole section was switched to upstream's version so the result is code someone has actually tested.
- Intel's own card compiler crashed while building one of Strata's kernels. That is a bug in Intel's tool, not our steps; the log is in `Strata/build-inkling-sycl-aot-failed.log`. Leaving the kernels for the driver to compile at first run avoided it.
- Strata's Linux build script misses some of its own files. Its main build setup (the one its Windows instructions use) lists them all, works on Linux and downloads nothing.
- Strata read our Inkling file correctly (all 128 experts) but cannot read our add-on guessing file, so it ran without one, the same as our release.
- On its first run Strata switched itself to Intel's newer driver mode (V2), which is unreliable on this card, and set up a 131,000-token window that used 4.4 GB of card memory and left room for only 679 of 3,072 experts. It stopped with "unsupported feature". It was rerun in V1 with a small window.
- Strata reading a prompt on the card gives gibberish whenever it handles more than about 16 words at once, and none of its three switches fixed it. So the fault is in card code every route shares, and its fast prompt-reading figure does not count. Writing word by word works, so that is the one fair speed comparison.
- On the processor only, Strata gets our file right, so the file and the comparison method are fine; the fault is in Strata's card code.

## 8 December 2026 (overnight): every model that fits the card

- Gemma 4 12B reads prompts at about 450-510 tokens a second, close to what the card's maths units can manage for a 12B model, so that is not a fault.
- Gemma 4 12B with Q8_0 chat memory wrote faster than with F16 at long lengths (40.1 against 30.1 at 64K), and stayed at 31 tokens a second at the full 262K. This was an early hint of the U7 result.
- Reading the driver's crash dump needs administrator rights, so only the kernel log lines were kept for the first reset. Crash reports are now copied to `/var/crash/xe/`, readable without a password.
- The "out of resources" crash converts the whole output layer to a larger format in one temporary block of card memory. For models with a large vocabulary that block is about 2 GB, more than the card hands out in one piece. It blocked the batched accuracy check for Gemma 4 12B UD, Bonsai and Qwen 3.8 27B (fixed in U3 by converting in slices).
- For reordered weights the card stores all the numbers first and all the scales after them, at a position that depends on the size of the whole matrix. So simply slicing the memory would read the wrong scales, and the U3 fix had to know about that layout.
- The safety guard skipped Qwen 3.8 27B's deeper conversation lengths because they would have run out of card memory. The model nearly fills the card on its own.
- LFM2.5 and MiniCPM5 fail accuracy identically at F32 and F16, and even one word at a time. So the cause is not a precision setting but one card operation giving a wrong result. Both use experts, so a single shared operation is the likely cause and one fix may correct both (code review item A1).
- Gemma 4 E4B drifts from the processor in the same direction as Gemma 4 12B, identically at F32 and F16, so it is most likely the same Gemma 4 issue, and finding it on the 12B should settle both.
- The answer comparison first read the wrong field, and then every saved answer turned out empty, so that first comparison proved nothing; it was fixed before reporting.
- Inkling and Mellum score 0.003-0.004 on the answer comparison with the same build, and the new models 0.007-0.015. So the new failures are real differences on the card, not noise in the method.

## 8 December 2026: review items U2 to U7

- U2: the standard Gemma 4 12B file shows the same gap between two processor builds (0.152) as the QAT file (0.198), so the cause is Gemma 4 12B itself or the engine's handling of it, not the QAT file.
- U3: a control build failed because an edited comment swallowed a brace, so that run used the unchanged program and proved nothing. It was redone properly before any result was used.
- U3: the card's work queues were confirmed to run in order, so reusing one temporary buffer between slices is safe.
- U4: both Gemma helper files were identical (Q4_0), so there was only one helper to test.
- U4: guessing 4 words was slower than 3 (90.8 against 93.6 tokens/s), so the gain levels off at 3.
- U4: the "9/9 identical answers" column was misleading, because all 768 tokens went into Gemma's thinking text and the answer text was empty, so it compared empty strings. The thinking text was compared instead.
- U4: two one-word runs on the card agree exactly, so the scoring tool repeats itself and any difference at 2-5 words is real.
- U4: on the card, checking 2 words at once against 1 changes Gemma's predictions a lot (mean KL 0.237), but on the processor only a little (0.018). So the card's one-word and multi-word routes round differently and Gemma magnifies it. Neither route is closer to the processor, so the helper moves Gemma to a different but no worse route.
- U5: a script was edited while the speed run was still reading it. Because bash reads as it goes, it was checked that this could not make the run execute stray lines.
- U6: the expert path never qualifies for the new Q2_0 reorder, so Inkling's Q2_0 experts keep their current layout and Inkling results cannot change.
- U6: the per-weight bookkeeping record was only created for a fixed list of types, and Q2_0 was not on it. It was added only when the switch is on, so nothing changes with the switch off.
- U7: the runtime settings file does not clear Mellum's two Q5 switches, so they were unset before the Gemma runs, to keep Mellum's settings out of the Gemma figures.

## 8 December 2026: Caveling 2 Mini (owner's examples of the rule)

- The Caveling file has 40 fewer pieces than the Inkling one and uses two storage formats, IQ4_NL and IQ1_M, that Inkling does not, so those had to be checked before running.
- The Inkling file puts some expert layers in NVFP4 and Caveling uses IQ4_NL and IQ1_M, so the card had to be checked to support those for expert layers, or parts would fall back to the processor. Result: both are supported and all 18 expert-layer tests for them pass.
- Inkling only writes about 17 words a second on this card, so the first time estimate of two hours was wrong; the full test took about six. Earlier records (18.0 on 7 December) showed this was normal, not a fault.
- In strict "always pick the likeliest word" mode, Caveling fell into a loop on the lighthouse prompt (`'>' done. '<' done. ...`) and never answered. That mode makes loops more likely and repeats them exactly, so a rerun would only show the same loop. Three runs with the server's normal settings settled it: no loop, and Caveling reached its answer each time while Inkling did not (`MODEL-CANDIDATES.md`).
- Caveling uses about 470 MiB less card memory although its file is slightly bigger. Not yet explained; Inkling's NVFP4 layers are the likely place to look.
- The owner compiled a Rust program at about 00:20-00:39 AWST on 9 December, during the Inkling repeat. Speed figures in that window are left out; the answers themselves do not change with a busy processor, so the repeat still counts as a repeatability check (9 of 9 identical).
- The owner found on Reddit (9 December) that upstream llama.cpp has an expert cache for models bigger than the card. Our `main` already had it since October, and the code review had wrongly planned weeks of work to build one. Corrected in `CODE-REVIEW-20261208.md` (A6, B1): it becomes a few hours of testing instead.
