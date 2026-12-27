# High Noon on the Rug

[![make.fun](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
![Rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/gunawanp-ux/vacuum-sock-standoff-20261227/rank.svg) ![Reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/gunawanp-ux/vacuum-sock-standoff-20261227/reward.svg)

A wordless western standoff in a sunlit living room: a round robot vacuum
and one stubborn striped sock, both in cowboy hats, face off across a rug
at high noon — long shadows, dust motes, a tumbleweed of lint between them,
and not a single word anywhere in the frame.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024)
ENTRY_OUT=preview.png python3 main.py
```

Pure Python standard library: the scene is drawn with hand-written
primitives (ellipses, polygons, curves) at 2x supersampling and encoded
as PNG via `zlib`/`struct`. Deterministic, no network, no randomness.
