#!/usr/bin/env python3
"""P191③: independent verification of AnyFlow2 `basis_weights` reference values.

Source of reference values: upstream `tests/unit-tests/minimax-h3-anyflow2.cc`
at ref=62358c9a, test `the_bases_are_the_references_mean_over_a_step` (8 cases).

Independent method: implement the *documented* math from
`generative-models/minimax-h3/metal-minimax-h3-transformer.h` (lines 1312-1316):
  - `basis` triangles at linspace(0, 1) in raw time u;
  - H3 time t = 1 - shift*u / (1 + (shift-1)*u);
  - each basis averaged over [1-u(t), 1-u(r)] against d(t)/du,
    a point value when the interval is empty.

Instead of porting the C++ closed-form series (`segment`), this script uses
64-point Gauss-Legendre quadrature on each triangle piece, i.e. a genuinely
independent numerical integration of the stated definition.
"""
import json
import math
import re
import struct
import sys
from pathlib import Path

LAB = Path("/Users/minichen/WorkBuddy/2026-11-12-21-10-11/vpipe-lab")
TEST_CC = LAB / "report/snapshots/r106/minimax-h3-anyflow2.cc"
VERDICT = LAB / "report/snapshots/r106/p191c-basis-weights-verdict.json"
LOG = LAB / "logs/r106/p191c-basis-weights.log"

N = 128
SPACING = 1.0 / (N - 1)
NQUAD = 64


def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def gauss_legendre(a, b, n=NQUAD):
    """Composite-free n-point Gauss-Legendre nodes/weights via Newton on Legendre P_n."""
    nodes, weights = [], []
    for i in range(1, n + 1):
        # Initial guess (Chebyshev-like)
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1.0)
            dx = -p1 / dp
            x += dx
            if abs(dx) < 1e-15:
                break
        w = 2.0 / ((1.0 - x * x) * dp * dp)
        nodes.append(0.5 * (b - a) * x + 0.5 * (a + b))
        weights.append(0.5 * (b - a) * w)
    return nodes, weights


def raw(mt, shift):
    """Inverse of t = 1 - shift*u/(1+(shift-1)*u)."""
    return (1.0 - mt) / (1.0 + (shift - 1.0) * mt)


def basis_weights_numeric(t, r, shift, n=N):
    """Numerically integrate each triangle basis against the H3 time measure."""
    spacing = 1.0 / (n - 1)
    k = shift - 1.0
    start = min(1.0, max(0.0, 1.0 - raw(t, shift)))
    end = min(1.0, max(0.0, 1.0 - raw(r, shift)))
    if n == 1 or end - start < 1e-6:
        # point value: linear interpolation between two nearest triangles
        w = [0.0] * n
        if n == 1:
            w[0] = 1.0
            return w
        for i in range(n):
            w[i] = max(0.0, 1.0 - abs(start - i * spacing) * (n - 1))
        s = sum(w)
        return [x / s for x in w]

    def measure_density(v):
        z = 1.0 + k * (1.0 - v)
        return shift / (z * z)

    # total mass of [start, end]
    xs, ws = gauss_legendre(start, end)
    delta = sum(w * measure_density(x) for x, w in zip(xs, ws))
    out = []
    for i in range(n):
        c = i * spacing
        # triangle_i(v) = max(0, 1 - |v - c|/spacing), support [c-spacing, c+spacing]
        lo = max(start, c - spacing)
        hi = min(end, c + spacing)
        if hi <= lo:
            out.append(0.0)
            continue
        # The triangle has a derivative kink at its peak c; split there so
        # Gauss-Legendre integrates two smooth pieces (otherwise ~2e-4 error).
        acc = 0.0
        for a, b in ((lo, min(c, hi)), (max(c, lo), hi)):
            if b <= a:
                continue
            xq, wq = gauss_legendre(a, b)
            for x, w in zip(xq, wq):
                tri = max(0.0, 1.0 - abs(x - c) / spacing)
                acc += w * tri * measure_density(x)
        out.append(acc / delta)
    return out


def parse_cases(src):
    block = src.split("const Case cases[] = {", 1)[1].split("};", 1)[0]
    pat = re.compile(r"\{\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*"
                     r"(\d+)\s*,\s*(\d+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*"
                     r"([-\d.eE+]+)\s*\}")
    out = []
    for m in pat.finditer(block):
        g = m.groups()
        out.append(dict(t=float(g[0]), r=float(g[1]), shift=float(g[2]),
                        first=int(g[3]), last=int(g[4]),
                        w_first=float(g[5]), w_second=float(g[6]), w_last=float(g[7])))
    return out


def main():
    src = TEST_CC.read_text(encoding="utf-8")
    cases = parse_cases(src)
    print(f"[P191c] parsed {len(cases)} reference cases from {TEST_CC}")
    assert len(cases) == 8, f"expected 8 cases, got {len(cases)}"

    rows = []
    worst = 0.0
    shape_ok = True
    for idx, c in enumerate(cases, 1):
        w = basis_weights_numeric(c["t"], c["r"], c["shift"])
        first = next((i for i, v in enumerate(w) if v != 0.0), -1)
        last = max((i for i, v in enumerate(w) if v != 0.0), default=-1)
        s = sum(w)
        rel = lambda a, b: abs(a - b) / b
        errs = {
            "first": rel(w[c["first"]], c["w_first"]),
            "second": rel(w[c["first"] + 1], c["w_second"]),
            "last": rel(w[c["last"]], c["w_last"]),
        }
        case_worst = max(errs.values())
        worst = max(worst, case_worst)
        ok = (first == c["first"] and last == c["last"]
              and abs(s - 1.0) < 1e-9 and case_worst < 1e-6)
        shape_ok = shape_ok and (first == c["first"] and last == c["last"]
                                 and abs(s - 1.0) < 1e-9)
        rows.append(dict(case=idx, t=c["t"], r=c["r"], shift=c["shift"],
                         ref_first=c["first"], ref_last=c["last"],
                         got_first=first, got_last=last, sum=round(s, 12),
                         ref=[c["w_first"], c["w_second"], c["w_last"]],
                         got=[w[c["first"]], w[c["first"] + 1], w[c["last"]]],
                         rel_err={k: float(f"{v:.6g}") for k, v in errs.items()},
                         worst_rel_err=float(f"{case_worst:.6g}"),
                         pass_case=ok))
        print(f"  case {idx}: shift={c['shift']:4.1f} t={c['t']:.6f} r={c['r']:.6f} "
              f"range=[{first},{last}] (ref [{c['first']},{c['last']}]) "
              f"sum={s:.9f} worst_rel={case_worst:.3g} {'OK' if ok else 'FAIL'}")

    pt = basis_weights_numeric(0.2, 0.2, 12.0)
    nz = sum(1 for v in pt if v != 0.0)
    pt_sum = sum(pt)
    print(f"[P191c] point t=r=0.2 shift=12: nz={nz} sum={pt_sum:.9f}")

    verdict = dict(
        task="P191③",
        method="independent 64-point Gauss-Legendre quadrature of documented basis_weights definition",
        reference="tgo-app-dev/vpipe@62358c9a tests/unit-tests/minimax-h3-anyflow2.cc",
        reference_count=len(cases),
        shape_ok=shape_ok,
        worst_relative_error=float(f"{worst:.6g}"),
        threshold=1e-6,
        point_case=dict(nz=nz, sum=pt_sum, ok=(1 <= nz <= 2 and abs(pt_sum - 1.0) < 1e-6)),
        all_pass=(shape_ok and worst < 1e-6 and 1 <= nz <= 2 and abs(pt_sum - 1.0) < 1e-6),
        cases=rows,
    )
    VERDICT.parent.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    VERDICT.write_text(json.dumps(verdict, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with LOG.open("w", encoding="utf-8") as f:
        f.write(f"[P191c] verdict={verdict['all_pass']} worst={worst:.6g} shape_ok={shape_ok} "
                f"point_nz={nz} point_sum={pt_sum:.9f}\n")
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[P191c] ALL_PASS={verdict['all_pass']} worst={worst:.6g} -> {VERDICT}")
    return 0 if verdict["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
