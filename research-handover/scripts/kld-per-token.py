#!/usr/bin/env python3
"""Per-token KL between two llama-perplexity --kl-divergence-base files (review item U2, 8 Dec 2026).

llama-perplexity prints only the spread of KL over all tokens. This reads two saved base files made from
the same text and context size, rebuilds each scored token's log-probabilities from the 16-bit form the
tool stores, and lists the tokens where the two runs disagree most, with their position, the next word and
both runs' top choices, so the cause can be looked for at those positions.

Usage: kld-per-token.py a.kld b.kld [--show 30] [--model model.gguf]
--model decodes token ids to text with gguf-py (optional).
"""
import argparse
import struct
import sys

import numpy as np


def read(path):
    with open(path, 'rb') as f:
        if f.read(8) != b'_logits_':
            sys.exit(f'{path}: not a logits file')
        n_ctx, n_vocab, n_chunk = struct.unpack('<3i', f.read(12))
        tokens = np.frombuffer(f.read(4 * n_chunk * n_ctx), dtype='<i4').reshape(n_chunk, n_ctx)
        nv = 2 * ((n_vocab + 1) // 2) + 4
        n_tok = n_ctx - 1 - n_ctx // 2
        data = np.fromfile(f, dtype='<u2')
    rows = data[:n_chunk * n_tok * nv].reshape(n_chunk, n_tok, nv)
    return n_ctx, n_vocab, tokens, rows


def log_probs(row, n_vocab):
    # same layout as log_softmax() in tools/perplexity/perplexity.cpp: scale, min log-prob, then 16-bit steps
    scale, min_lp = np.frombuffer(row[:4].tobytes(), dtype='<f4')
    return min_lp + scale * row[4:4 + n_vocab].astype(np.float64)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('a')
    p.add_argument('b')
    p.add_argument('--show', type=int, default=30)
    p.add_argument('--model')
    a = p.parse_args()
    ctx_a, nv_a, tok_a, rows_a = read(a.a)
    ctx_b, nv_b, tok_b, rows_b = read(a.b)
    if (ctx_a, nv_a) != (ctx_b, nv_b) or not np.array_equal(tok_a, tok_b):
        sys.exit('the two files are not from the same text and settings')
    vocab = None
    if a.model:
        sys.path.insert(0, 'gguf-py')
        from gguf import GGUFReader
        r = GGUFReader(a.model)
        f = r.fields['tokenizer.ggml.tokens']
        vocab = [bytes(f.parts[i]).decode('utf-8', 'replace') for i in f.data]
    word = (lambda t: repr(vocab[t])) if vocab else str
    first = ctx_a // 2
    out = []
    for c in range(rows_a.shape[0]):
        for i in range(rows_a.shape[1]):
            la, lb = log_probs(rows_a[c, i], nv_a), log_probs(rows_b[c, i], nv_a)
            pa = np.exp(la); pa /= pa.sum()
            pb = np.exp(lb); pb /= pb.sum()
            la, lb = np.log(pa + 1e-30), np.log(pb + 1e-30)
            kl = float((pa * (la - lb)).sum())
            nxt = int(tok_a[c, first + i + 1])
            out.append((kl, c, first + i, nxt, int(pa.argmax()), float(pa.max()), int(pb.argmax()), float(pb.max()),
                        float(pa[nxt]), float(pb[nxt])))
    kls = np.array([o[0] for o in out])
    print(f'tokens {len(kls)}  mean KL {kls.mean():.6f}  median {np.median(kls):.6f}  '
          f'>0.1: {(kls > 0.1).mean() * 100:.1f}%  >1: {(kls > 1).mean() * 100:.1f}%')
    print('KL        chunk pos  next word            A top (p)                 B top (p)                 p(next) A -> B')
    for o in sorted(out, reverse=True)[:a.show]:
        kl, c, pos, nxt, ta, pa_, tb, pb_, qa, qb = o
        print(f'{kl:8.4f}  {c:4d} {pos:4d}  {word(nxt):20s} {word(ta):18s}({pa_:.2f})  {word(tb):18s}({pb_:.2f})  '
              f'{qa:.3f} -> {qb:.3f}')


if __name__ == '__main__':
    sys.exit(main())
