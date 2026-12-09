import os
import unittest
from editor.core.dat_parser import (
    UNITS_PARSER,
    WEAPONS_PARSER,
    UPGRADES_PARSER,
    TECHDATA_PARSER,
    FLINGY_PARSER,
    SPRITES_PARSER,
    IMAGES_PARSER,
    SFXDATA_PARSER,
    PORTDATA_PARSER,
    ORDERS_PARSER,
    TblHandler,
)
from editor.core.project_manager import ModProject
from editor.core.builder import ModBuilder


class TestStarCraftRevolutionCore(unittest.TestCase):
    def test_binary_dat_exact_sizes(self):
        self.assertEqual(UNITS_PARSER.expected_size, 19876)
        self.assertEqual(WEAPONS_PARSER.expected_size, 5460)
        self.assertEqual(UPGRADES_PARSER.expected_size, 1281)
        self.assertEqual(TECHDATA_PARSER.expected_size, 836)
        self.assertEqual(FLINGY_PARSER.expected_size, 3135)
        self.assertEqual(SPRITES_PARSER.expected_size, 3229)
        self.assertEqual(IMAGES_PARSER.expected_size, 37962)
        self.assertEqual(SFXDATA_PARSER.expected_size, 10296)
        self.assertEqual(PORTDATA_PARSER.expected_size, 1320)
        self.assertEqual(ORDERS_PARSER.expected_size, 3969)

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

    def test_ai_simulation_evaluation(self):
        proj = ModProject("AI_시뮬레이션_검증", base_dir="tests_tmp")
        res = proj.simulate_ai_decision({"enemy_air_ratio": 50, "enemy_mech_ratio": 10, "minerals": 800})
        self.assertTrue(any("대공 카운터" in line for line in res))
        self.assertTrue(any("멀티 확장" in line for line in res))

    def test_full_build_and_zip_export(self):
        proj = ModProject("빌드_테스트_모드", base_dir="tests_tmp")
        proj.engine_extensions["max_supply"] = 400
        proj.save()
        build_dir, zip_path = ModBuilder(proj).build()
        for fname in (
            "units.dat", "weapons.dat", "upgrades.dat", "techdata.dat",
            "flingy.dat", "sprites.dat", "images.dat", "sfxdata.dat",
            "portdata.dat", "orders.dat"
        ):
            self.assertTrue(os.path.isfile(os.path.join(build_dir, "arr", fname)), f"Missing {fname}")
        self.assertTrue(os.path.isfile(os.path.join(build_dir, "rez", "stat_txt.tbl")))
        self.assertTrue(os.path.isfile(os.path.join(build_dir, "scre_runtime.json")))
        self.assertTrue(os.path.isfile(zip_path))


if __name__ == "__main__":
    unittest.main()
