# Sampling Distinct Join Answers under Hidden Memory Quotas

Start with [Supplement L](lower.pdf). Theorem L states the main paper's worst-case public-list bound for three groups, a sample of up to two distinct cells and fixed error in [3/4, 7/9). A refusal counts once per fact time. The lower bound concerns the tape average for one list, one designated entry and one fixed user stream. [Supplement U](upper.pdf) supplies the blind sampler used in L2. The proof in L3–L8 needs only the model in L1.

| Question | Where to check |
|---|---|
| Which requests can be suppressed without changing the sampler's state? | L1–L2, pp. 1–4, especially (L.2). Theorem U, p. 2, U1.2, p. 3, and U3.8, pp. 21–22. |
| Can all the alternatives fit one list and be evaluated? | L3, pp. 4–7, including the two moving indices and (L.10). |
| What can a later file reveal about two earlier user blocks? | L4–L6, pp. 7–12. Compare the streams at (L.12)–(L.13), then use (L.17)–(L.22). |
| Which run must write new pages, and which run incurs refusals? | L7–L8, pp. 13–15. Use (L.24)–(L.26) on each high alternative and (L.27) on the same low entry. |
| How do ideal assignments yield the display law? | U1–U2, pp. 2–12, give the levels and prices. U3, pp. 12–27, handles actual reads, failures, rounding and storage. See (U.13) for a ticket, (U.23) for its aggregate error, (U.24) for backup and (U.28) for the full law. |
| What limits a perfectly informed sampler? | L9, pp. 16–18. Equation (L.28) evaluates a subdisplay without drawing it. Compare the seven single-witness sources to the two-label family. |
| Can one floor suffice? | L10, p. 19. The shift is needed even when the capacity only rises. |

Symbols are local to each proof. In L, the positive integer `m = m(w)` bounds the list size and `Q` in (L.11) is a block length. In U2.8, `m` is a size parameter. In U3.1, `Q` is the inverse gate probability.

## Offline rebuild and checks

Run from the extracted directory in a shell with `mktemp` and `cmp`. The entry points are lower.tex (requires extension.tex) and upper.tex. The commands use pdfLaTeX (tested with TeX Live 2026, Latin Modern, geometry, AMS packages, microtype and hyperref) and Python 3.11 with its standard library. Each script runs in a fresh empty directory with assertions enabled. A successful comparison is silent. Rebuilt files stay in the new directory.

```sh
set -eu
root=$PWD
work=$(mktemp -d ./verify.XXXXXXXX)
(
  cd "$work"
  export SOURCE_DATE_EPOCH=1798502400
  cp "$root/extension.tex" .
  for f in upper lower
  do
    cp "$root/$f.tex" .
    for pass in 1 2 3 4
    do
      pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error "$f.tex" > "$f.$pass.txt"
    done
  done
  for f in grants catalogue_standalone payments sources boundaries crossings
  do
    mkdir "$f"
    (cd "$f" && python -I -B "$root/$f.py") > "$f.actual"
    cmp "$f.actual" "$root/$f.expected"
  done
)
```

## What the six built-in checks cover

- `grants.py` compares the direct and filtered allocation histories in L2, including both stops at 32 and 33. It also checks 108,570 choices of a pair of schedules and a true entry at width 8. In the four-cell example the script's indices 0, 1, 2, 3 denote cells a, d, b, c respectively. It prints absolute relative errors for pairs in lexicographic index order.
- `catalogue_standalone.py` checks L3–L4 with integer arithmetic. It groups U1.2 requests by epoch when the boundary quota is a power of two. The field `before own end` includes the endpoint. The allocation row with cap 5 uses truncated heights. The final three rows use the full heights and report maximum ceiling defects and numbers of quota probes.
- `payments.py` checks the U2.8 comparisons at parameter 65. The `held` rows use committed levels. `None` means no strict crossing through the stated index. The other outputs check small rational examples of gate and payment arithmetic and 36 scalar margin cases from U3.
- `sources.py` enumerates the 34 marked witness cases of L7.1 at four formal parameter settings. The reported maximum divides the four-factor product times P² by A D³ W H / R. A stands for A′ and H is a bounded multiplier on locks of length P (set H to one for the basic charge). It is unrelated to the height threshold in L7.2. The split control replaces the merged source by 22 and 32.

- crossings.py uses the supply construction in catalogue_standalone.py at width 122880. It compares the offers with their common minimum, counts refusals and measures the gap in completed doublings before the early checkpoint and at the last user stage.

These deterministic checks use built-in inputs. They do not run the physical sampler, measure performance or establish the asymptotic bounds.

- `boundaries.py` checks the projections by rational arithmetic at 325 parameter triples. It enumerates all 28 marked cases of L9.4 and the two-label cases through six, including the failed exponent at seven. It evaluates the least integer slack by subtracting the floor of the log of the squared ratio. It checks all 14,688 admissible unit lifts at width 12. A local loss can occur even as the global deficit never rises.

## Reading and running the real-data checks

See [Finite controls](controls.md) for the path and separable-score examples, public input links, protocols, assumptions, costs and failure cases. The input files are public and must be acquired separately. After download, all tests run offline. From the root of this archive, set DATA to the directory containing the two .txt.gz files, then run the following. Leave assertions enabled.

~~~sh
set -eu
sha256sum -c SHA256SUMS
w=$(mktemp -d ./test.XXXXXXXX)
python3 -I -B veto_control.py "$DATA" > "$w/veto"
cmp veto_control.expected "$w/veto"
python3 -I -B replay.py "$DATA" > "$w/replay"
cmp replay.expected "$w/replay"
g++ -std=c++17 -O2 -Wall -Wextra -pedantic fit.cpp -o "$w/fit"
python3 -I -B fit.py "$DATA" "$w/fit" > "$w/fit.out"
cmp fit.expected "$w/fit.out"
python3 -I -B figdata.py > "$w/numbers.tex"
cmp numbers.tex "$w/numbers.tex"
python3 -I -B summarize.py > "$w/summary"
cmp summary.expected "$w/summary"
# Optional local timing. Values vary by machine and run.
python3 -I -B replay.py "$DATA" --bench 9 > "$w/timing"
~~~

## Interpreting Table 1 and the figures

Run veto_control.py with the same two local inputs as replay.py. Each prefix with two or more distinct answers contributes once. Both orientations are combined before testing an unordered pair against the closed density interval [1/4, 7/4]. At the final prefix the veto reduces violations in both traces. It raises the fraction at 59 earlier Email prefixes. All tested pairs are ordinary. This comparison assumes complete membership information and does not exercise the bounded sampler.

The figures directory contains the editable PowerPoint deck and three cropped vector PDFs. Figure 1 gives log page counts at two indices. The slack column uses all indices. See crossings.expected. Figure 2 applies the veto rules in U2.8. Figure 3 displays a hypothetical probe with eight equal probability masses. Both means include zero payments. The paper source archive contains identical figures and numbers.tex.
