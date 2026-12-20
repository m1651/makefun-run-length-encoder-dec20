# Fastest Run-Length Encoder

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/m1651/makefun-run-length-encoder-dec20/rank.svg)](https://make.fun/leaderboard)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/m1651/makefun-run-length-encoder-dec20/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A Python 3.13 entry for the make.fun "Fastest Run-Length Encoder" bounty.

`main.py` reads the single `<id>.in` file from the input directory
(`MAKEFUN_INPUT_DIR`, falling back to `/input`), strips the line ending,
and writes the run-length encoding (for example `aaabbc` becomes
`a3b2c1`) to `<id>.out` in the output directory (`MAKEFUN_OUTPUT_DIR`,
falling back to `/output`).

The encoder works on raw bytes and keeps imports minimal (`os` only;
`itertools` is imported lazily on one path). It samples the start,
middle and end of the line to estimate how dense equal neighbours are,
then picks one of three strategies:

- Sparse repeats: expand every letter to letter + `1` with strided
  slice assignment (all C), find equal neighbours with a big-integer
  xor (`x ^ (x >> 8)` is zero exactly where neighbours match), and
  splice each longer run to its true count. This is near-instant on
  alternating or alphabet-cycle lines and much faster on random
  26-letter lines, where most runs have length 1.
- Dense repeats: one Python pass over the bytes appending a prebuilt
  encoding per run from a small table (counts 1-15), formatting longer
  counts directly.
- Almost no runs (e.g. a single 900,000-letter run): `itertools.groupby`,
  which scans a run in C.

Every path is exact for any input; the sampler only chooses speed, and
the sparse path falls back to the plain loop if repeats turn out dense.
Standard library only; run as `python3 -P -s main.py`.
