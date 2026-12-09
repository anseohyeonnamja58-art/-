import os
import unittest
from editor.core.dat_parser import UNITS_PARSER, WEAPONS_PARSER, UPGRADES_PARSER, TECHDATA_PARSER, TblHandler
from editor.core.project_manager import ModProject
from editor.core.builder import ModBuilder


class TestStarCraftRevolutionCore(unittest.TestCase):
    def test_binary_dat_exact_sizes(self):
        self.assertEqual(UNITS_PARSER.expected_size, 19876)
        self.assertEqual(WEAPONS_PARSER.expected_size, 5460)
        self.assertEqual(UPGRADES_PARSER.expected_size, 1281)
        self.assertEqual(TECHDATA_PARSER.expected_size, 836)

    def test_dat_roundtrip_serialization(self):
        proj = ModProject("테스트_검증_모드", base_dir="tests_tmp")
        proj.units_data["hit_points"][0] = 120 * 256
        raw = UNITS_PARSER.serialize(proj.units_data)
        self.assertEqual(len(raw), 19876)
        restored = UNITS_PARSER.parse(raw)
        self.assertEqual(restored["hit_points"][0], 120 * 256)

    def test_tbl_korean_roundtrip(self):
        strings = ["None", "테란 마린 개량형", "커스텀 시즈 탱크"]
        raw = TblHandler.serialize(strings)
        restored = TblHandler.parse(raw)
        self.assertEqual(restored, strings)

    def test_full_build_and_zip_export(self):
        proj = ModProject("빌드_테스트_모드", base_dir="tests_tmp")
        proj.engine_extensions["max_supply"] = 400
        proj.save()
        build_dir, zip_path = ModBuilder(proj).build()
        self.assertTrue(os.path.isfile(os.path.join(build_dir, "arr", "units.dat")))
        self.assertTrue(os.path.isfile(os.path.join(build_dir, "rez", "stat_txt.tbl")))
        self.assertTrue(os.path.isfile(os.path.join(build_dir, "scre_runtime.json")))
        self.assertTrue(os.path.isfile(zip_path))


if __name__ == "__main__":
    unittest.main()
