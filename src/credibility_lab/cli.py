"""CLI entrypoint for Actuarial Buhlmann-Straub Credibility Lab."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import fit_buhlmann_straub, sample_commercial_fleet_book
from .report import render_credibility_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="credibility-lab", description="Empirical Bayes Buhlmann-Straub Credibility Engine.")
    parser.add_argument("--report", type=str, default=None)
    args = parser.parse_args(argv)

    rep = fit_buhlmann_straub(sample_commercial_fleet_book())
    print(f"Buhlmann-Straub: mu=${rep.collective_mean_mu:,.2f}, v={rep.epv_v_hat:,.1f}, a={rep.vhm_a_hat:,.1f}, k={rep.buhlmann_k:,.2f}")
    if args.report:
        render_credibility_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
