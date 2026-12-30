"""Unit tests for Actuarial Buhlmann-Straub Credibility Lab."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from credibility_lab import (
    RiskGroup,
    fit_buhlmann_straub,
    limited_fluctuation_full_credibility_n,
    render_credibility_report_html,
    sample_commercial_fleet_book,
)


class TestBuhlmannStraub(unittest.TestCase):
    def test_classic_full_credibility_1082_benchmark(self) -> None:
        # 90% confidence (z=1.64485), 5% tolerance => ~1,082 claims
        n = limited_fluctuation_full_credibility_n(confidence_z=1.64485, tolerance_k=0.05, cv_severity=0.0)
        self.assertAlmostEqual(n, 1082.2, delta=1.0)

    def test_larger_exposure_receives_strictly_higher_credibility_z(self) -> None:
        rep = fit_buhlmann_straub(sample_commercial_fleet_book())
        by_id = {r.group_id: r for r in rep.results}
        self.assertGreater(by_id["Fleet_Delta_Highway"].credibility_z, by_id["Fleet_Gamma_Startup"].credibility_z)
        self.assertGreater(rep.vhm_a_hat, 0.0)
        self.assertGreater(rep.buhlmann_k, 0.0)

    def test_credibility_premium_lies_strictly_between_raw_and_collective_mean(self) -> None:
        rep = fit_buhlmann_straub(sample_commercial_fleet_book())
        for r in rep.results:
            lo = min(r.raw_pure_premium, rep.collective_mean_mu)
            hi = max(r.raw_pure_premium, rep.collective_mean_mu)
            self.assertTrue(lo - 0.05 <= r.credibility_premium <= hi + 0.05)

    def test_identical_groups_collapse_vhm_to_zero_and_z_to_zero(self) -> None:
        groups = [
            RiskGroup("A", [10, 10, 10], [1000, 1200, 800]),
            RiskGroup("B", [10, 10, 10], [1000, 1200, 800]),
        ]
        rep = fit_buhlmann_straub(groups)
        self.assertEqual(rep.vhm_a_hat, 0.0)
        for r in rep.results:
            self.assertEqual(r.credibility_z, 0.0)
            self.assertAlmostEqual(r.credibility_premium, rep.collective_mean_mu, places=2)

    def test_balance_property_weighted_credibility_equals_mean_for_equal_exposures(self) -> None:
        groups = [
            RiskGroup("G1", [50, 50], [50_000, 55_000]),
            RiskGroup("G2", [50, 50], [80_000, 85_000]),
            RiskGroup("G3", [50, 50], [30_000, 35_000]),
        ]
        rep = fit_buhlmann_straub(groups)
        avg_cred = sum(r.credibility_premium for r in rep.results) / len(rep.results)
        self.assertAlmostEqual(avg_cred, rep.collective_mean_mu, delta=0.5)

    def test_rejects_single_group(self) -> None:
        with self.assertRaises(ValueError):
            fit_buhlmann_straub([RiskGroup("OnlyOne", [10, 10], [100, 120])])

    def test_rejects_nonpositive_exposure(self) -> None:
        with self.assertRaises(ValueError):
            fit_buhlmann_straub([RiskGroup("A", [10, 0], [100, 0]), RiskGroup("B", [10, 10], [100, 100])])

    def test_warm_svg_report_renders(self) -> None:
        rep = fit_buhlmann_straub(sample_commercial_fleet_book())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cred.html"
            html = render_credibility_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("Credibility", html)


if __name__ == "__main__":
    unittest.main()
