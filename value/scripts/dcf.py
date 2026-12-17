#!/usr/bin/env python3
"""Three-scenario free-cash-flow DCF for the `value` skill. Standard library only.

Example (Nvidia, billions):
  python3 dcf.py --revenue 361.7 --fcf 148.7 --consensus 423 727 933 1080 1150 \
      --cash 97.7 --debt 32.4 --shares 24.19 --price 120.35
"""
import argparse
import json


def project(rev0, growths, years, terminal):
    """Revenue path for `years` years: the given growth rates, then a straight-line fade to `terminal` by the last year."""
    g = list(growths)[:years]
    if len(g) < years:
        start = g[-1] if g else terminal
        n = years - len(g)
        g += [start + (terminal - start) * (i + 1) / n for i in range(n)]
    revs, r = [], rev0
    for x in g:
        r *= 1 + x
        revs.append(r)
    return revs, g


def value(revs, margin, discount, terminal, cash, debt, shares):
    pv = sum(r * margin / (1 + discount) ** (i + 1) for i, r in enumerate(revs))
    tv = revs[-1] * margin * (1 + terminal) / (discount - terminal) / (1 + discount) ** len(revs)
    return (pv + tv + cash - debt) / shares


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--revenue', type=float, required=True, help='TTM revenue')
    p.add_argument('--fcf', type=float, required=True, help='TTM free cash flow')
    p.add_argument('--consensus', type=float, nargs='+', required=True,
                   help='consensus revenue for the current fiscal year, then the following years')
    p.add_argument('--cash', type=float, default=0.0, help='cash + short-term investments')
    p.add_argument('--debt', type=float, default=0.0)
    p.add_argument('--shares', type=float, required=True, help='diluted shares')
    p.add_argument('--price', type=float, required=True)
    p.add_argument('--discount', type=float, default=0.10)
    p.add_argument('--terminal', type=float, default=0.03)
    p.add_argument('--margin', type=float, default=None, help='FCF margin (default: TTM FCF / TTM revenue)')
    p.add_argument('--years', type=int, default=10)
    a = p.parse_args()

    margin = a.margin if a.margin is not None else a.fcf / a.revenue
    # consensus growth path: TTM -> FY1, FY1 -> FY2, ...
    pts = [a.revenue] + a.consensus
    cons_g = [pts[i + 1] / pts[i] - 1 for i in range(len(pts) - 1)]
    args = (margin, a.discount, None, a.cash, a.debt, a.shares)

    out = {}
    revs, g = project(a.revenue, cons_g, a.years, a.terminal)
    out['best'] = dict(label='Best: analyst forecasts', growth=g, value=value(revs, margin, a.discount, a.terminal, a.cash, a.debt, a.shares))
    half = cons_g[:1] + [x / 2 for x in cons_g[1:]]
    revs, g = project(a.revenue, half, a.years, a.terminal)
    out['target'] = dict(label='Target: half of analyst growth', growth=g, value=value(revs, margin, a.discount, a.terminal, a.cash, a.debt, a.shares))
    revs, g = project(a.revenue, cons_g[:1] + [0.0] * (a.years - 1), a.years, 0.0)
    out['worst'] = dict(label='Worst: sales stop growing after this year', growth=g, value=value(revs, margin, a.discount, 0.0, a.cash, a.debt, a.shares))

    # steady growth rate (years 1-10, then terminal) that the current price implies
    lo, hi = -0.5, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        revs, _g = project(a.revenue, [mid] * a.years, a.years, a.terminal)
        if value(revs, margin, a.discount, a.terminal, a.cash, a.debt, a.shares) < a.price:
            lo = mid
        else:
            hi = mid
    implied = (lo + hi) / 2

    print(f"FCF margin {margin:.1%} | discount {a.discount:.1%} | terminal {a.terminal:.1%} | price ${a.price:,.2f}")
    print(f"{'Scenario':44s} {'Yr1-5 growth':>30s} {'Value/sh':>10s} {'vs price':>9s}")
    for k in ('worst', 'target', 'best'):
        s = out[k]
        gs = ' '.join(f"{x:+.0%}" for x in s['growth'][:5])
        print(f"{s['label']:44s} {gs:>30s} {s['value']:>10,.2f} {s['value'] / a.price - 1:>+9.0%}")
    print(f"Price implies about {implied:.1%} revenue growth a year for 10 years.")
    print(json.dumps({k: round(v['value'], 2) for k, v in out.items()} | {'implied_growth': round(implied, 4),
                                                                             'fcf_margin': round(margin, 4)}))


if __name__ == '__main__':
    main()
