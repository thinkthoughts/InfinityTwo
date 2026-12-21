"""Regression tests for the input contracts and guards of the archive. Standard library only.

    python3 -m unittest tests/test_contracts.py            (from the repository root)

INFINITYTWO_SCRIPTS selects another Scripts directory."""
import importlib, os, sys, tempfile, unittest
from fractions import Fraction as F
from pathlib import Path

SCRIPTS = Path(os.environ.get("INFINITYTWO_SCRIPTS") or Path(__file__).resolve().parents[1] / "Scripts").resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))
import exchange_core as X, wave_core as W  # noqa: E402


class Inputs(unittest.TestCase):
    def test_negative_stage_is_refused(self):
        for k in (-1, -2, -7):
            with self.assertRaises(ValueError): X.heat_read([F(8), F(0), F(0), F(0)], k)
            with self.assertRaises(ValueError): X.viscous_read([F(1), F(2), F(3), F(4)], k)

    def test_stage_zero_and_later_are_read(self):
        self.assertEqual(X.heat_read([F(8), F(0), F(0), F(0), F(0), F(0)], 0)[0], [8, 0, 0, 0, 0, 0])
        self.assertEqual(X.heat_read([F(8), F(0), F(0), F(0), F(0), F(0)], 3)[0], [0, 3, 0, 2, 0, 3])

    def test_wave_stages_of_unequal_length_are_refused(self):
        V = [F(6), 0, 0, 0, 0, 0]
        for V1 in ([0, 3, 0, 0, 0, 3, 60], [0, 3, 0, 0, 0]):
            with self.assertRaises(ValueError): W.wave_split(V, [F(x) for x in V1])
        self.assertEqual(W.wave_read(W.wave_split(V, [F(x) for x in (0, 3, 0, 0, 0, 3)]), 3)[0], [0, 0, 0, 6, 0, 0])

    def test_advection_counts_of_unequal_length_are_refused(self):
        for V in ([3, -1, 0, 2, 9], [3, -1, 0]):
            with self.assertRaises(ValueError): W.advect_read([1, 3, 5, 7], V, 1, 2, 4)
        self.assertEqual(W.advect_read([1, 3, 5, 7], [3, -1, 0, 2], 1, 2, 4)[0], [(3, 3), (5, -1), (7, 0), (1, 2)])


class IndependenceCertificate(unittest.TestCase):
    def certify(self, module, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.py"; p.write_text(text); return importlib.import_module(module).certify_classical(str(p))

    def test_every_name_of_an_import_statement_is_read(self):
        for m in ("C_wave", "D_elliptic", "E_heat", "F_viscous"):
            with self.subTest(m):
                self.assertTrue(self.certify(m, "import math\n"))
                self.assertFalse(self.certify(m, "import math, wave_core\n"))
                self.assertFalse(self.certify(m, "from exchange_core import heat_read\n"))


class PathWeightCharge(unittest.TestCase):
    def test_appendix_e_recounts_the_path_weights(self):
        """An undercharged path_weights must fail Appendix E (it passed before the recount covered the weights)."""
        import shutil, subprocess
        with tempfile.TemporaryDirectory() as d:
            for f in SCRIPTS.glob("*.py"): shutil.copy(f, d)
            p = Path(d) / "exchange_core.py"; s = p.read_text(); self.assertEqual(s.count("    return w, ops\n"), 1)
            p.write_text(s.replace("    return w, ops\n", "    return w, 0\n"))
            r = subprocess.run([sys.executable, "-I", "-B", "E_heat.py"], cwd=d, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0); self.assertIn("[FAIL] E.9 the charge equals a recount", r.stdout)


class MutationAudit(unittest.TestCase):
    """Appendix H must count what the checks detect, not a protocol tripping over its own fault anchors."""
    @classmethod
    def setUpClass(cls):
        cls.H = importlib.import_module("H_mutation_audit")
        cls.detected = staticmethod(getattr(cls.H, "detected", lambda rc, out: rc != 0))

    def audit(self, old, new):
        import shutil
        d = self.H.copy_archive()
        try:
            self.assertTrue(self.H.mutate(d, "elliptic_core.py", old, new)); return self.detected(*self.H.run(d, "D_elliptic.py"))
        finally: shutil.rmtree(d)

    def test_an_edit_that_changes_nothing_is_not_a_detected_fault(self):
        self.assertFalse(self.audit("S += g; T += S; ops += 2", "S += g;  T += S; ops += 2"))

    def test_the_same_line_made_wrong_is_detected(self):
        self.assertTrue(self.audit("S += g; T += S; ops += 2", "S += g; T += g; ops += 2"))


if __name__ == "__main__":
    unittest.main()
