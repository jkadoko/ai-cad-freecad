"""Unit tests for FreeCAD-Agent build scripts and curated benchmark examples."""

import json
import math
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestFreeCADAgentBenchmarks(unittest.TestCase):
    """Verify portability, helical kinematics, and validated B-Rep benchmark artifacts."""

    def test_scripts_contain_no_hardcoded_user_paths(self) -> None:
        scripts_dir = REPO_ROOT / "scripts"
        py_files = list(scripts_dir.glob("*.py"))
        self.assertGreaterEqual(len(py_files), 2)
        for py_file in py_files:
            content = py_file.read_text(encoding="utf-8")
            self.assertNotIn("Users\\Jonah", content)
            self.assertNotIn("Users/Jonah", content)
            self.assertIn("PARAMS =", content)

    def test_helical_lead_formula(self) -> None:
        pitch_dia_mm = 20.0
        helix_angle_deg = 21.5
        face_width_mm = 8.0
        lead_mm = (math.pi * pitch_dia_mm) / math.tan(math.radians(helix_angle_deg))
        face_twist_deg = 360.0 * (face_width_mm / lead_mm)
        self.assertAlmostEqual(lead_mm, 159.508, places=2)
        self.assertAlmostEqual(face_twist_deg, 18.0555, places=3)

    def test_curated_examples_passed_validation(self) -> None:
        expected = {
            "spur_gear_3757N46": (16.0, 37.0),
            "helical_gear_3598N161": (18.0, 22.0),
        }
        for slug, (width_mm, od_mm) in expected.items():
            ex_dir = REPO_ROOT / "examples" / slug
            report_file = ex_dir / "validation_report.json"
            self.assertTrue(report_file.is_file(), f"Missing {report_file}")
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertTrue(report["all_passed"])
            self.assertTrue(report["is_valid"])
            self.assertEqual(report["num_solids"], 1)
            self.assertAlmostEqual(report["bbox_x_mm"], width_mm, delta=0.05)
            self.assertAlmostEqual(report["circumscribed_od_mm"], od_mm, delta=0.05)
            for key in ("fcstd", "step", "stl"):
                rel_path = report["exports"][key]
                self.assertFalse(":" in rel_path, f"Absolute path leaked: {rel_path}")
                self.assertTrue((REPO_ROOT / rel_path).is_file())


if __name__ == "__main__":
    unittest.main()
