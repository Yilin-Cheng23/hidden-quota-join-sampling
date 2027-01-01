"""Exact full-information pair controls. Run python -I -B veto_control.py DIR.

DIR contains both compressed inputs listed in controls.md. This script uses
the data loader and membership buckets of replay.py. It counts ideal laws,
without running randomized probes, a page service or a bounded sampler.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import comb
from pathlib import Path
import runpy
import sys

assert __debug__
replay = runpy.run_path(str(Path(__file__).with_name("replay.py")))
RULES = ("redraw", "one_veto", "direct_mix", "first_witness")
LOW, HIGH = Fraction(1, 4), Fraction(7, 4)


def bits(mask):
    return [i for i in range(3) if mask & (1 << i)]


def orientation(active, a, d):
    """Labels use the hub order in replay.py. All ties are fixed in advance."""
    if len(active) == 1:
        return None, None, 0
    def cost(pair):
        i, j = pair
        return max(a[i], a[j]) + max(d[i], d[j])
    # Minimize the cross sum before clipping g. Break ties lexicographically.
    pair = min(combinations(active, 2), key=lambda ij: (cost(ij), ij))
    i, j = pair
    # Use the larger cross exponent, favoring the user axis on a tie.
    # The smaller exponent supplies the child, with lower label first.
    axis = a if max(a[i], a[j]) >= max(d[i], d[j]) else d
    child, parent = sorted(pair, key=lambda k: (axis[k], k))
    return child, parent, cost(pair)


def classes(index, lengths):
    active = [i for i in range(3) if lengths[0][i] and lengths[1][i]]
    if not active:
        return Counter(), None, None, 0, 0, 0
    a, d = [{i: (side[i] - 1).bit_length() for i in active} for side in lengths]
    v = max(a[i] + d[i] for i in active)
    child, parent, cost = orientation(active, a, d)
    # Suppliers can be different labels and need not witness the cell.
    # Ignore all lists whose opposite side is empty at this prefix.
    def supplier(mask, exp):
        return min((exp[i], i) for i in active if mask & (1 << i))[0]
    hist = Counter()
    max_gap = 0
    for u, z in product(range(1, 8), repeat=2):
        count = len(index.bucket[0][u]) * len(index.bucket[1][z])
        w = u & z
        if not count or not w:
            continue
        assert all(i in active for i in bits(w))
        gap = v - supplier(u, a) - supplier(z, d)
        assert gap >= 0
        max_gap = max(max_gap, gap)
        hist[w, gap <= 14] += count
    return hist, child, parent, v, max(0, cost-v), max_gap


@lru_cache(None)
def survivors(left, right, child, parent):
    """An ordered assignment uses at most one test, even for two children."""
    if child is None:
        assert left == right and left.bit_count() == 1
        return 1
    kept = 0
    for i, j in product(bits(left), bits(right)):
        if i == child:
            veto = left & (1 << parent)
        elif j == child:
            veto = right & (1 << parent)
        else:
            veto = False
        kept += int(not veto)
    assert 1 <= kept <= 5
    return kept


@lru_cache(None)
def first_witness(left, right):
    """Choose only the first true label at each position, in hub order."""
    x, y = bits(left), bits(right)
    return sum(i == x[0] and j == y[0] for i, j in product(x, y))


def laws(hist, child, parent):
    # Collapse ordered assignments only after testing both cell orders.
    groups = Counter()
    for x, y in combinations_with_replacement(sorted(hist), 2):
        count = comb(hist[x], 2) if x == y else hist[x] * hist[y]
        if not count:
            continue
        l, r = x[0], y[0]
        paths = 2 * l.bit_count() * r.bit_count()
        veto = survivors(l, r, child, parent) + survivors(r, l, child, parent)
        first = first_witness(l, r) + first_witness(r, l)
        ordinary = x[1] and y[1]
        # Channel A keeps one assignment per order on ordinary pairs and
        # applies one veto otherwise. Channel B accepts only ordinary pairs.
        groups[paths, veto, first if ordinary else veto, first if ordinary else 0, first] += count
    pairs = comb(sum(hist.values()), 2)
    assert sum(groups.values()) == pairs
    totals = [sum(c * w[j] for w, c in groups.items()) for j in range(5)]
    assert all(totals) and totals[4] == 2*pairs
    ordinary_pairs = totals[3] // 2
    assert ordinary_pairs == comb(sum(c for (_, ordinary), c in hist.items() if ordinary), 2)
    assert (pairs-ordinary_pairs) * (1 << 14) <= 72 * pairs
    dist = [Counter() for _ in RULES]
    for weights, count in groups.items():
        p, a, b, c, first = (Fraction(pairs * w, total) for w, total in zip(weights, totals))
        # Normalize each channel separately, then choose A:B with odds 3:7.
        # Keeping the first true witness of each cell gives one assignment
        # per order for every distinct pair, hence exactly uniform mass.
        for result, density in zip(dist, (p, a, (3*b+7*c)/10, first)):
            result[density] += count
    assert all(sum(k*v for k, v in law.items()) == pairs for law in dist)
    return pairs, ordinary_pairs, dist


def run(ds, facts):
    idx = replay["Masks"]()
    lengths = [[0]*3 for _ in range(2)]
    stats = {name: [] for name in RULES}
    eligible = ordinary_prefixes = max_v = max_g = max_gap = 0
    min_ordinary = Fraction(1)
    for t, (side, label, endpoint) in enumerate(facts, 1):
        idx.add(side, label, endpoint)
        lengths[side][label] += 1
        h, child, parent, v, g, gap = classes(idx, lengths)
        n = sum(h.values())
        if n < 2:
            continue
        eligible += 1
        max_v, max_g, max_gap = max(max_v, v), max(max_g, g), max(max_gap, gap)
        pairs, ordinary, dist = laws(h, child, parent)
        ordinary_prefixes += int(ordinary == pairs)
        min_ordinary = min(min_ordinary, Fraction(ordinary, pairs))
        for name, law in zip(RULES, dist):
            below = sum(c for x, c in law.items() if x < LOW)
            above = sum(c for x, c in law.items() if x > HIGH)
            stats[name].append((t, below, above, min(law), max(law), pairs))
        multiplicity = [0]*4
        for (w, _), count in h.items():
            multiplicity[w.bit_count()] += count
        error, bad = replay["checkdist"](multiplicity)
        _, lo, hi, least, most, _ = stats["redraw"][-1]
        assert (bad, error) == (lo+hi, max(1-least, most-1))
    print(ds, "facts", len(facts), "eligible", eligible, "all_ordinary", ordinary_prefixes,
          "min_ordinary_fraction", min_ordinary, "max_v", max_v, "max_g", max_g,
          "max_supplier_gap", max_gap)
    print("final_cells", n, "ordinary_pairs", ordinary, "pairs", pairs,
          "child_parent_1based", (child+1, parent+1) if child is not None else None)
    for name, rows in stats.items():
        failures = [t for t, lo, hi, _, _, _ in rows if lo+hi]
        _, lo, hi, least, most, _ = rows[-1]
        print(name, "bad_prefixes", len(failures), "first", failures[0] if failures else None,
              "last", failures[-1] if failures else None, "final_below_above", lo, hi,
              "final_bad_pct", f"{100*(lo+hi)/pairs:.6f}",
              "final_density_range", least, most, "all_density_range",
              min(row[3] for row in rows), max(row[4] for row in rows))


    # The two controls use the same denominator at every matched prefix.
    deltas = []
    for plain, tested in zip(stats["redraw"], stats["one_veto"]):
        assert plain[0] == tested[0] and plain[5] == tested[5]
        delta = (tested[1] + tested[2]) - (plain[1] + plain[2])
        deltas.append((Fraction(delta, tested[5]), tested[0]))
    worst, when = max(deltas, key=lambda row: row[0])
    print("one_veto_vs_redraw", "prefixes_fewer_equal_more_bad_pairs",
          sum(x < 0 for x, _ in deltas), sum(x == 0 for x, _ in deltas),
          sum(x > 0 for x, _ in deltas), "max_bad_fraction_change", worst,
          "first_at_fact", when)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -I -B veto_control.py DIR")
    for name, sha in replay["FILES"].items():
        data, _, _ = replay["read"](Path(sys.argv[1])/(name+".txt.gz"), sha)
        run(name, data)
