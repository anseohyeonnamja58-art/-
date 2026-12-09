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
    FLINGY_PARSER,
    SPRITES_PARSER,
    IMAGES_PARSER,
    SFXDATA_PARSER,
    PORTDATA_PARSER,
    ORDERS_PARSER,
    ALL_DAT_PARSERS,
    TblHandler,
)
from .mpq_bridge import MpqBridge


class ModProject:
    def __init__(self, name: str = "신규_코스모나시_모드", base_dir: str = "projects"):
        self.name = name
        self.version = "1.0.0"
        self.author = "개발 총괄자"
        self.base_dir = base_dir
        self.project_path = os.path.join(base_dir, name.replace(" ", "_"))

        self.units_data = UNITS_PARSER.create_blank()
        self.weapons_data = WEAPONS_PARSER.create_blank()
        self.upgrades_data = UPGRADES_PARSER.create_blank()
        self.techdata_data = TECHDATA_PARSER.create_blank()
        self.flingy_data = FLINGY_PARSER.create_blank()
        self.sprites_data = SPRITES_PARSER.create_blank()
        self.images_data = IMAGES_PARSER.create_blank()
        self.sfxdata_data = SFXDATA_PARSER.create_blank()
        self.portdata_data = PORTDATA_PARSER.create_blank()
        self.orders_data = ORDERS_PARSER.create_blank()
        self.tbl_strings: List[str] = self._init_default_tbl()

        self.extended_units: List[Dict[str, Any]] = []
        self.custom_abilities: List[Dict[str, Any]] = []
        self.custom_races: List[Dict[str, Any]] = [
            {"id": 0, "name": "저그 (Zerg)", "subfaction": "기본 군단"},
            {"id": 1, "name": "테란 (Terran)", "subfaction": "자치령"},
            {"id": 2, "name": "프로토스 (Protoss)", "subfaction": "칼라이"},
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
            "global_build_speed_percent": 100,
            "start_minerals": 50,
            "start_gas": 0,
        }

        self.ai_profiles: List[Dict[str, Any]] = [
            {
                "name": "표준 적응형 AI (균형)",
                "archetype": "균형형",
                "aggression": 50,
                "defense": 50,
                "expansion": 50,
                "difficulty": "보통",
                "use_counter_units": True,
                "multi_prong_harass": False,
                "rules": [
                    {"if_cond": "적 공중 유닛 비율 >= 30%", "then_act": "대공 카운터 유닛 생산 비중 +40%"},
                    {"if_cond": "미네랄 >= 600 및 일꾼 포화", "then_act": "멀티 확장 기지 건설"},
                ],
            }
        ]

    def _init_default_tbl(self) -> List[str]:
        base = ["None"] * 250
        sample_names = {
            1: "테란 마린 (Terran Marine)",
            2: "테란 고스트 (Terran Ghost)",
            3: "테란 벌처 (Terran Vulture)",
            4: "테란 골리앗 (Terran Goliath)",
            6: "테란 시즈 탱크 (Siege Tank)",
            8: "테란 SCV (Terran SCV)",
            9: "테란 레이스 (Terran Wraith)",
            13: "테란 배틀크루저 (Battlecruiser)",
            38: "저그 저글링 (Zerg Zergling)",
            39: "저그 히드라리스크 (Hydralisk)",
            40: "저그 울트라리스크 (Ultralisk)",
            44: "저그 뮤탈리스크 (Mutalisk)",
            61: "프로토스 질럿 (Protoss Zealot)",
            62: "프로토스 드라군 (Protoss Dragoon)",
            64: "프로토스 프로브 (Protoss Probe)",
            68: "프로토스 캐리어 (Protoss Carrier)",
            107: "커맨드 센터 (Command Center)",
            132: "해처리 (Hatchery)",
            155: "넥서스 (Nexus)",
        }
        for idx, label in sample_names.items():
            base[idx] = label
        for i in range(228):
            self.units_data["unit_map_string"][i] = i + 1
            self.units_data["hit_points"][i] = 100 * 256
            self.units_data["mineral_cost"][i] = 50
            self.units_data["build_time"][i] = 360
        return base

    def import_from_game_dir(self, game_dir: str) -> List[str]:
        temp_extract = os.path.join(self.project_path, "_extracted_base")
        bridge = MpqBridge(game_dir)
        bridge.extract_from_game_folder(game_dir, temp_extract)

        loaded_files = []
        for fname, (parser, attr) in ALL_DAT_PARSERS.items():
            candidates = [
                os.path.join(temp_extract, "arr", fname),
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
            os.path.join(temp_extract, "rez", "stat_txt.tbl"),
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

    def simulate_ai_decision(self, scenario: Dict[str, Any]) -> List[str]:
        ai = self.ai_profiles[0]
        triggered = [f"[기본 성향: {ai['archetype']}] 공격성 {ai['aggression']} / 방어성 {ai['defense']} / 확장성 {ai['expansion']}"]
        if ai.get("use_counter_units") and scenario.get("enemy_air_ratio", 0) >= 30:
            triggered.append("-> 적 공중 비율 30% 이상 감지: 대공 카운터 유닛 생산 비중 +40% 가동")
        if ai.get("multi_prong_harass") and scenario.get("minerals", 0) >= 400:
            triggered.append("-> 견제형 타격대 편성: 적 멀티 동시다발 견제 명령 하달")
        for rule in ai.get("rules", []):
            cond = rule.get("if_cond", "")
            act = rule.get("then_act", "")
            if ("공중" in cond and scenario.get("enemy_air_ratio", 0) >= 30) or (
                "미네랄" in cond and scenario.get("minerals", 0) >= 600
            ) or ("기갑" in cond and scenario.get("enemy_mech_ratio", 0) >= 30):
                triggered.append(f"-> 규칙 발동 [{cond}] => {act}")
        return triggered

    def validate(self) -> List[str]:
        warnings = []
        if self.engine_extensions["max_supply"] < 10 or self.engine_extensions["max_supply"] > 1000:
            warnings.append("최대 인구수는 10 ~ 1000 사이로 설정하는 것을 권장합니다.")
        for i in range(228):
            if self.units_data["hit_points"][i] <= 0:
                warnings.append(f"유닛 ID {i}: 최대 체력이 0 이하입니다.")
            gw = self.units_data["ground_weapon"][i]
            if gw != 130 and gw >= 130:
                warnings.append(f"유닛 ID {i}: 유효하지 않은 지상 무기 ID({gw})가 참조되었습니다.")
        return warnings

    def save(self) -> str:
        os.makedirs(self.project_path, exist_ok=True)
        project_file = os.path.join(self.project_path, "project.scre.json")
        if os.path.isfile(project_file):
            backup_dir = os.path.join(self.project_path, "backups")
            os.makedirs(backup_dir, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            shutil.copy2(project_file, os.path.join(backup_dir, f"project_{stamp}.json"))

        payload = {
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "units_data": self.units_data,
            "weapons_data": self.weapons_data,
            "upgrades_data": self.upgrades_data,
            "techdata_data": self.techdata_data,
            "flingy_data": self.flingy_data,
            "sprites_data": self.sprites_data,
            "images_data": self.images_data,
            "sfxdata_data": self.sfxdata_data,
            "portdata_data": self.portdata_data,
            "orders_data": self.orders_data,
            "tbl_strings": self.tbl_strings,
            "extended_units": self.extended_units,
            "custom_abilities": self.custom_abilities,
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
        for _, attr in ALL_DAT_PARSERS.values():
            if attr in payload:
                setattr(proj, attr, payload[attr])
        proj.tbl_strings = payload["tbl_strings"]
        proj.extended_units = payload.get("extended_units", [])
        proj.custom_abilities = payload.get("custom_abilities", [])
        proj.custom_races = payload.get("custom_races", proj.custom_races)
        proj.engine_extensions = payload.get("engine_extensions", proj.engine_extensions)
        proj.ai_profiles = payload.get("ai_profiles", proj.ai_profiles)
        return proj
