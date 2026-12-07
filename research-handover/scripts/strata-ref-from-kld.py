#!/usr/bin/env python3
"""Turn one chunk of a llama-perplexity --kl-divergence-base file into a Strata --kld-eval reference.

llama.cpp file: "_logits_", uint32 n_ctx, int32 n_vocab, int32 n_chunk, int32 tokens[n_ctx * n_chunk], then per chunk
the scored rows (positions n_ctx/2 .. n_ctx-2), each nv = 2*((n_vocab+1)/2)+4 uint16: float scale, float min_log_prob,
then n_vocab quantised log-probabilities (log_prob = min_log_prob + scale * q; q = 0 means at or below the floor).
Strata row-selected file: int32 -n_tok, int32 vocab, int32 tail, int32 stride, int32 tokens[n_tok], float rows[tail * vocab].
The rows hold log-probabilities, which are valid logits (KL is unchanged by a constant shift).
Usage: strata-ref-from-kld.py REF.kld CHUNK OUT.bin"""
import struct
import sys

import numpy as np

src, chunk, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
with open(src, 'rb') as f:
    if f.read(8) != b'_logits_':
        sys.exit('not a llama-perplexity logits file')
    n_ctx, n_vocab, n_chunk = struct.unpack('<Iii', f.read(12))
    if not 0 <= chunk < n_chunk:
        sys.exit(f'chunk {chunk} out of range (file has {n_chunk})')
    tokens = np.fromfile(f, dtype=np.int32, count=n_ctx * n_chunk).reshape(n_chunk, n_ctx)
    nv = 2 * ((n_vocab + 1) // 2) + 4
    first = n_ctx // 2
    n_rows = n_ctx - 1 - first
    f.seek(chunk * n_rows * nv * 2, 1)
    raw = np.fromfile(f, dtype=np.uint16, count=n_rows * nv).reshape(n_rows, nv)

head = raw[:, :4].copy().view(np.float32)          # two floats per row: scale, min_log_prob
scale, min_lp = head[:, 0:1], head[:, 1:2]
q = raw[:, 4:4 + n_vocab]
log_probs = (min_lp + scale * q.astype(np.float32)).astype(np.float32)
# q = 0 marks words at or below the floor (16 below the top logit); their true values are lower. Left at the floor,
# about 200,000 of them add up to 2% of probability, so they are set far below it (practically zero).
log_probs[q == 0] = -60.0

with open(out, 'wb') as g:
    g.write(struct.pack('<iiii', -n_ctx, n_vocab, n_rows, 1))
    tokens[chunk].astype(np.int32).tofile(g)
    log_probs.tofile(g)
print(f'chunk {chunk}: {n_ctx} tokens, {n_rows} scored rows (positions {first}..{n_ctx - 2}), vocab {n_vocab} -> {out}')
