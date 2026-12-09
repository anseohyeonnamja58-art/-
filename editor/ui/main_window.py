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
        messagebox.showinfo("고급 AI 동적 전략 시뮬레이션 결과", "\n".join(results))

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
            text="units(228) | weapons(130) | upgrades(61) | techdata(44) | flingy(209)\nsprites(517) | images(999) | sfxdata(1144) | portdata(220) | orders(189)",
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
            messagebox.showinfo("원본 데이터 추출", f"불러온 파일 목록 ({len(loaded)}개):\n{', '.join(loaded) if loaded else '기본 템플릿 유지'}")

    def _validate_project(self):
        warns = self.project.validate()
        if not warns:
            messagebox.showinfo("무결성 검사 통과", "데이터 충돌이나 잘못된 설정이 발견되지 않았습니다.")
        else:
            messagebox.showwarning("데이터 경고", "\n".join(warns[:15]))

    def _show_diff_dialog(self):
        diffs = []
        for uid in range(228):
            old_hp = self.baseline_snapshot["hit_points"][uid] // 256
            new_hp = self.project.units_data["hit_points"][uid] // 256
            if old_hp != new_hp:
                diffs.append(f"유닛 {uid}: 체력 {old_hp} -> {new_hp}")
        msg = "\n".join(diffs[:25]) if diffs else "초기 상태와 비교하여 변경된 수치가 없습니다."
        messagebox.showinfo("수정 전후 데이터 비교", msg)

    def _build_mod(self):
        self._save_project()
        build_dir, zip_path = ModBuilder(self.project).build()
        messagebox.showinfo(
            "원클릭 모드 빌드 완료",
            f"10대 바이너리(.dat), stat_txt.tbl 및 x86 플러그인 설정 빌드가 완료되었습니다!\n\n"
            f"- 빌드 폴더: {build_dir}\n"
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
                f"스타크래프트 폴더({game_dir})의 scre_mod/ 및 scre_runtime.json 배포가 완료되었습니다.\n"
                f"SCRE_Launcher.exe와 SCRE_Engine.dll을 해당 폴더에 넣고 실행해 주세요.",
            )


def run_app():
    root = tk.Tk()
    StarCraftRevolutionEditorApp(root)
    root.mainloop()
