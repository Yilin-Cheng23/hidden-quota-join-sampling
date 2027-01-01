"""Figure 1. Exact schedule-only test. Run python -I -B crossings.py.
An aligned doubling is counted when its last grant has arrived.
No stream contents, throughput, or sampling trials are simulated.
"""
from pathlib import Path
from runpy import run_path

assert __debug__
cal = run_path(str(Path(__file__).with_name("catalogue_standalone.py")))
count = cal["count"]
w = 122880
W = w + 8
L = (W - 1).bit_length()
windows, offers = cal["curves"](w, 12, 20)
end = windows[-1][-1]
y = windows[0][3]
x = windows[0][2]
early = (1 << (y-1)) - 1

def levels(c):
    return [c[max(0, i - (i % 2) - 2)] for i in range(w+1)]

def slack(c):
    b = levels(c)
    # floor(log2(W^2 / (W-i)^2)) is exact using integer division.
    def defect(i):
        e = b[i]
        return i+1 - (W*W // ((W-i)**2)).bit_length() - 6*e - 2*b[i-e] - 2*L
    peak = max(range(w+1), key=defect)
    return defect(peak), b[y], b[x]

def floor_check(pair):
    b = levels(list(map(min, zip(*pair))))
    def exponent(i):
        return i - 6*b[i] - 2*b[i-b[i]] - 2*L
    # Compare 2^deficit exactly. The common denominator is W^2.
    top = max(map(exponent, range(w+1)))
    # W^2 < 2^(2L), so an exponent more than 2L below top cannot win.
    candidates = (i for i in range(w+1) if exponent(i) >= top - 2*L)
    best = max(candidates, key=lambda i: (W-i)**2 << (exponent(i)-top+2*L))
    for i in (x, best):
        need = exponent(i)+1 - (W*W // ((W-i)**2)).bit_length()
        print("floor index, levels, integer slack", i, b[i], b[i-b[i]], need)

single = [slack(c) for c in offers]
print("indices", y, x, "slack and levels", single[:2])
floor_check(offers[:2])
print("d max_individual_slack floor_slack refusals suppressed max_refusals early_gap final_gap")
for d in (2,4,8,12):
    public = offers[:d]
    floor = list(map(min, zip(*public)))
    logs = [count(w, public, t, end) for t in range(d)]
    for t, entry in enumerate(public):
        assert logs[t][2] == count(w, [entry], 0, end)[2]
    def gap(t):
        alt = count(w, public, 1, t)[2]
        assert alt == count(w, public[1:2], 0, t)[2]
        return alt - count(w, [floor], 0, t)[2]
    print(d, max(v[0] for v in single[:d]), slack(floor)[0],
          len(logs[0][0]), logs[0][1], max(len(r) for r,_,_ in logs), gap(early), gap(end))

