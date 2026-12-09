import os
import textwrap

FILES = {}

FILES["README.md"] = textwrap.dedent("""\
    # StarCraft Revolution Editor (SCRE)
    StarCraft: Brood War 1.16.1 전용 범용 통합 모드 제작 에디터 & x86 엔진 확장 플러그인
""")

FILES["main.py"] = textwrap.dedent("""\
    import sys
    import os

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from editor.ui.main_window import run_app

    if __name__ == "__main__":
        run_app()
""")

FILES["editor/__init__.py"] = ""
FILES["editor/core/__init__.py"] = ""
FILES["editor/ui/__init__.py"] = ""

FILES["editor/core/dat_definitions.py"] = textwrap.dedent("""\
    UNITS_DAT_LAYOUT = [
        ("graphics", "그래픽(Flingy ID)", 228, "B"),
        ("subunit1", "하위유닛1", 228, "H"),
        ("subunit2", "하위유닛2", 228, "H"),
        ("infestation", "감염유닛ID", 96, "H"),
        ("construction_animation", "건설애니메이션", 228, "I"),
        ("unit_direction", "초기방향", 228, "B"),
        ("shield_enable", "보호막사용(0/1)", 228, "B"),
        ("shield_amount", "최대보호막", 228, "H"),
        ("hit_points", "최대체력(x256)", 228, "I"),
        ("elevation_level", "고도레벨", 228, "B"),
        ("unknown", "이동플래그", 228, "B"),
        ("sublabel", "서브라벨", 228, "B"),
        ("comp_ai_idle", "컴퓨터AI대기명령", 228, "B"),
        ("human_ai_idle", "플레이어AI대기명령", 228, "B"),
        ("returnto_idle", "복귀대기명령", 228, "B"),
        ("attack_unit", "유닛공격명령", 228, "B"),
        ("attack_move", "어택땅명령", 228, "B"),
        ("ground_weapon", "지상무기ID", 228, "B"),
        ("max_ground_hits", "지상최대타격수", 228, "B"),
        ("air_weapon", "공중무기ID", 228, "B"),
        ("max_air_hits", "공중최대타격수", 228, "B"),
        ("ai_internal", "AI내부플래그", 228, "B"),
        ("special_ability_flags", "특수능력비트플래그", 228, "I"),
        ("target_acquisition_range", "적탐지사거리", 228, "B"),
        ("sight_range", "시야범위", 228, "B"),
        ("armor_upgrade", "방어력업그레이드ID", 228, "B"),
        ("unit_size", "유닛크기(0독립,1소형,2중형,3대형)", 228, "B"),
        ("armor", "기본방어력", 228, "B"),
        ("right_click_action", "우클릭행동", 228, "B"),
        ("ready_sound", "생산완료음성ID", 106, "H"),
        ("what_sound_start", "선택음성시작ID", 228, "H"),
        ("what_sound_end", "선택음성종료ID", 228, "H"),
        ("piss_sound_start", "짜증음성시작ID", 106, "H"),
        ("piss_sound_end", "짜증음성종료ID", 106, "H"),
        ("yes_sound_start", "이동음성시작ID", 106, "H"),
        ("yes_sound_end", "이동음성종료ID", 106, "H"),
        ("staredit_placement_box_width", "에디터배치폭", 228, "H"),
        ("staredit_placement_box_height", "에디터배치높이", 228, "H"),
        ("addon_horizontal", "애드온X오프셋", 96, "H"),
        ("addon_vertical", "애드온Y오프셋", 96, "H"),
        ("unit_size_left", "충돌박스좌측", 228, "H"),
        ("unit_size_up", "충돌박스상단", 228, "H"),
        ("unit_size_right", "충돌박스우측", 228, "H"),
        ("unit_size_down", "충돌박스하단", 228, "H"),
        ("portrait", "초상화ID", 228, "H"),
        ("mineral_cost", "미네랄비용", 228, "H"),
        ("vespene_cost", "가스비용", 228, "H"),
        ("build_time", "생산시간(프레임)", 228, "H"),
        ("unknown1", "요구사항오프셋", 228, "H"),
        ("star_edit_group_flags", "종족그룹플래그", 228, "B"),
        ("supply_provided", "제공인구수(x2)", 228, "B"),
        ("supply_required", "요구인구수(x2)", 228, "B"),
        ("space_required", "수송공간요구량", 228, "B"),
        ("space_provided", "수송공간제공량", 228, "B"),
        ("build_score", "생산점수", 228, "H"),
        ("destroy_score", "파괴점수", 228, "H"),
        ("unit_map_string", "맵에디터이름인덱스", 228, "H"),
        ("broodwar_flag", "브루드워전용플래그", 228, "B"),
        ("staredit_availability_flags", "에디터가용플래그", 228, "H"),
    ]

    WEAPONS_DAT_LAYOUT = [
        ("label", "무기이름TBL인덱스", 130, "H"),
        ("graphics", "투사체FlingyID", 130, "I"),
        ("unused", "특수효과", 130, "B"),
        ("target_flags", "공격대상플래그", 130, "H"),
        ("minimum_range", "최소사거리", 130, "I"),
        ("maximum_range", "최대사거리", 130, "I"),
        ("damage_upgrade", "공격력업그레이드ID", 130, "B"),
        ("weapon_type", "피해유형(0독립,1폭발,2진동,3일반,4방어무시)", 130, "B"),
        ("weapon_behavior", "투사체행동", 130, "B"),
        ("remove_after", "투사체유지시간", 130, "B"),
        ("weapon_effect", "광역효과유형", 130, "B"),
        ("inner_splash_range", "내부스플래시범위", 130, "H"),
        ("medium_splash_range", "중간스플래시범위", 130, "H"),
        ("outer_splash_range", "외부스플래시범위", 130, "H"),
        ("damage_amount", "기본공격력", 130, "H"),
        ("damage_bonus", "업그레이드당추가공격력", 130, "H"),
        ("weapon_cooldown", "공격속도(쿨다운프레임)", 130, "B"),
        ("damage_factor", "타격횟수배수", 130, "B"),
        ("attack_angle", "공격각도", 130, "B"),
        ("launch_spin", "발사회전", 130, "B"),
        ("forward_offset", "전방오프셋", 130, "B"),
        ("upward_offset", "상단오프셋", 130, "B"),
        ("target_error_message", "오류메시지TBL", 130, "H"),
        ("icon", "아이콘ID", 130, "H"),
    ]

    UPGRADES_DAT_LAYOUT = [
        ("mineral_cost_base", "기본미네랄비용", 61, "H"),
        ("mineral_cost_factor", "단계당추가미네랄", 61, "H"),
        ("vespene_cost_base", "기본가스비용", 61, "H"),
        ("vespene_cost_factor", "단계당추가가스", 61, "H"),
        ("research_time_base", "기본연구시간", 61, "H"),
        ("research_time_factor", "단계당추가시간", 61, "H"),
        ("unknown", "요구사항인덱스", 61, "H"),
        ("icon", "아이콘ID", 61, "H"),
        ("label", "업그레이드이름TBL", 61, "H"),
        ("race", "종족", 61, "B"),
        ("max_repeats", "최대연구단계", 61, "B"),
        ("broodwar_flag", "브루드워전용", 61, "B"),
    ]

    TECHDATA_DAT_LAYOUT = [
        ("mineral_cost", "미네랄비용", 44, "H"),
        ("vespene_cost", "가스비용", 44, "H"),
        ("research_time", "연구시간", 44, "H"),
        ("energy_required", "소모에너지", 44, "H"),
        ("unknown1", "연구요구사항", 44, "H"),
        ("unknown2", "사용요구사항", 44, "H"),
        ("icon", "아이콘ID", 44, "H"),
        ("label", "기술이름TBL", 44, "H"),
        ("race", "종족", 44, "B"),
        ("unused", "미사용플래그", 44, "B"),
        ("broodwar_flag", "브루드워전용", 44, "B"),
    ]

    FLINGY_DAT_LAYOUT = [
        ("sprite", "스프라이트ID", 209, "H"),
        ("top_speed", "최고이동속도", 209, "I"),
        ("acceleration", "가속도", 209, "H"),
        ("halt_distance", "정지제동거리", 209, "I"),
        ("turn_radius", "선회반경", 209, "B"),
        ("unused", "미사용", 209, "B"),
        ("move_control", "이동제어방식", 209, "B"),
    ]

    SPRITES_DAT_LAYOUT = [
        ("image", "이미지ID", 517, "H"),
        ("health_bar", "체력바크기", 387, "B"),
        ("unknown", "미사용플래그", 517, "B"),
        ("is_visible", "가시성여부", 517, "B"),
        ("selection_circle_image", "선택원이미지", 387, "B"),
        ("selection_circle_offset", "선택원Y오프셋", 387, "B"),
    ]

    IMAGES_DAT_LAYOUT = [
        ("grp_file", "GRP파일TBL인덱스", 999, "I"),
        ("gfx_turns", "회전프레임지원", 999, "B"),
        ("clickable", "클릭가능여부", 999, "B"),
        ("use_full_iscript", "전체Iscript사용", 999, "B"),
        ("draw_if_cloaked", "은폐시렌더링", 999, "B"),
        ("draw_function", "그리기함수", 999, "B"),
        ("remapping", "팔레트재매핑", 999, "B"),
        ("iscript_id", "Iscript애니메이션ID", 999, "I"),
        ("shield_overlay", "보호막오버레이TBL", 999, "I"),
        ("attack_overlay", "공격오버레이TBL", 999, "I"),
        ("damage_overlay", "피해오버레이TBL", 999, "I"),
        ("special_overlay", "특수오버레이TBL", 999, "I"),
        ("landing_dust_overlay", "착지먼지오버레이TBL", 999, "I"),
        ("lift_off_dust_overlay", "이륙먼지오버레이TBL", 999, "I"),
    ]

    SFXDATA_DAT_LAYOUT = [
        ("sound_file", "음성파일TBL인덱스", 1144, "I"),
        ("unknown1", "우선순위", 1144, "B"),
        ("flags", "재생플래그", 1144, "B"),
        ("race", "종족", 1144, "H"),
        ("volume", "볼륨", 1144, "B"),
    ]

    PORTDATA_DAT_LAYOUT = [
        ("portrait_file", "초상화SMK파일TBL", 220, "I"),
        ("smk_change", "표정변화빈도", 220, "B"),
        ("unknown", "미사용", 220, "B"),
    ]

    ORDERS_DAT_LAYOUT = [
        ("label", "명령이름TBL", 189, "H"),
        ("use_weapon_targeting", "무기사거리사용", 189, "B"),
        ("secondary_order", "보조명령여부", 189, "B"),
        ("non_subunit", "하위유닛제외", 189, "B"),
        ("sublabel", "하위라벨", 189, "B"),
        ("interrupt", "중단가능여부", 189, "B"),
        ("unknown1", "플래그1", 189, "B"),
        ("queueable", "예약가능여부", 189, "B"),
        ("unknown2", "플래그2", 189, "B"),
        ("unknown3", "플래그3", 189, "B"),
        ("unknown4", "플래그4", 189, "B"),
        ("unknown5", "플래그5", 189, "B"),
        ("targeting", "타겟팅유형", 189, "B"),
        ("energy", "소모기술ID", 189, "B"),
        ("animation", "실행애니메이션", 189, "B"),
        ("highlight", "버튼하이라이트", 189, "H"),
        ("unknown6", "플래그6", 189, "H"),
        ("obscured_order", "전장의안개명령", 189, "B"),
    ]
""")

FILES["editor/core/dat_parser.py"] = textwrap.dedent("""\
    import struct
    from typing import Dict, List, Tuple
    from .dat_definitions import (
        UNITS_DAT_LAYOUT,
        WEAPONS_DAT_LAYOUT,
        UPGRADES_DAT_LAYOUT,
        TECHDATA_DAT_LAYOUT,
        FLINGY_DAT_LAYOUT,
        SPRITES_DAT_LAYOUT,
        IMAGES_DAT_LAYOUT,
        SFXDATA_DAT_LAYOUT,
        PORTDATA_DAT_LAYOUT,
        ORDERS_DAT_LAYOUT,
    )

    FORMAT_SIZES = {"B": 1, "H": 2, "I": 4}


    class BinaryDatHandler:
        def __init__(self, layout: List[Tuple[str, str, int, str]]):
            self.layout = layout
            self.expected_size = sum(count * FORMAT_SIZES[fmt] for _, _, count, fmt in layout)

        def create_blank(self) -> Dict[str, List[int]]:
            return {key: [0] * count for key, _, count, _ in self.layout}

        def parse(self, raw_bytes: bytes) -> Dict[str, List[int]]:
            if len(raw_bytes) != self.expected_size:
                raise ValueError(f"바이너리 크기 불일치: 예상 {self.expected_size}B, 실제 {len(raw_bytes)}B")
            result: Dict[str, List[int]] = {}
            offset = 0
            for key, _, count, fmt in self.layout:
                byte_len = count * FORMAT_SIZES[fmt]
                values = list(struct.unpack_from(f"<{count}{fmt}", raw_bytes, offset))
                result[key] = values
                offset += byte_len
            return result

        def serialize(self, data: Dict[str, List[int]]) -> bytes:
            chunks: List[bytes] = []
            for key, _, count, fmt in self.layout:
                values = data.get(key, [0] * count)
                if len(values) != count:
                    raise ValueError(f"필드 '{key}' 길이 불일치: 예상 {count}, 실제 {len(values)}")
                max_val = (1 << (8 * FORMAT_SIZES[fmt])) - 1
                clamped = [max(0, min(max_val, int(v))) for v in values]
                chunks.append(struct.pack(f"<{count}{fmt}", *clamped))
            return b"".join(chunks)


    class TblHandler:
        @staticmethod
        def parse(raw_bytes: bytes) -> List[str]:
            if len(raw_bytes) < 2:
                return []
            count = struct.unpack_from("<H", raw_bytes, 0)[0]
            offsets = struct.unpack_from(f"<{count}H", raw_bytes, 2)
            strings: List[str] = []
            for i in range(count):
                start = offsets[i]
                end = raw_bytes.find(b"\\x00", start)
                if end == -1:
                    end = len(raw_bytes)
                raw_str = raw_bytes[start:end]
                try:
                    decoded = raw_str.decode("cp949")
                except UnicodeDecodeError:
                    decoded = raw_str.decode("latin1")
                strings.append(decoded)
            return strings

        @staticmethod
        def serialize(strings: List[str]) -> bytes:
            count = len(strings)
            header_size = 2 + count * 2
            encoded_list: List[bytes] = []
            offsets: List[int] = []
            cur_offset = header_size
            for s in strings:
                offsets.append(cur_offset)
                try:
                    b = s.encode("cp949") + b"\\x00"
                except UnicodeEncodeError:
                    b = s.encode("utf-8", errors="replace") + b"\\x00"
                encoded_list.append(b)
                cur_offset += len(b)
            header = struct.pack("<H", count) + struct.pack(f"<{count}H", *offsets)
            return header + b"".join(encoded_list)


    UNITS_PARSER = BinaryDatHandler(UNITS_DAT_LAYOUT)
    WEAPONS_PARSER = BinaryDatHandler(WEAPONS_DAT_LAYOUT)
    UPGRADES_PARSER = BinaryDatHandler(UPGRADES_DAT_LAYOUT)
    TECHDATA_PARSER = BinaryDatHandler(TECHDATA_DAT_LAYOUT)
    FLINGY_PARSER = BinaryDatHandler(FLINGY_DAT_LAYOUT)
    SPRITES_PARSER = BinaryDatHandler(SPRITES_DAT_LAYOUT)
    IMAGES_PARSER = BinaryDatHandler(IMAGES_DAT_LAYOUT)
    SFXDATA_PARSER = BinaryDatHandler(SFXDATA_DAT_LAYOUT)
    PORTDATA_PARSER = BinaryDatHandler(PORTDATA_DAT_LAYOUT)
    ORDERS_PARSER = BinaryDatHandler(ORDERS_DAT_LAYOUT)

    ALL_DAT_PARSERS = {
        "units.dat": (UNITS_PARSER, "units_data"),
        "weapons.dat": (WEAPONS_PARSER, "weapons_data"),
        "upgrades.dat": (UPGRADES_PARSER, "upgrades_data"),
        "techdata.dat": (TECHDATA_PARSER, "techdata_data"),
        "flingy.dat": (FLINGY_PARSER, "flingy_data"),
        "sprites.dat": (SPRITES_PARSER, "sprites_data"),
        "images.dat": (IMAGES_PARSER, "images_data"),
        "sfxdata.dat": (SFXDATA_PARSER, "sfxdata_data"),
        "portdata.dat": (PORTDATA_PARSER, "portdata_data"),
        "orders.dat": (ORDERS_PARSER, "orders_data"),
    }
""")

FILES["editor/core/mpq_bridge.py"] = textwrap.dedent("""\
    import os
    import ctypes
    from typing import List, Optional

    TARGET_ARCHIVE_FILES = [
        "arr\\\\units.dat",
        "arr\\\\weapons.dat",
        "arr\\\\upgrades.dat",
        "arr\\\\techdata.dat",
        "arr\\\\flingy.dat",
        "arr\\\\sprites.dat",
        "arr\\\\images.dat",
        "arr\\\\sfxdata.dat",
        "arr\\\\portdata.dat",
        "arr\\\\orders.dat",
        "rez\\\\stat_txt.tbl",
    ]


    class MpqBridge:
        def __init__(self, search_dir: str = "."):
            self.storm_dll = self._load_stormlib(search_dir)

        def _load_stormlib(self, search_dir: str) -> Optional[ctypes.WinDLL]:
            if os.name != "nt":
                return None
            for dll_name in ("StormLib.dll", "StormLib32.dll"):
                candidate = os.path.join(search_dir, dll_name)
                if os.path.isfile(candidate):
                    try:
                        return ctypes.WinDLL(candidate)
                    except OSError:
                        pass
            return None

        def extract_from_game_folder(self, game_dir: str, out_dir: str) -> List[str]:
            extracted: List[str] = []
            os.makedirs(os.path.join(out_dir, "arr"), exist_ok=True)
            os.makedirs(os.path.join(out_dir, "rez"), exist_ok=True)

            for rel in TARGET_ARCHIVE_FILES:
                norm_rel = rel.replace("\\\\", os.sep)
                src = os.path.join(game_dir, norm_rel)
                if os.path.isfile(src):
                    dst = os.path.join(out_dir, norm_rel)
                    with open(src, "rb") as f_in, open(dst, "wb") as f_out:
                        f_out.write(f_in.read())
                    extracted.append(norm_rel)

            if self.storm_dll is not None:
                for mpq_name in ("StarDat.mpq", "BrooDat.mpq", "Patch_rt.mpq"):
                    mpq_path = os.path.join(game_dir, mpq_name)
                    if not os.path.isfile(mpq_path):
                        continue
                    h_mpq = ctypes.c_void_p()
                    if self.storm_dll.SFileOpenArchive(mpq_path.encode("mbcs"), 0, 0x00000100, ctypes.byref(h_mpq)):
                        for rel in TARGET_ARCHIVE_FILES:
                            norm_rel = rel.replace("\\\\", os.sep)
                            dst = os.path.join(out_dir, norm_rel)
                            if self.storm_dll.SFileExtractFile(h_mpq, rel.encode("ascii"), dst.encode("mbcs"), 0):
                                if norm_rel not in extracted:
                                    extracted.append(norm_rel)
                        self.storm_dll.SFileCloseArchive(h_mpq)

            return extracted

        def pack_mod_mpq(self, build_dir: str, output_mpq: str) -> bool:
            if self.storm_dll is None:
                return False
            if os.path.exists(output_mpq):
                os.remove(output_mpq)
            h_mpq = ctypes.c_void_p()
            if not self.storm_dll.SFileCreateArchive(output_mpq.encode("mbcs"), 0x00000002, 256, ctypes.byref(h_mpq)):
                return False
            for root, _, files in os.walk(build_dir):
                for fname in files:
                    full_path = os.path.join(root, fname)
                    rel_path = os.path.relpath(full_path, build_dir).replace("/", "\\\\")
                    if rel_path.endswith(".mpq"):
                        continue
                    self.storm_dll.SFileAddFileEx(h_mpq, full_path.encode("mbcs"), rel_path.encode("ascii"), 0x00000200, 0x00000002, 0x00000002)
            self.storm_dll.SFileCloseArchive(h_mpq)
            return True
""")

FILES["editor/core/project_manager.py"] = textwrap.dedent("""\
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
""")

FILES["editor/core/builder.py"] = textwrap.dedent("""\
    import os
    import json
    import zipfile
    from typing import Tuple
    from .project_manager import ModProject
    from .dat_parser import ALL_DAT_PARSERS, TblHandler
    from .mpq_bridge import MpqBridge


    class ModBuilder:
        def __init__(self, project: ModProject):
            self.project = project

        def build(self) -> Tuple[str, str]:
            build_dir = os.path.join(self.project.project_path, "build")
            arr_dir = os.path.join(build_dir, "arr")
            rez_dir = os.path.join(build_dir, "rez")
            os.makedirs(arr_dir, exist_ok=True)
            os.makedirs(rez_dir, exist_ok=True)

            for fname, (parser, attr) in ALL_DAT_PARSERS.items():
                data = getattr(self.project, attr)
                with open(os.path.join(arr_dir, fname), "wb") as f:
                    f.write(parser.serialize(data))

            with open(os.path.join(rez_dir, "stat_txt.tbl"), "wb") as f:
                f.write(TblHandler.serialize(self.project.tbl_strings))

            plugin_cfg = {
                "mod_name": self.project.name,
                "version": self.project.version,
                "engine_extensions": self.project.engine_extensions,
                "extended_units": self.project.extended_units,
                "custom_abilities": self.project.custom_abilities,
                "ai_profiles": self.project.ai_profiles,
            }
            with open(os.path.join(build_dir, "scre_runtime.json"), "w", encoding="utf-8") as f:
                json.dump(plugin_cfg, f, ensure_ascii=False, indent=2)

            mpq_out = os.path.join(build_dir, "SCRE_Mod.mpq")
            MpqBridge(".").pack_mod_mpq(build_dir, mpq_out)

            zip_filename = f"{self.project.name.replace(' ', '_')}_v{self.project.version}.zip"
            zip_path = os.path.join(self.project.project_path, zip_filename)
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, _, files in os.walk(build_dir):
                    for file in files:
                        full_path = os.path.join(root, file)
                        rel_path = os.path.relpath(full_path, build_dir)
                        zf.write(full_path, rel_path)

            return build_dir, zip_path
""")

FILES["engine_plugin/include/bw_1161_offsets.h"] = textwrap.dedent("""\
    #pragma once
    #include <cstdint>

    namespace BW1161 {
        constexpr uintptr_t ADDR_ELAPSED_TIME      = 0x0057F23C;
        constexpr uintptr_t ADDR_IS_INGAME         = 0x006D11EC;
        constexpr uintptr_t ADDR_MINERALS          = 0x0057F0F0;
        constexpr uintptr_t ADDR_GAS               = 0x0057F120;
        constexpr uintptr_t ADDR_SUPPLY_MAX_ZERG   = 0x005821A4;
        constexpr uintptr_t ADDR_SUPPLY_MAX_TERR   = 0x00582234;
        constexpr uintptr_t ADDR_SUPPLY_MAX_PROT   = 0x005822C4;

        constexpr uintptr_t ADDR_FIRST_ACTIVE_UNIT = 0x00628430;
        constexpr uintptr_t ADDR_ORDER_TO_FUNC     = 0x00474D60;
        constexpr size_t    CUNIT_STRUCT_SIZE      = 336;
        constexpr size_t    MAX_ACTIVE_UNITS       = 1700;
        constexpr uintptr_t ADDR_CLIENT_SELECTION  = 0x006284B8;
        constexpr uintptr_t ADDR_LOCAL_PLAYER_ID   = 0x00512684;

        constexpr size_t OFF_CUNIT_NEXT            = 0x04;
        constexpr size_t OFF_CUNIT_POS_X           = 0x28;
        constexpr size_t OFF_CUNIT_POS_Y           = 0x2A;
        constexpr size_t OFF_CUNIT_PLAYER_ID       = 0x4C;
        constexpr size_t OFF_CUNIT_ORDER_ID        = 0x4D;
        constexpr size_t OFF_CUNIT_UNIT_TYPE       = 0x64;
        constexpr size_t OFF_CUNIT_BUILD_QUEUE     = 0x98;
        constexpr size_t OFF_CUNIT_REMAIN_TIME     = 0xAC;
        constexpr size_t OFF_CUNIT_STATUS_FLAGS    = 0xDC;
    }
""")

FILES["engine_plugin/src/dllmain.cpp"] = textwrap.dedent("""\
    #include <windows.h>
    #include <cstdio>
    #include <cstring>
    #include <fstream>
    #include <string>
    #include <vector>
    #include "../include/bw_1161_offsets.h"

    struct EngineConfig {
        int max_supply = 200;
        int max_selection_limit = 12;
        int production_queue_size = 5;
        bool multi_building_production = false;
        bool auto_worker_mine = false;
        bool auto_production = false;
        bool auto_research = false;
        int mineral_gather_amount = 8;
        int gas_gather_amount = 8;
        int global_build_speed_percent = 100;
        int start_minerals = 50;
        int start_gas = 0;
        int ai_aggression = 50;
        bool ai_use_counter_units = true;
    };

    typedef BOOL (WINAPI *SFileOpenFileEx_t)(HANDLE hMpq, const char* szFileName, DWORD dwSearchScope, HANDLE* phFile);
    static SFileOpenFileEx_t g_OrigSFileOpenFileEx = nullptr;
    static EngineConfig g_Config;
    static bool g_Running = true;

    BOOL WINAPI Hook_SFileOpenFileEx(HANDLE hMpq, const char* szFileName, DWORD dwSearchScope, HANDLE* phFile) {
        if (szFileName != nullptr && dwSearchScope != 0xFFFFFFFF) {
            char localPath[MAX_PATH] = { 0 };
            std::snprintf(localPath, sizeof(localPath), "scre_mod\\\\%s", szFileName);
            if (GetFileAttributesA(localPath) != INVALID_FILE_ATTRIBUTES) {
                return g_OrigSFileOpenFileEx(nullptr, localPath, 0xFFFFFFFF, phFile);
            }
        }
        return g_OrigSFileOpenFileEx(hMpq, szFileName, dwSearchScope, phFile);
    }

    void InstallStormIATHook() {
        HMODULE hExe = GetModuleHandleA(nullptr);
        if (!hExe) return;
        auto* dos = reinterpret_cast<IMAGE_DOS_HEADER*>(hExe);
        if (dos->e_magic != IMAGE_DOS_SIGNATURE) return;
        auto* nt = reinterpret_cast<IMAGE_NT_HEADERS*>(reinterpret_cast<uint8_t*>(hExe) + dos->e_lfanew);
        auto& dir = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
        if (!dir.VirtualAddress) return;

        auto* imp = reinterpret_cast<IMAGE_IMPORT_DESCRIPTOR*>(reinterpret_cast<uint8_t*>(hExe) + dir.VirtualAddress);
        for (; imp->Name != 0; ++imp) {
            const char* dllName = reinterpret_cast<const char*>(reinterpret_cast<uint8_t*>(hExe) + imp->Name);
            if (_stricmp(dllName, "storm.dll") != 0) continue;

            auto* ilt = reinterpret_cast<IMAGE_THUNK_DATA*>(reinterpret_cast<uint8_t*>(hExe) + imp->OriginalFirstThunk);
            auto* iat = reinterpret_cast<IMAGE_THUNK_DATA*>(reinterpret_cast<uint8_t*>(hExe) + imp->FirstThunk);
            for (; ilt->u1.AddressOfData != 0; ++ilt, ++iat) {
                if (IMAGE_SNAP_BY_ORDINAL(ilt->u1.Ordinal) && IMAGE_ORDINAL(ilt->u1.Ordinal) == 268) {
                    DWORD oldProtect = 0;
                    if (VirtualProtect(&iat->u1.Function, sizeof(ULONG_PTR), PAGE_READWRITE, &oldProtect)) {
                        g_OrigSFileOpenFileEx = reinterpret_cast<SFileOpenFileEx_t>(iat->u1.Function);
                        iat->u1.Function = reinterpret_cast<ULONG_PTR>(&Hook_SFileOpenFileEx);
                        VirtualProtect(&iat->u1.Function, sizeof(ULONG_PTR), oldProtect, &oldProtect);
                    }
                    return;
                }
            }
        }
    }

    void LoadRuntimeConfig() {
        std::ifstream file("scre_runtime.json");
        if (!file.is_open()) return;

        std::string content((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
        auto extractInt = [&](const std::string& key, int defVal) -> int {
            size_t pos = content.find("\\"" + key + "\\"");
            if (pos == std::string::npos) return defVal;
            size_t colon = content.find(":", pos);
            if (colon == std::string::npos) return defVal;
            return std::atoi(content.c_str() + colon + 1);
        };
        auto extractBool = [&](const std::string& key, bool defVal) -> bool {
            size_t pos = content.find("\\"" + key + "\\"");
            if (pos == std::string::npos) return defVal;
            size_t colon = content.find(":", pos);
            if (colon == std::string::npos) return defVal;
            size_t comma = content.find(",", colon);
            size_t brace = content.find("}", colon);
            size_t endPos = (comma < brace) ? comma : brace;
            return content.find("true", colon) < endPos;
        };

        g_Config.max_supply = extractInt("max_supply", 200);
        g_Config.max_selection_limit = extractInt("max_selection_limit", 12);
        g_Config.production_queue_size = extractInt("production_queue_size", 5);
        g_Config.multi_building_production = extractBool("multi_building_production", false);
        g_Config.auto_worker_mine = extractBool("auto_worker_mine", false);
        g_Config.auto_production = extractBool("auto_production", false);
        g_Config.auto_research = extractBool("auto_research", false);
        g_Config.mineral_gather_amount = extractInt("mineral_gather_amount", 8);
        g_Config.gas_gather_amount = extractInt("gas_gather_amount", 8);
        g_Config.global_build_speed_percent = extractInt("global_build_speed_percent", 100);
        g_Config.start_minerals = extractInt("start_minerals", 50);
        g_Config.start_gas = extractInt("start_gas", 0);
        g_Config.ai_aggression = extractInt("aggression", 50);
        g_Config.ai_use_counter_units = extractBool("use_counter_units", true);
    }

    void ApplyEnginePatches() {
        const uintptr_t supplyArrays[3] = {
            BW1161::ADDR_SUPPLY_MAX_ZERG,
            BW1161::ADDR_SUPPLY_MAX_TERR,
            BW1161::ADDR_SUPPLY_MAX_PROT
        };
        uint32_t targetCap = static_cast<uint32_t>(g_Config.max_supply * 2);
        for (uintptr_t addr : supplyArrays) {
            DWORD oldProtect = 0;
            uint32_t* arr = reinterpret_cast<uint32_t*>(addr);
            if (VirtualProtect(arr, sizeof(uint32_t) * 12, PAGE_EXECUTE_READWRITE, &oldProtect)) {
                for (int p = 0; p < 12; ++p) {
                    arr[p] = targetCap;
                }
                VirtualProtect(arr, sizeof(uint32_t) * 12, oldProtect, &oldProtect);
            }
        }
    }

    void SafeIssueOrder(uintptr_t unitPtr, uint8_t orderId, uintptr_t targetPtr) {
        typedef void (__thiscall *OrderTo_t)(void* thisUnit, uint8_t order, void* target);
        OrderTo_t fnOrderTo = reinterpret_cast<OrderTo_t>(BW1161::ADDR_ORDER_TO_FUNC);
        __try {
            fnOrderTo(reinterpret_cast<void*>(unitPtr), orderId, reinterpret_cast<void*>(targetPtr));
        } __except (EXCEPTION_EXECUTE_HANDLER) {
        }
    }

    struct MineralNode {
        uintptr_t ptr;
        int x;
        int y;
    };

    void ProcessActiveUnitsTick() {
        uintptr_t head = *reinterpret_cast<uintptr_t*>(BW1161::ADDR_FIRST_ACTIVE_UNIT);
        std::vector<MineralNode> minerals;
        if (g_Config.auto_worker_mine) {
            uintptr_t scan = head;
            int count = 0;
            while (scan != 0 && count < 1700) {
                uint8_t* raw = reinterpret_cast<uint8_t*>(scan);
                uint16_t uType = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_UNIT_TYPE);
                if (uType == 176 || uType == 177 || uType == 178) {
                    int x = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_X);
                    int y = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_Y);
                    minerals.push_back({ scan, x, y });
                }
                scan = *reinterpret_cast<uintptr_t*>(raw + BW1161::OFF_CUNIT_NEXT);
                ++count;
            }
        }

        uintptr_t unitPtr = head;
        int safetyCounter = 0;
        while (unitPtr != 0 && safetyCounter < 1700) {
            uint8_t* raw = reinterpret_cast<uint8_t*>(unitPtr);
            uint16_t* remainTime = reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_REMAIN_TIME);

            if (g_Config.global_build_speed_percent > 100 && *remainTime > 2) {
                uint16_t accel = static_cast<uint16_t>((g_Config.global_build_speed_percent - 100) / 50);
                if (*remainTime > accel) {
                    *remainTime -= accel;
                }
            }

            if (g_Config.auto_worker_mine && !minerals.empty()) {
                uint16_t uType = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_UNIT_TYPE);
                uint8_t playerId = *(raw + BW1161::OFF_CUNIT_PLAYER_ID);
                uint8_t orderId = *(raw + BW1161::OFF_CUNIT_ORDER_ID);
                uint32_t status = *reinterpret_cast<uint32_t*>(raw + BW1161::OFF_CUNIT_STATUS_FLAGS);
                bool isWorker = (uType == 7 || uType == 41 || uType == 64);
                bool isIdle = (orderId == 3 || orderId == 10);
                if (isWorker && playerId < 8 && (status & 0x01) != 0 && isIdle) {
                    int wx = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_X);
                    int wy = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_Y);
                    uintptr_t bestMin = 0;
                    int bestDistSq = 320 * 320;
                    for (const auto& m : minerals) {
                        int dx = m.x - wx;
                        int dy = m.y - wy;
                        int dSq = dx * dx + dy * dy;
                        if (dSq < bestDistSq) {
                            bestDistSq = dSq;
                            bestMin = m.ptr;
                        }
                    }
                    if (bestMin != 0) {
                        SafeIssueOrder(unitPtr, 81, bestMin);
                    }
                }
            }

            unitPtr = *reinterpret_cast<uintptr_t*>(raw + BW1161::OFF_CUNIT_NEXT);
            ++safetyCounter;
        }
    }

    DWORD WINAPI EngineHookThread(LPVOID) {
        LoadRuntimeConfig();
        ApplyEnginePatches();

        bool gameInitialized = false;
        uint32_t lastElapsed = 0;

        while (g_Running) {
            uint8_t isInGame = *reinterpret_cast<uint8_t*>(BW1161::ADDR_IS_INGAME);
            if (isInGame == 1) {
                if (!gameInitialized) {
                    gameInitialized = true;
                    uint32_t* minerals = reinterpret_cast<uint32_t*>(BW1161::ADDR_MINERALS);
                    uint32_t* gas = reinterpret_cast<uint32_t*>(BW1161::ADDR_GAS);
                    for (int p = 0; p < 8; ++p) {
                        minerals[p] = static_cast<uint32_t>(g_Config.start_minerals);
                        gas[p] = static_cast<uint32_t>(g_Config.start_gas);
                    }
                }
                ApplyEnginePatches();
                uint32_t curElapsed = *reinterpret_cast<uint32_t*>(BW1161::ADDR_ELAPSED_TIME);
                if (curElapsed != lastElapsed) {
                    lastElapsed = curElapsed;
                    ProcessActiveUnitsTick();
                }
            } else {
                gameInitialized = false;
            }
            Sleep(30);
        }
        return 0;
    }

    BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID) {
        if (ul_reason_for_call == DLL_PROCESS_ATTACH) {
            DisableThreadLibraryCalls(hModule);
            InstallStormIATHook();
            CreateThread(nullptr, 0, EngineHookThread, nullptr, 0, nullptr);
        } else if (ul_reason_for_call == DLL_PROCESS_DETACH) {
            g_Running = false;
        }
        return TRUE;
    }
""")

FILES["engine_plugin/src/launcher.cpp"] = textwrap.dedent("""\
    #include <windows.h>
    #include <cstdio>

    int main() {
        STARTUPINFOA si = { sizeof(si) };
        PROCESS_INFORMATION pi = { 0 };

        if (!CreateProcessA(
            "StarCraft.exe",
            nullptr,
            nullptr,
            nullptr,
            FALSE,
            CREATE_SUSPENDED,
            nullptr,
            nullptr,
            &si,
            &pi)) {
            MessageBoxA(nullptr,
                "StarCraft.exe를 찾을 수 없습니다.\\nSCRE_Launcher.exe와 SCRE_Engine.dll을 스타크래프트 1.16.1 폴더에 넣어주세요.",
                "StarCraft Revolution Launcher", MB_ICONERROR);
            return 1;
        }

        const char* dllPath = "SCRE_Engine.dll";
        LPVOID remoteMem = VirtualAllocEx(pi.hProcess, nullptr, strlen(dllPath) + 1, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        if (remoteMem) {
            WriteProcessMemory(pi.hProcess, remoteMem, dllPath, strlen(dllPath) + 1, nullptr);
            HMODULE hKernel32 = GetModuleHandleA("kernel32.dll");
            LPTHREAD_START_ROUTINE loadLib = reinterpret_cast<LPTHREAD_START_ROUTINE>(GetProcAddress(hKernel32, "LoadLibraryA"));
            HANDLE hThread = CreateRemoteThread(pi.hProcess, nullptr, 0, loadLib, remoteMem, 0, nullptr);
            if (hThread) {
                WaitForSingleObject(hThread, INFINITE);
                CloseHandle(hThread);
            }
            VirtualFreeEx(pi.hProcess, remoteMem, 0, MEM_RELEASE);
        }

        ResumeThread(pi.hThread);
        CloseHandle(pi.hThread);
        CloseHandle(pi.hProcess);
        return 0;
    }
""")

FILES["editor/ui/main_window.py"] = textwrap.dedent("""\
    import os
    import sys
    import json
    import copy
    import shutil
    import subprocess
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
    from editor.core.project_manager import ModProject
    from editor.core.builder import ModBuilder


    class StarCraftRevolutionEditorApp:
        def __init__(self, root: tk.Tk):
            self.root = root
            self.root.title("StarCraft Revolution Editor (SCRE) - 브루드워 1.16.1 통합 모드 제작 도구")
            self.root.geometry("1260x800")

            self.project = ModProject()
            self.baseline_snapshot = copy.deepcopy(self.project.units_data)
            self.undo_stack = []
            self.redo_stack = []
            self.selected_unit_id = 0
            self.selected_weapon_id = 0
            self.clipboard_unit = None

            self._build_menu()
            self._build_toolbar()
            self._build_main_notebook()
            self._refresh_unit_list()
            self._load_unit_to_form(0)
            self._refresh_weapon_list()
            self._load_weapon_to_form(0)

        def _push_undo(self):
            state = {
                "units": copy.deepcopy(self.project.units_data),
                "weapons": copy.deepcopy(self.project.weapons_data),
                "upgrades": copy.deepcopy(self.project.upgrades_data),
                "techdata": copy.deepcopy(self.project.techdata_data),
                "tbl": copy.deepcopy(self.project.tbl_strings),
                "ext": copy.deepcopy(self.project.engine_extensions),
                "ai": copy.deepcopy(self.project.ai_profiles),
            }
            self.undo_stack.append(state)
            if len(self.undo_stack) > 40:
                self.undo_stack.pop(0)
            self.redo_stack.clear()

        def undo(self):
            if not self.undo_stack:
                self.status_var.set("실행 취소할 내역이 없습니다.")
                return
            cur = {
                "units": copy.deepcopy(self.project.units_data),
                "weapons": copy.deepcopy(self.project.weapons_data),
                "upgrades": copy.deepcopy(self.project.upgrades_data),
                "techdata": copy.deepcopy(self.project.techdata_data),
                "tbl": copy.deepcopy(self.project.tbl_strings),
                "ext": copy.deepcopy(self.project.engine_extensions),
                "ai": copy.deepcopy(self.project.ai_profiles),
            }
            self.redo_stack.append(cur)
            prev = self.undo_stack.pop()
            self.project.units_data = prev["units"]
            self.project.weapons_data = prev["weapons"]
            self.project.upgrades_data = prev["upgrades"]
            self.project.techdata_data = prev["techdata"]
            self.project.tbl_strings = prev["tbl"]
            self.project.engine_extensions = prev["ext"]
            self.project.ai_profiles = prev["ai"]
            self._refresh_unit_list()
            self._load_unit_to_form(self.selected_unit_id)
            self.status_var.set("실행 취소 완료")

        def redo(self):
            if not self.redo_stack:
                self.status_var.set("다시 실행할 내역이 없습니다.")
                return
            nxt = self.redo_stack.pop()
            self.project.units_data = nxt["units"]
            self.project.weapons_data = nxt["weapons"]
            self.project.upgrades_data = nxt["upgrades"]
            self.project.techdata_data = nxt["techdata"]
            self.project.tbl_strings = nxt["tbl"]
            self.project.engine_extensions = nxt["ext"]
            self.project.ai_profiles = nxt["ai"]
            self._refresh_unit_list()
            self._load_unit_to_form(self.selected_unit_id)
            self.status_var.set("다시 실행 완료")

        def _build_menu(self):
            menubar = tk.Menu(self.root)
            file_menu = tk.Menu(menubar, tearoff=0)
            file_menu.add_command(label="신규 모드 프로젝트", command=self._new_project)
            file_menu.add_command(label="프로젝트 열기 (.scre.json)", command=self._open_project)
            file_menu.add_command(label="프로젝트 복제 저장", command=self._clone_project)
            file_menu.add_command(label="프로젝트 저장 (자동 백업)", command=self._save_project)
            file_menu.add_separator()
            file_menu.add_command(label="원본 스타크래프트 폴더에서 데이터 추출", command=self._import_base_game)
            file_menu.add_separator()
            file_menu.add_command(label="원클릭 모드 빌드 & ZIP 배포", command=self._build_mod)
            menubar.add_cascade(label="프로젝트 관리", menu=file_menu)

            edit_menu = tk.Menu(menubar, tearoff=0)
            edit_menu.add_command(label="실행 취소 (Undo)", command=self.undo)
            edit_menu.add_command(label="다시 실행 (Redo)", command=self.redo)
            edit_menu.add_separator()
            edit_menu.add_command(label="선택 유닛 설정 복사", command=self._copy_unit)
            edit_menu.add_command(label="선택 유닛에 붙여넣기", command=self._paste_unit)
            edit_menu.add_command(label="수정 전후 데이터 비교", command=self._show_diff_dialog)
            menubar.add_cascade(label="편집 / 비교", menu=edit_menu)

            self.root.config(menu=menubar)

        def _build_toolbar(self):
            bar = ttk.Frame(self.root, padding=(8, 6))
            bar.pack(fill=tk.X)

            ttk.Button(bar, text="저장", command=self._save_project).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="원본 추출", command=self._import_base_game).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="실행취소", command=self.undo).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="다시실행", command=self.redo).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="수정 전후 비교", command=self._show_diff_dialog).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="데이터 무결성 검사", command=self._validate_project).pack(side=tk.LEFT, padx=2)
            ttk.Button(bar, text="스타크래프트 바로 실행", command=self._deploy_and_launch_game).pack(side=tk.RIGHT, padx=4)
            ttk.Button(bar, text="원클릭 모드 빌드 (ZIP)", command=self._build_mod).pack(side=tk.RIGHT, padx=4)

            self.status_var = tk.StringVar(value=f"현재 프로젝트: {self.project.name} (대상: StarCraft 1.16.1)")
            ttk.Label(bar, textvariable=self.status_var, foreground="#0055aa").pack(side=tk.LEFT, padx=16)

        def _build_main_notebook(self):
            self.notebook = ttk.Notebook(self.root)
            self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

            self.tab_units = ttk.Frame(self.notebook, padding=8)
            self.tab_weapons = ttk.Frame(self.notebook, padding=8)
            self.tab_tech = ttk.Frame(self.notebook, padding=8)
            self.tab_ai = ttk.Frame(self.notebook, padding=8)
            self.tab_engine = ttk.Frame(self.notebook, padding=8)
            self.tab_resources = ttk.Frame(self.notebook, padding=8)

            self.notebook.add(self.tab_units, text="1. 유닛 및 건물 에디터")
            self.notebook.add(self.tab_weapons, text="2. 무기 및 공격 에디터")
            self.notebook.add(self.tab_tech, text="3. 기술 및 업그레이드")
            self.notebook.add(self.tab_ai, text="4. 고급 컴퓨터 AI 에디터")
            self.notebook.add(self.tab_engine, text="5. 편의성 및 엔진 확장")
            self.notebook.add(self.tab_resources, text="6. 리소스 · 슬롯 확장 · 특수능력")

            self._init_units_tab()
            self._init_weapons_tab()
            self._init_tech_tab()
            self._init_ai_tab()
            self._init_engine_tab()
            self._init_resources_tab()

        def _init_units_tab(self):
            paned = ttk.PanedWindow(self.tab_units, orient=tk.HORIZONTAL)
            paned.pack(fill=tk.BOTH, expand=True)

            left = ttk.Frame(paned, width=320)
            paned.add(left, weight=1)

            search_frame = ttk.Frame(left)
            search_frame.pack(fill=tk.X, pady=(0, 4))
            ttk.Label(search_frame, text="검색:").pack(side=tk.LEFT)
            self.unit_search_var = tk.StringVar()
            self.unit_search_var.trace_add("write", lambda *_: self._refresh_unit_list())
            ttk.Entry(search_frame, textvariable=self.unit_search_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

            self.unit_listbox = tk.Listbox(left, exportselection=False)
            self.unit_listbox.pack(fill=tk.BOTH, expand=True)
            self.unit_listbox.bind("<<ListboxSelect>>", self._on_unit_select)

            btn_row = ttk.Frame(left)
            btn_row.pack(fill=tk.X, pady=4)
            ttk.Button(btn_row, text="복사", command=self._copy_unit).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
            ttk.Button(btn_row, text="붙여넣기", command=self._paste_unit).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)
            ttk.Button(btn_row, text="전체체력 +20%", command=self._batch_boost_hp).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=1)

            right = ttk.LabelFrame(paned, text="유닛 / 건물 상세 능력치 편집", padding=12)
            paned.add(right, weight=3)

            self.unit_vars = {
                "name": tk.StringVar(),
                "hp": tk.IntVar(),
                "shield_enable": tk.IntVar(),
                "shield": tk.IntVar(),
                "armor": tk.IntVar(),
                "mineral": tk.IntVar(),
                "gas": tk.IntVar(),
                "build_time": tk.IntVar(),
                "supply_req": tk.IntVar(),
                "supply_prov": tk.IntVar(),
                "ground_wpn": tk.IntVar(),
                "air_wpn": tk.IntVar(),
                "sight": tk.IntVar(),
                "unit_size": tk.IntVar(),
            }

            fields = [
                ("유닛 이름 (TBL)", "name"),
                ("최대 체력 (HP)", "hp"),
                ("보호막 활성화 (0/1)", "shield_enable"),
                ("최대 보호막", "shield"),
                ("기본 방어력", "armor"),
                ("미네랄 비용", "mineral"),
                ("베스핀 가스 비용", "gas"),
                ("생산 시간 (프레임, 24=1초)", "build_time"),
                ("요구 인구수 (x2 단위)", "supply_req"),
                ("제공 인구수 (x2 단위)", "supply_prov"),
                ("지상 무기 ID (0~129, 130=없음)", "ground_wpn"),
                ("공중 무기 ID (0~129, 130=없음)", "air_wpn"),
                ("시야 범위", "sight"),
                ("유닛 크기 (1소형/2중형/3대형)", "unit_size"),
            ]

            for idx, (label_text, key) in enumerate(fields):
                r, c = divmod(idx, 2)
                ttk.Label(right, text=label_text).grid(row=r, column=c * 2, sticky=tk.W, padx=6, pady=6)
                ttk.Entry(right, textvariable=self.unit_vars[key], width=24).grid(row=r, column=c * 2 + 1, sticky=tk.W, padx=6, pady=6)

            ttk.Button(right, text="현재 유닛 변경사항 적용", command=self._apply_unit_form).grid(
                row=8, column=0, columnspan=4, pady=16, sticky=tk.EW
            )

        def _refresh_unit_list(self):
            kw = self.unit_search_var.get().strip().lower() if hasattr(self, "unit_search_var") else ""
            self.unit_listbox.delete(0, tk.END)
            for uid in range(228):
                str_idx = self.project.units_data["unit_map_string"][uid]
                name = self.project.tbl_strings[str_idx] if 0 <= str_idx < len(self.project.tbl_strings) else f"Unit #{uid}"
                label = f"[{uid:03d}] {name}"
                if not kw or kw in label.lower():
                    self.unit_listbox.insert(tk.END, label)

        def _on_unit_select(self, _event):
            sel = self.unit_listbox.curselection()
            if not sel:
                return
            text = self.unit_listbox.get(sel[0])
            uid = int(text[1:4])
            self._load_unit_to_form(uid)

        def _load_unit_to_form(self, uid: int):
            self.selected_unit_id = uid
            u = self.project.units_data
            str_idx = u["unit_map_string"][uid]
            name = self.project.tbl_strings[str_idx] if 0 <= str_idx < len(self.project.tbl_strings) else f"Unit #{uid}"
            self.unit_vars["name"].set(name)
            self.unit_vars["hp"].set(u["hit_points"][uid] // 256)
            self.unit_vars["shield_enable"].set(u["shield_enable"][uid])
            self.unit_vars["shield"].set(u["shield_amount"][uid])
            self.unit_vars["armor"].set(u["armor"][uid])
            self.unit_vars["mineral"].set(u["mineral_cost"][uid])
            self.unit_vars["gas"].set(u["vespene_cost"][uid])
            self.unit_vars["build_time"].set(u["build_time"][uid])
            self.unit_vars["supply_req"].set(u["supply_required"][uid])
            self.unit_vars["supply_prov"].set(u["supply_provided"][uid])
            self.unit_vars["ground_wpn"].set(u["ground_weapon"][uid])
            self.unit_vars["air_wpn"].set(u["air_weapon"][uid])
            self.unit_vars["sight"].set(u["sight_range"][uid])
            self.unit_vars["unit_size"].set(u["unit_size"][uid])

        def _apply_unit_form(self):
            self._push_undo()
            uid = self.selected_unit_id
            u = self.project.units_data
            str_idx = u["unit_map_string"][uid]
            if 0 <= str_idx < len(self.project.tbl_strings):
                self.project.tbl_strings[str_idx] = self.unit_vars["name"].get()
            u["hit_points"][uid] = max(1, self.unit_vars["hp"].get()) * 256
            u["shield_enable"][uid] = self.unit_vars["shield_enable"].get()
            u["shield_amount"][uid] = self.unit_vars["shield"].get()
            u["armor"][uid] = self.unit_vars["armor"].get()
            u["mineral_cost"][uid] = self.unit_vars["mineral"].get()
            u["vespene_cost"][uid] = self.unit_vars["gas"].get()
            u["build_time"][uid] = self.unit_vars["build_time"].get()
            u["supply_required"][uid] = self.unit_vars["supply_req"].get()
            u["supply_provided"][uid] = self.unit_vars["supply_prov"].get()
            u["ground_weapon"][uid] = self.unit_vars["ground_wpn"].get()
            u["air_weapon"][uid] = self.unit_vars["air_wpn"].get()
            u["sight_range"][uid] = self.unit_vars["sight"].get()
            u["unit_size"][uid] = self.unit_vars["unit_size"].get()
            self._refresh_unit_list()
            self.status_var.set(f"유닛 ID {uid} 능력치가 저장되었습니다.")

        def _copy_unit(self):
            uid = self.selected_unit_id
            self.clipboard_unit = {k: v[uid] for k, v in self.project.units_data.items() if len(v) == 228}
            self.status_var.set(f"유닛 ID {uid} 능력치를 클립보드에 복사했습니다.")

        def _paste_unit(self):
            if not self.clipboard_unit:
                return
            self._push_undo()
            uid = self.selected_unit_id
            for k, val in self.clipboard_unit.items():
                if k != "unit_map_string":
                    self.project.units_data[k][uid] = val
            self._load_unit_to_form(uid)
            self.status_var.set(f"유닛 ID {uid}에 능력치를 붙여넣었습니다.")

        def _batch_boost_hp(self):
            self._push_undo()
            for i in range(228):
                self.project.units_data["hit_points"][i] = int(self.project.units_data["hit_points"][i] * 1.2)
            self._load_unit_to_form(self.selected_unit_id)
            self.status_var.set("전체 228개 유닛 체력 +20% 일괄 적용 완료")

        def _init_weapons_tab(self):
            paned = ttk.PanedWindow(self.tab_weapons, orient=tk.HORIZONTAL)
            paned.pack(fill=tk.BOTH, expand=True)

            left = ttk.Frame(paned, width=280)
            paned.add(left, weight=1)
            self.weapon_listbox = tk.Listbox(left, exportselection=False)
            self.weapon_listbox.pack(fill=tk.BOTH, expand=True)
            self.weapon_listbox.bind("<<ListboxSelect>>", self._on_weapon_select)

            right = ttk.LabelFrame(paned, text="무기 및 광역 공격 상세 편집 (130 슬롯)", padding=12)
            paned.add(right, weight=3)

            self.wpn_vars = {
                "damage": tk.IntVar(),
                "bonus": tk.IntVar(),
                "cooldown": tk.IntVar(),
                "min_range": tk.IntVar(),
                "max_range": tk.IntVar(),
                "wpn_type": tk.IntVar(),
                "splash_in": tk.IntVar(),
                "splash_mid": tk.IntVar(),
                "splash_out": tk.IntVar(),
            }
            w_fields = [
                ("기본 공격력", "damage"),
                ("업그레이드당 추가 공격력", "bonus"),
                ("공격 쿨다운 (프레임)", "cooldown"),
                ("최소 사거리 (픽셀)", "min_range"),
                ("최대 사거리 (픽셀, 32=1타일)", "max_range"),
                ("공격 유형 (1폭발/2진동/3일반/4방무)", "wpn_type"),
                ("내부 스플래시 반경", "splash_in"),
                ("중간 스플래시 반경", "splash_mid"),
                ("외부 스플래시 반경", "splash_out"),
            ]
            for idx, (lbl, key) in enumerate(w_fields):
                r, c = divmod(idx, 2)
                ttk.Label(right, text=lbl).grid(row=r, column=c * 2, sticky=tk.W, padx=6, pady=6)
                ttk.Entry(right, textvariable=self.wpn_vars[key], width=20).grid(row=r, column=c * 2 + 1, sticky=tk.W, padx=6, pady=6)

            ttk.Button(right, text="무기 설정 적용", command=self._apply_weapon_form).grid(
                row=6, column=0, columnspan=4, pady=14, sticky=tk.EW
            )

        def _refresh_weapon_list(self):
            self.weapon_listbox.delete(0, tk.END)
            for wid in range(130):
                dmg = self.project.weapons_data["damage_amount"][wid]
                rng = self.project.weapons_data["maximum_range"][wid]
                self.weapon_listbox.insert(tk.END, f"[무기 {wid:03d}] 공격력:{dmg} / 사거리:{rng}")

        def _on_weapon_select(self, _event):
            sel = self.weapon_listbox.curselection()
            if sel:
                self._load_weapon_to_form(sel[0])

        def _load_weapon_to_form(self, wid: int):
            self.selected_weapon_id = wid
            w = self.project.weapons_data
            self.wpn_vars["damage"].set(w["damage_amount"][wid])
            self.wpn_vars["bonus"].set(w["damage_bonus"][wid])
            self.wpn_vars["cooldown"].set(w["weapon_cooldown"][wid])
            self.wpn_vars["min_range"].set(w["minimum_range"][wid])
            self.wpn_vars["max_range"].set(w["maximum_range"][wid])
            self.wpn_vars["wpn_type"].set(w["weapon_type"][wid])
            self.wpn_vars["splash_in"].set(w["inner_splash_range"][wid])
            self.wpn_vars["splash_mid"].set(w["medium_splash_range"][wid])
            self.wpn_vars["splash_out"].set(w["outer_splash_range"][wid])

        def _apply_weapon_form(self):
            self._push_undo()
            wid = self.selected_weapon_id
            w = self.project.weapons_data
            w["damage_amount"][wid] = self.wpn_vars["damage"].get()
            w["damage_bonus"][wid] = self.wpn_vars["bonus"].get()
            w["weapon_cooldown"][wid] = self.wpn_vars["cooldown"].get()
            w["minimum_range"][wid] = self.wpn_vars["min_range"].get()
            w["maximum_range"][wid] = self.wpn_vars["max_range"].get()
            w["weapon_type"][wid] = self.wpn_vars["wpn_type"].get()
            w["inner_splash_range"][wid] = self.wpn_vars["splash_in"].get()
            w["medium_splash_range"][wid] = self.wpn_vars["splash_mid"].get()
            w["outer_splash_range"][wid] = self.wpn_vars["splash_out"].get()
            self._refresh_weapon_list()
            self.status_var.set(f"무기 ID {wid} 설정이 반영되었습니다.")

        def _init_tech_tab(self):
            frame = ttk.LabelFrame(self.tab_tech, text="업그레이드 최대 단계 확장 & 기술 연구 비용/시간 일괄 편집", padding=12)
            frame.pack(fill=tk.BOTH, expand=True)

            self.upg_id_var = tk.IntVar(value=0)
            self.upg_max_var = tk.IntVar(value=3)
            self.upg_min_var = tk.IntVar(value=100)
            self.upg_gas_var = tk.IntVar(value=100)
            self.upg_time_var = tk.IntVar(value=4000)

            ttk.Label(frame, text="업그레이드 ID (0~60):").grid(row=0, column=0, sticky=tk.W, pady=6)
            ttk.Entry(frame, textvariable=self.upg_id_var, width=12).grid(row=0, column=1, sticky=tk.W)
            ttk.Label(frame, text="최대 연구 단계 (기본 3 -> 최대 255):").grid(row=1, column=0, sticky=tk.W, pady=6)
            ttk.Entry(frame, textvariable=self.upg_max_var, width=12).grid(row=1, column=1, sticky=tk.W)
            ttk.Label(frame, text="기본 미네랄 비용:").grid(row=2, column=0, sticky=tk.W, pady=6)
            ttk.Entry(frame, textvariable=self.upg_min_var, width=12).grid(row=2, column=1, sticky=tk.W)
            ttk.Label(frame, text="기본 가스 비용:").grid(row=3, column=0, sticky=tk.W, pady=6)
            ttk.Entry(frame, textvariable=self.upg_gas_var, width=12).grid(row=3, column=1, sticky=tk.W)
            ttk.Label(frame, text="기본 연구 시간 (프레임):").grid(row=4, column=0, sticky=tk.W, pady=6)
            ttk.Entry(frame, textvariable=self.upg_time_var, width=12).grid(row=4, column=1, sticky=tk.W)

            ttk.Button(frame, text="업그레이드 바이너리(upgrades.dat)에 적용", command=self._apply_upgrade).grid(
                row=5, column=0, columnspan=2, pady=12, sticky=tk.EW
            )

        def _apply_upgrade(self):
            self._push_undo()
            uid = max(0, min(60, self.upg_id_var.get()))
            self.project.upgrades_data["max_repeats"][uid] = self.upg_max_var.get()
            self.project.upgrades_data["mineral_cost_base"][uid] = self.upg_min_var.get()
            self.project.upgrades_data["vespene_cost_base"][uid] = self.upg_gas_var.get()
            self.project.upgrades_data["research_time_base"][uid] = self.upg_time_var.get()
            self.status_var.set(f"업그레이드 ID {uid} 최대 {self.upg_max_var.get()}단계 설정 완료")

        def _init_ai_tab(self):
            top = ttk.LabelFrame(self.tab_ai, text="동적 적응형 AI 전략 성향 및 카운터 시스템", padding=10)
            top.pack(fill=tk.X, pady=(0, 8))

            ai = self.project.ai_profiles[0]
            self.ai_arch_var = tk.StringVar(value=ai["archetype"])
            self.ai_aggr_var = tk.IntVar(value=ai["aggression"])
            self.ai_def_var = tk.IntVar(value=ai["defense"])
            self.ai_exp_var = tk.IntVar(value=ai["expansion"])
            self.ai_counter_var = tk.BooleanVar(value=ai["use_counter_units"])
            self.ai_harass_var = tk.BooleanVar(value=ai["multi_prong_harass"])

            ttk.Label(top, text="AI 성향 프리셋:").grid(row=0, column=0, sticky=tk.W, padx=6)
            ttk.Combobox(
                top,
                textvariable=self.ai_arch_var,
                values=["공격형", "수비형", "물량형", "견제형", "확장형", "기술 발전형", "균형형"],
                state="readonly",
                width=16,
            ).grid(row=0, column=1, padx=6)

            ttk.Label(top, text="공격성 (0~100):").grid(row=0, column=2, padx=6)
            ttk.Spinbox(top, from_=0, to=100, textvariable=self.ai_aggr_var, width=6).grid(row=0, column=3)
            ttk.Label(top, text="방어성 (0~100):").grid(row=0, column=4, padx=6)
            ttk.Spinbox(top, from_=0, to=100, textvariable=self.ai_def_var, width=6).grid(row=0, column=5)
            ttk.Label(top, text="확장성 (0~100):").grid(row=0, column=6, padx=6)
            ttk.Spinbox(top, from_=0, to=100, textvariable=self.ai_exp_var, width=6).grid(row=0, column=7)

            ttk.Checkbutton(top, text="정찰 기반 상대 병력 카운터 생산 활성화", variable=self.ai_counter_var).grid(
                row=1, column=0, columnspan=4, sticky=tk.W, padx=6, pady=6
            )
            ttk.Checkbutton(top, text="동시다발적 멀티 견제 및 병력 분산", variable=self.ai_harass_var).grid(
                row=1, column=4, columnspan=4, sticky=tk.W, padx=6, pady=6
            )

            rule_box = ttk.LabelFrame(self.tab_ai, text="시각적 AI 조건-행동(IF-THEN) 규칙 빌더 (코딩 불필요)", padding=10)
            rule_box.pack(fill=tk.BOTH, expand=True)

            self.ai_rule_listbox = tk.Listbox(rule_box, height=10)
            self.ai_rule_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 6))
            for r in ai["rules"]:
                self.ai_rule_listbox.insert(tk.END, f"IF [{r['if_cond']}]  --->  THEN [{r['then_act']}]")

            add_bar = ttk.Frame(rule_box)
            add_bar.pack(fill=tk.X)
            self.new_if_var = tk.StringVar(value="적 기갑 유닛 다수 탐지")
            self.new_then_var = tk.StringVar(value="공중/대기갑 카운터 병력 우선 생산")
            ttk.Label(add_bar, text="조건(IF):").pack(side=tk.LEFT)
            ttk.Entry(add_bar, textvariable=self.new_if_var, width=32).pack(side=tk.LEFT, padx=4)
            ttk.Label(add_bar, text="행동(THEN):").pack(side=tk.LEFT)
            ttk.Entry(add_bar, textvariable=self.new_then_var, width=36).pack(side=tk.LEFT, padx=4)
            ttk.Button(add_bar, text="+ 규칙 추가", command=self._add_ai_rule).pack(side=tk.LEFT, padx=4)
            ttk.Button(add_bar, text="AI 시뮬레이션 검증", command=self._simulate_ai).pack(side=tk.RIGHT, padx=4)
            ttk.Button(add_bar, text="AI 설정 저장", command=self._save_ai_profile).pack(side=tk.RIGHT)

        def _simulate_ai(self):
            self._save_ai_profile()
            results = self.project.simulate_ai_decision({"enemy_air_ratio": 45, "enemy_mech_ratio": 35, "minerals": 750})
            messagebox.showinfo("고급 AI 동적 전략 시뮬레이션 결과", "\\n".join(results))

        def _add_ai_rule(self):
            self._push_undo()
            cond = self.new_if_var.get().strip()
            act = self.new_then_var.get().strip()
            if cond and act:
                self.project.ai_profiles[0]["rules"].append({"if_cond": cond, "then_act": act})
                self.ai_rule_listbox.insert(tk.END, f"IF [{cond}]  --->  THEN [{act}]")

        def _save_ai_profile(self):
            self._push_undo()
            ai = self.project.ai_profiles[0]
            ai["archetype"] = self.ai_arch_var.get()
            ai["aggression"] = self.ai_aggr_var.get()
            ai["defense"] = self.ai_def_var.get()
            ai["expansion"] = self.ai_exp_var.get()
            ai["use_counter_units"] = self.ai_counter_var.get()
            ai["multi_prong_harass"] = self.ai_harass_var.get()
            self.status_var.set("고급 컴퓨터 AI 전략 프로필이 업데이트되었습니다.")

        def _init_engine_tab(self):
            box = ttk.LabelFrame(self.tab_engine, text="x86 게임 엔진 확장 플러그인 (SCRE_Engine.dll) 설정", padding=12)
            box.pack(fill=tk.BOTH, expand=True)

            ext = self.project.engine_extensions
            self.ext_vars = {
                "max_supply": tk.IntVar(value=ext["max_supply"]),
                "max_selection_limit": tk.IntVar(value=ext["max_selection_limit"]),
                "production_queue_size": tk.IntVar(value=ext["production_queue_size"]),
                "mineral_gather_amount": tk.IntVar(value=ext["mineral_gather_amount"]),
                "gas_gather_amount": tk.IntVar(value=ext["gas_gather_amount"]),
                "global_build_speed_percent": tk.IntVar(value=ext["global_build_speed_percent"]),
                "start_minerals": tk.IntVar(value=ext["start_minerals"]),
                "start_gas": tk.IntVar(value=ext["start_gas"]),
                "multi_building_production": tk.BooleanVar(value=ext["multi_building_production"]),
                "auto_worker_mine": tk.BooleanVar(value=ext["auto_worker_mine"]),
                "auto_production": tk.BooleanVar(value=ext["auto_production"]),
                "auto_research": tk.BooleanVar(value=ext["auto_research"]),
            }

            num_fields = [
                ("최대 인구수 제한 (기본 200 -> 300, 400 등 자유 설정)", "max_supply"),
                ("부대 선택 인원 제한 (기본 12 -> 36, 60 등)", "max_selection_limit"),
                ("생산 대기열 칸 수 (기본 5 -> 10 등)", "production_queue_size"),
                ("일꾼 1회 미네랄 채취량 (기본 8)", "mineral_gather_amount"),
                ("일꾼 1회 가스 채취량 (기본 8)", "gas_gather_amount"),
                ("전역 생산/건설 속도 배율 (%)", "global_build_speed_percent"),
                ("게임 시작 시 보유 미네랄", "start_minerals"),
                ("게임 시작 시 보유 가스", "start_gas"),
            ]

            for idx, (lbl, key) in enumerate(num_fields):
                r, c = divmod(idx, 2)
                ttk.Label(box, text=lbl).grid(row=r, column=c * 2, sticky=tk.W, padx=8, pady=6)
                ttk.Entry(box, textvariable=self.ext_vars[key], width=14).grid(row=r, column=c * 2 + 1, sticky=tk.W, padx=8, pady=6)

            ttk.Checkbutton(box, text="여러 건물 동시 선택 및 생산 명령", variable=self.ext_vars["multi_building_production"]).grid(
                row=5, column=0, columnspan=2, sticky=tk.W, padx=8, pady=6
            )
            ttk.Checkbutton(box, text="게임 시작/생성 시 일꾼 자동 자원 채취", variable=self.ext_vars["auto_worker_mine"]).grid(
                row=5, column=2, columnspan=2, sticky=tk.W, padx=8, pady=6
            )
            ttk.Checkbutton(box, text="건물 자동 생산 반복", variable=self.ext_vars["auto_production"]).grid(
                row=6, column=0, columnspan=2, sticky=tk.W, padx=8, pady=6
            )
            ttk.Checkbutton(box, text="자동 연구 및 자동 업그레이드", variable=self.ext_vars["auto_research"]).grid(
                row=6, column=2, columnspan=2, sticky=tk.W, padx=8, pady=6
            )

            ttk.Button(box, text="엔진 확장 설정 반영", command=self._apply_engine_ext).grid(
                row=7, column=0, columnspan=4, pady=16, sticky=tk.EW
            )

        def _apply_engine_ext(self):
            self._push_undo()
            for k, var in self.ext_vars.items():
                self.project.engine_extensions[k] = var.get()
            self.status_var.set("x86 엔진 확장 플러그인 설정이 반영되었습니다.")

        def _init_resources_tab(self):
            paned = ttk.PanedWindow(self.tab_resources, orient=tk.HORIZONTAL)
            paned.pack(fill=tk.BOTH, expand=True)

            left_box = ttk.LabelFrame(paned, text="유닛 슬롯 확장 (228개 돌파)", padding=10)
            paned.add(left_box, weight=1)

            ttk.Label(
                left_box,
                text="기존 228개 유닛 외에 확장 슬롯(ID 228+)을 동적 할당합니다.",
            ).pack(anchor=tk.W, pady=(0, 6))

            self.ext_unit_listbox = tk.Listbox(left_box, height=12)
            self.ext_unit_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

            row = ttk.Frame(left_box)
            row.pack(fill=tk.X, pady=6)
            self.new_ext_name = tk.StringVar(value="신규 커스텀 유닛 #1")
            ttk.Entry(row, textvariable=self.new_ext_name, width=24).pack(side=tk.LEFT, padx=(0, 6))
            ttk.Button(row, text="+ 확장 슬롯 추가", command=self._add_extended_unit).pack(side=tk.LEFT)

            right_box = ttk.LabelFrame(paned, text="10대 바이너리 테이블 및 신규 특수 능력(Ability) 편집", padding=10)
            paned.add(right_box, weight=1)

            ttk.Label(right_box, text="로드된 10대 .dat 테이블 무결성 상태:").pack(anchor=tk.W)
            self.dat_summary_label = ttk.Label(
                right_box,
                text="units(228) | weapons(130) | upgrades(61) | techdata(44) | flingy(209)\\nsprites(517) | images(999) | sfxdata(1144) | portdata(220) | orders(189)",
                foreground="#0055aa",
            )
            self.dat_summary_label.pack(anchor=tk.W, pady=(2, 10))

            ttk.Separator(right_box, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=6)
            ttk.Label(right_box, text="신규 특수 능력(공격/회복/소환/변신/강화/약화 조합):").pack(anchor=tk.W)

            self.ability_listbox = tk.Listbox(right_box, height=8)
            self.ability_listbox.pack(fill=tk.BOTH, expand=True, pady=4)

            ab_row = ttk.Frame(right_box)
            ab_row.pack(fill=tk.X, pady=4)
            self.ab_name_var = tk.StringVar(value="나노 수리 파동")
            self.ab_type_var = tk.StringVar(value="회복 + 이동속도 강화")
            ttk.Entry(ab_row, textvariable=self.ab_name_var, width=16).pack(side=tk.LEFT, padx=2)
            ttk.Combobox(
                ab_row,
                textvariable=self.ab_type_var,
                values=["광역 공격 + 약화", "회복 + 이동속도 강화", "하위 유닛 소환", "전투 모드 변신"],
                width=18,
                state="readonly",
            ).pack(side=tk.LEFT, padx=2)
            ttk.Button(ab_row, text="+ 특수능력 추가", command=self._add_custom_ability).pack(side=tk.LEFT, padx=2)

        def _add_extended_unit(self):
            self._push_undo()
            new_id = 228 + len(self.project.extended_units)
            name = self.new_ext_name.get().strip()
            self.project.extended_units.append({"extended_id": new_id, "name": name, "base_template": self.selected_unit_id})
            self.ext_unit_listbox.insert(tk.END, f"[확장 ID {new_id}] {name} (템플릿: 유닛 {self.selected_unit_id})")
            self.status_var.set(f"확장 유닛 슬롯 ID {new_id} 할당 완료")

        def _add_custom_ability(self):
            self._push_undo()
            ab = {"name": self.ab_name_var.get().strip(), "effect": self.ab_type_var.get()}
            self.project.custom_abilities.append(ab)
            self.ability_listbox.insert(tk.END, f"[특수능력] {ab['name']} ({ab['effect']})")
            self.status_var.set(f"신규 특수 능력 '{ab['name']}'가 추가되었습니다.")

        def _new_project(self):
            self.project = ModProject("신규_코스모나시_모드")
            self.baseline_snapshot = copy.deepcopy(self.project.units_data)
            self._refresh_unit_list()
            self._load_unit_to_form(0)
            self.status_var.set("신규 프로젝트가 생성되었습니다.")

        def _open_project(self):
            path = filedialog.askopenfilename(filetypes=[("SCRE 프로젝트", "*.scre.json")])
            if path:
                self.project = ModProject.load(path)
                self.baseline_snapshot = copy.deepcopy(self.project.units_data)
                self._refresh_unit_list()
                self._load_unit_to_form(0)
                self.status_var.set(f"프로젝트 불러오기 완료: {self.project.name}")

        def _clone_project(self):
            self.project.name = f"{self.project.name}_복제본"
            self.project.project_path = f"projects/{self.project.name}"
            self._save_project()

        def _save_project(self):
            saved = self.project.save()
            self.status_var.set(f"저장 및 자동 백업 완료: {saved}")

        def _import_base_game(self):
            folder = filedialog.askdirectory(title="스타크래프트 1.16.1 원본 또는 추출 데이터 폴더 선택")
            if folder:
                loaded = self.project.import_from_game_dir(folder)
                self.baseline_snapshot = copy.deepcopy(self.project.units_data)
                self._refresh_unit_list()
                self._load_unit_to_form(0)
                messagebox.showinfo("원본 데이터 추출", f"불러온 파일 목록 ({len(loaded)}개):\\n{', '.join(loaded) if loaded else '기본 템플릿 유지'}")

        def _validate_project(self):
            warns = self.project.validate()
            if not warns:
                messagebox.showinfo("무결성 검사 통과", "데이터 충돌이나 잘못된 설정이 발견되지 않았습니다.")
            else:
                messagebox.showwarning("데이터 경고", "\\n".join(warns[:15]))

        def _show_diff_dialog(self):
            diffs = []
            for uid in range(228):
                old_hp = self.baseline_snapshot["hit_points"][uid] // 256
                new_hp = self.project.units_data["hit_points"][uid] // 256
                if old_hp != new_hp:
                    diffs.append(f"유닛 {uid}: 체력 {old_hp} -> {new_hp}")
            msg = "\\n".join(diffs[:25]) if diffs else "초기 상태와 비교하여 변경된 수치가 없습니다."
            messagebox.showinfo("수정 전후 데이터 비교", msg)

        def _build_mod(self):
            self._save_project()
            build_dir, zip_path = ModBuilder(self.project).build()
            messagebox.showinfo(
                "원클릭 모드 빌드 완료",
                f"10대 바이너리(.dat), stat_txt.tbl 및 x86 플러그인 설정 빌드가 완료되었습니다!\\n\\n"
                f"- 빌드 폴더: {build_dir}\\n"
                f"- 배포용 ZIP: {zip_path}",
            )

        def _deploy_and_launch_game(self):
            settings_file = "scre_settings.json"
            game_dir = ""
            if os.path.isfile(settings_file):
                try:
                    with open(settings_file, "r", encoding="utf-8") as f:
                        game_dir = json.load(f).get("game_dir", "")
                except Exception:
                    game_dir = ""

            if not game_dir or not os.path.isfile(os.path.join(game_dir, "StarCraft.exe")):
                game_dir = filedialog.askdirectory(title="StarCraft.exe가 있는 1.16.1 폴더를 선택하세요")
                if not game_dir:
                    return
                with open(settings_file, "w", encoding="utf-8") as f:
                    json.dump({"game_dir": game_dir}, f, ensure_ascii=False, indent=2)

            self._save_project()
            build_dir, _ = ModBuilder(self.project).build()

            mod_target = os.path.join(game_dir, "scre_mod")
            os.makedirs(os.path.join(mod_target, "arr"), exist_ok=True)
            os.makedirs(os.path.join(mod_target, "rez"), exist_ok=True)

            for fname in os.listdir(os.path.join(build_dir, "arr")):
                shutil.copy2(os.path.join(build_dir, "arr", fname), os.path.join(mod_target, "arr", fname))
            shutil.copy2(os.path.join(build_dir, "rez", "stat_txt.tbl"), os.path.join(mod_target, "rez", "stat_txt.tbl"))
            shutil.copy2(os.path.join(build_dir, "scre_runtime.json"), os.path.join(game_dir, "scre_runtime.json"))

            base_bin_dir = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
            for bin_name in ("SCRE_Launcher.exe", "SCRE_Engine.dll"):
                for search_root in (base_bin_dir, os.getcwd(), "dist"):
                    src_bin = os.path.join(search_root, bin_name)
                    if os.path.isfile(src_bin):
                        shutil.copy2(src_bin, os.path.join(game_dir, bin_name))
                        break

            launcher_path = os.path.join(game_dir, "SCRE_Launcher.exe")
            if os.path.isfile(launcher_path) and os.name == "nt":
                subprocess.Popen([launcher_path], cwd=game_dir)
                self.status_var.set("모드 배포 완료 및 StarCraft 1.16.1 엔진 플러그인 실행!")
            else:
                messagebox.showinfo(
                    "모드 파일 배포 완료",
                    f"스타크래프트 폴더({game_dir})의 scre_mod/ 및 scre_runtime.json 배포가 완료되었습니다.\\n"
                    f"SCRE_Launcher.exe와 SCRE_Engine.dll을 해당 폴더에 넣고 실행해 주세요.",
                )


    def run_app():
        root = tk.Tk()
        StarCraftRevolutionEditorApp(root)
        root.mainloop()
""")

FILES["sample_mods/sample_cosmonarchy_lite.py"] = textwrap.dedent("""\
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from editor.core.project_manager import ModProject
    from editor.core.builder import ModBuilder


    def generate_sample():
        proj = ModProject("Cosmonarchy_Lite_Sample", base_dir="sample_mods")
        proj.units_data["hit_points"][0] = 65 * 256
        proj.weapons_data["damage_amount"][0] = 8
        proj.engine_extensions["max_supply"] = 400
        proj.engine_extensions["max_selection_limit"] = 36
        proj.engine_extensions["multi_building_production"] = True
        proj.engine_extensions["auto_worker_mine"] = True
        proj.save()
        _, z_path = ModBuilder(proj).build()
        print(f"샘플 모드 빌드 완료: {z_path}")


    if __name__ == "__main__":
        generate_sample()
""")

FILES["tests/test_core_pipeline.py"] = textwrap.dedent("""\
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
""")

FILES[".github/workflows/build.yml"] = textwrap.dedent("""\
    name: Build StarCraft Revolution Editor & x86 Engine Plugin

    on:
      push:
        branches: [ main, master ]
      workflow_dispatch:

    jobs:
      build-windows-release:
        runs-on: windows-latest

        steps:
          - name: 저장소 체크아웃
            uses: actions/checkout@v4

          - name: Python 3.11 설정
            uses: actions/setup-python@v5
            with:
              python-version: '3.11'

          - name: Visual Studio x86 (32-bit) C++ 환경 구성
            uses: ilammy/msvc-dev-cmd@v1
            with:
              arch: x86

          - name: PyInstaller 설치 및 유닛 테스트 실행
            run: |
              python -m pip install --upgrade pip pyinstaller
              python -m unittest discover -s tests -v

          - name: 한국어 통합 에디터 실행파일(SCRE_Editor.exe) 빌드
            run: |
              pyinstaller --noconfirm --onefile --windowed --name "SCRE_Editor" main.py

          - name: x86 게임 엔진 확장 플러그인(SCRE_Engine.dll & SCRE_Launcher.exe) 빌드
            run: |
              cl /nologo /O2 /LD engine_plugin/src/dllmain.cpp /Fe:dist/SCRE_Engine.dll user32.lib kernel32.lib
              cl /nologo /O2 engine_plugin/src/launcher.cpp /Fe:dist/SCRE_Launcher.exe user32.lib kernel32.lib

          - name: 샘플 모드 및 문서 패키징
            run: |
              $env:PYTHONUTF8="1"
              $env:PYTHONPATH="."
              python sample_mods/sample_cosmonarchy_lite.py
              Copy-Item -Path "sample_mods/Cosmonarchy_Lite_Sample/build" -Destination "dist/sample_mod" -Recurse

          - name: 통합 배포용 ZIP 아티팩트 업로드
            uses: actions/upload-artifact@v4
            with:
              name: StarCraft_Revolution_Editor_Win_Release
              path: |
                dist/SCRE_Editor.exe
                dist/SCRE_Engine.dll
                dist/SCRE_Launcher.exe
                dist/sample_mod
""")


def build_all():
    for rel_path, content in FILES.items():
        parent = os.path.dirname(rel_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(rel_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print(f"[SCRE] 총 {len(FILES)}개 통합 프로젝트 파일 생성 완료!")


if __name__ == "__main__":
    build_all()