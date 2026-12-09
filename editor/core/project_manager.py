import os
import json
import shutil
from datetime import datetime
from typing import Dict, Any, List
from .dat_parser import (
    UNITS_PARSER,
    WEAPONS_PARSER,
    UPGRADES_PARSER,
    TECHDATA_PARSER,
    TblHandler,
)

DEFAULT_UNIT_NAMES_KO = [
    "테란 마린", "테란 고스트", "테란 벌처", "테란 골리앗", "골리앗 포탑",
    "시즈 탱크(탱크모드)", "탱크 포탑", "테란 SCV", "테란 레이스", "테란 사이언스 베슬",
    "기요틴(미사용)", "테란 드랍십", "테란 배틀크루저", "벌처 스파이더 마인", "핵 미사일",
    "테란 시민", "사라 케리건", "알렉세이 스투코프", "듀크(노라드II)", "듀크(시즈)",
]


class ModProject:
    def __init__(self, name: str = "신규 모드 프로젝트", base_dir: str = "sample_mods"):
        self.name = name
        self.base_dir = base_dir
        self.project_path = os.path.join(base_dir, name.replace(" ", "_"))
        self.version = "1.0.0"
        self.author = "개발 총괄자"

        self.units_data = UNITS_PARSER.create_blank()
        self.weapons_data = WEAPONS_PARSER.create_blank()
        self.upgrades_data = UPGRADES_PARSER.create_blank()
        self.techdata_data = TECHDATA_PARSER.create_blank()
        self.tbl_strings: List[str] = self._init_default_tbl()

        self.extended_units: List[Dict[str, Any]] = []
        self.custom_races: List[Dict[str, Any]] = [
            {"id": 0, "name": "저그", "enabled": True},
            {"id": 1, "name": "테란", "enabled": True},
            {"id": 2, "name": "프로토스", "enabled": True},
        ]

        self.engine_extensions: Dict[str, Any] = {
            "max_supply": 200,
            "max_selection_limit": 12,
            "production_queue_size": 5,
            "multi_building_production": False,
            "auto_worker_mine": False,
            "auto_production": False,
            "auto_research": False,
            "mineral_gather_amount": 8,
            "gas_gather_amount": 8,
            "gather_speed_percent": 100,
            "global_build_speed_percent": 100,
            "start_minerals": 50,
            "start_gas": 0,
            "start_workers": 4,
        }

        self.ai_profiles: List[Dict[str, Any]] = [
            {
                "id": "ai_balanced_01",
                "name": "균형형 적응 AI (기본)",
                "archetype": "균형형",
                "aggression": 50,
                "defense": 50,
                "expansion": 50,
                "difficulty": "보통",
                "use_counter_units": True,
                "dynamic_scout_reaction": True,
                "multi_prong_harass": False,
                "rules": [
                    {
                        "condition": "상대 공중 유닛 비율 >= 30%",
                        "action": "대공 카운터 유닛 생산 비중 2배 증가",
                    },
                    {
                        "condition": "아군 미네랄 >= 1000 AND 앞마당 미확보",
                        "action": "즉시 멀티 확장 및 방어 타워 건설",
                    },
                ],
            }
        ]

        self._init_realistic_defaults()

    def _init_default_tbl(self) -> List[str]:
        strings = ["None"]
        for i in range(228):
            if i < len(DEFAULT_UNIT_NAMES_KO):
                strings.append(DEFAULT_UNIT_NAMES_KO[i])
            else:
                strings.append(f"유닛 슬롯 #{i}")
        return strings

    def _init_realistic_defaults(self):
        self.units_data["hit_points"][0] = 40 * 256
        self.units_data["mineral_cost"][0] = 50
        self.units_data["build_time"][0] = 360
        self.units_data["supply_required"][0] = 2
        self.units_data["ground_weapon"][0] = 0
        self.units_data["air_weapon"][0] = 0
        self.units_data["max_ground_hits"][0] = 1
        self.units_data["max_air_hits"][0] = 1
        self.units_data["sight_range"][0] = 7
        self.units_data["unit_size"][0] = 1
        self.units_data["group_flags"][0] = 2

        self.weapons_data["damage_amount"][0] = 6
        self.weapons_data["damage_bonus"][0] = 1
        self.weapons_data["weapon_cooldown"][0] = 15
        self.weapons_data["maximum_range"][0] = 128
        self.weapons_data["weapon_type"][0] = 3

        self.units_data["hit_points"][7] = 60 * 256
        self.units_data["mineral_cost"][7] = 50
        self.units_data["build_time"][7] = 300
        self.units_data["supply_required"][7] = 2
        self.units_data["group_flags"][7] = 2

    def import_from_game_dir(self, game_dir: str) -> List[str]:
        loaded_files = []
        dat_map = {
            "units.dat": (UNITS_PARSER, "units_data"),
            "weapons.dat": (WEAPONS_PARSER, "weapons_data"),
            "upgrades.dat": (UPGRADES_PARSER, "upgrades_data"),
            "techdata.dat": (TECHDATA_PARSER, "techdata_data"),
        }
        for fname, (parser, attr) in dat_map.items():
            candidates = [
                os.path.join(game_dir, "arr", fname),
                os.path.join(game_dir, fname),
            ]
            for path in candidates:
                if os.path.isfile(path):
                    with open(path, "rb") as f:
                        setattr(self, attr, parser.parse(f.read()))
                    loaded_files.append(fname)
                    break

        tbl_candidates = [
            os.path.join(game_dir, "rez", "stat_txt.tbl"),
            os.path.join(game_dir, "stat_txt.tbl"),
        ]
        for path in tbl_candidates:
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    self.tbl_strings = TblHandler.parse(f.read())
                loaded_files.append("stat_txt.tbl")
                break

        return loaded_files

    def validate(self) -> List[str]:
        warnings: List[str] = []
        max_sup = self.engine_extensions.get("max_supply", 200)
        if not (200 <= max_sup <= 800):
            warnings.append(f"[엔진 확장] 최대 인구수({max_sup})가 권장 범위(200~800)를 벗어났습니다.")

        for idx in range(228):
            hp = self.units_data["hit_points"][idx]
            if hp < 0:
                warnings.append(f"[유닛 #{idx}] 체력이 음수입니다.")
            gw = self.units_data["ground_weapon"][idx]
            if gw > 130:
                warnings.append(f"[유닛 #{idx}] 잘못된 지상 무기 ID({gw})가 지정되었습니다.")

        for w_idx in range(130):
            if self.weapons_data["weapon_cooldown"][w_idx] == 0 and self.weapons_data["damage_amount"][w_idx] > 0:
                warnings.append(f"[무기 #{w_idx}] 공격 쿨타임이 0프레임으로 설정되어 게임 크래시 위험이 있습니다.")

        return warnings

    def save(self) -> str:
        os.makedirs(self.project_path, exist_ok=True)
        project_file = os.path.join(self.project_path, "project.json")

        if os.path.exists(project_file):
            backup_dir = os.path.join(self.project_path, "backups")
            os.makedirs(backup_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            shutil.copy2(project_file, os.path.join(backup_dir, f"project_{ts}.json"))

        payload = {
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "units_data": self.units_data,
            "weapons_data": self.weapons_data,
            "upgrades_data": self.upgrades_data,
            "techdata_data": self.techdata_data,
            "tbl_strings": self.tbl_strings,
            "extended_units": self.extended_units,
            "custom_races": self.custom_races,
            "engine_extensions": self.engine_extensions,
            "ai_profiles": self.ai_profiles,
        }
        with open(project_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return project_file

    @classmethod
    def load(cls, project_file: str) -> "ModProject":
        with open(project_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
        proj = cls(name=payload.get("name", "불러온 프로젝트"), base_dir=os.path.dirname(os.path.dirname(project_file)))
        proj.project_path = os.path.dirname(project_file)
        proj.version = payload.get("version", "1.0.0")
        proj.author = payload.get("author", "개발 총괄자")
        proj.units_data = payload["units_data"]
        proj.weapons_data = payload["weapons_data"]
        proj.upgrades_data = payload["upgrades_data"]
        proj.techdata_data = payload["techdata_data"]
        proj.tbl_strings = payload["tbl_strings"]
        proj.extended_units = payload.get("extended_units", [])
        proj.custom_races = payload.get("custom_races", proj.custom_races)
        proj.engine_extensions = payload.get("engine_extensions", proj.engine_extensions)
        proj.ai_profiles = payload.get("ai_profiles", proj.ai_profiles)
        return proj
