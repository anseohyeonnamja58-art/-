import os
import json
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from editor.core.project_manager import ModProject
from editor.core.builder import ModBuilder


class RevolutionEditorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("StarCraft Revolution Editor v1.0 - 통합 모드 개발 환경 (1.16.1)")
        self.geometry("1280x800")
        self.minsize(1024, 680)

        self.project = ModProject("기본_레볼루션_모드")
        self.baseline_snapshot = self._snapshot()
        self.undo_stack = []
        self.redo_stack = []
        self.selected_unit_id = 0

        self._setup_styles()
        self._build_menu_bar()
        self._build_toolbar()
        self._build_main_workspace()
        self._build_status_bar()
        self._refresh_all_views()

    def _snapshot(self) -> str:
        return json.dumps({
            "units_data": self.project.units_data,
            "weapons_data": self.project.weapons_data,
            "upgrades_data": self.project.upgrades_data,
            "techdata_data": self.project.techdata_data,
            "tbl_strings": self.project.tbl_strings,
            "engine_extensions": self.project.engine_extensions,
            "ai_profiles": self.project.ai_profiles,
        }, ensure_ascii=False)

    def _push_undo(self):
        self.undo_stack.append(self._snapshot())
        if len(self.undo_stack) > 50:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def _restore_snapshot(self, snap_str: str):
        data = json.loads(snap_str)
        self.project.units_data = data["units_data"]
        self.project.weapons_data = data["weapons_data"]
        self.project.upgrades_data = data["upgrades_data"]
        self.project.techdata_data = data["techdata_data"]
        self.project.tbl_strings = data["tbl_strings"]
        self.project.engine_extensions = data["engine_extensions"]
        self.project.ai_profiles = data["ai_profiles"]
        self._refresh_all_views()

    def undo(self):
        if not self.undo_stack:
            self.status_var.set("실행 취소할 내역이 없습니다.")
            return
        self.redo_stack.append(self._snapshot())
        prev = self.undo_stack.pop()
        self._restore_snapshot(prev)
        self.status_var.set("변경사항을 실행 취소했습니다.")

    def redo(self):
        if not self.redo_stack:
            self.status_var.set("다시 실행할 내역이 없습니다.")
            return
        self.undo_stack.append(self._snapshot())
        nxt = self.redo_stack.pop()
        self._restore_snapshot(nxt)
        self.status_var.set("변경사항을 다시 실행했습니다.")

    def _setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TNotebook.Tab", padding=[12, 6], font=("맑은 고딕", 10, "bold"))

    def _build_menu_bar(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="신규 모드 프로젝트 생성", command=self.new_project)
        file_menu.add_command(label="기존 프로젝트 불러오기 (project.json)", command=self.open_project)
        file_menu.add_command(label="프로젝트 복제 저장", command=self.clone_project)
        file_menu.add_separator()
        file_menu.add_command(label="원본 1.16.1 게임 데이터 추출/불러오기", command=self.import_game_data)
        file_menu.add_separator()
        file_menu.add_command(label="프로젝트 저장 (Ctrl+S)", command=self.save_project)
        file_menu.add_command(label="종료", command=self.quit)
        menubar.add_cascade(label="프로젝트 관리", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="실행 취소 (Ctrl+Z)", command=self.undo)
        edit_menu.add_command(label="다시 실행 (Ctrl+Y)", command=self.redo)
        edit_menu.add_separator()
        edit_menu.add_command(label="수정 전후 데이터 비교", command=self.show_diff_dialog)
        edit_menu.add_command(label="데이터 충돌 자동 검사", command=self.run_validation)
        menubar.add_cascade(label="편집 및 검증", menu=edit_menu)

        build_menu = tk.Menu(menubar, tearoff=0)
        build_menu.add_command(label="원클릭 모드 빌드 및 배포 ZIP 생성 (F7)", command=self.build_mod)
        build_menu.add_command(label="게임 실행 및 테스트 (F9)", command=self.launch_game)
        menubar.add_cascade(label="빌드 및 실행", menu=build_menu)

        self.config(menu=menubar)
        self.bind("<Control-s>", lambda e: self.save_project())
        self.bind("<Control-z>", lambda e: self.undo())
        self.bind("<Control-y>", lambda e: self.redo())
        self.bind("<F7>", lambda e: self.build_mod())
        self.bind("<F9>", lambda e: self.launch_game())

    def _build_toolbar(self):
        toolbar = ttk.Frame(self, padding=6)
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text="신규 프로젝트", command=self.new_project).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="열기", command=self.open_project).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="저장", command=self.save_project).pack(side=tk.LEFT, padx=3)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(toolbar, text="실행 취소", command=self.undo).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="다시 실행", command=self.redo).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="전후 비교", command=self.show_diff_dialog).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="충돌 검사", command=self.run_validation).pack(side=tk.LEFT, padx=3)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(toolbar, text="▶ 원클릭 모드 빌드", command=self.build_mod).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="★ 게임 실행 및 테스트", command=self.launch_game).pack(side=tk.LEFT, padx=3)

    def _build_main_workspace(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)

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
        self.notebook.add(self.tab_resources, text="6. 리소스 및 슬롯 확장")

        self._init_units_tab()
        self._init_weapons_tab()
        self._init_tech_tab()
        self._init_ai_tab()
        self._init_engine_tab()
        self._init_resources_tab()

    def _init_units_tab(self):
        paned = ttk.PanedWindow(self.tab_units, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.Frame(paned, width=320)
        paned.add(left_frame, weight=1)

        search_box = ttk.Frame(left_frame)
        search_box.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(search_box, text="검색:").pack(side=tk.LEFT)
        self.unit_search_var = tk.StringVar()
        self.unit_search_var.trace_add("write", lambda *_: self._refresh_unit_list())
        ttk.Entry(search_box, textvariable=self.unit_search_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        self.unit_listbox = tk.Listbox(left_frame, font=("맑은 고딕", 10))
        self.unit_listbox.pack(fill=tk.BOTH, expand=True)
        self.unit_listbox.bind("<<ListboxSelect>>", self._on_unit_select)

        btn_bar = ttk.Frame(left_frame)
        btn_bar.pack(fill=tk.X, pady=6)
        ttk.Button(btn_bar, text="유닛 복제", command=self._clone_selected_unit).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_bar, text="초기화", command=self._reset_selected_unit).pack(side=tk.LEFT, padx=2)

        right_frame = ttk.LabelFrame(paned, text="선택된 유닛/건물 상세 속성", padding=12)
        paned.add(right_frame, weight=3)

        self.unit_vars = {
            "name": tk.StringVar(),
            "hp": tk.IntVar(),
            "shield": tk.IntVar(),
            "armor": tk.IntVar(),
            "mineral_cost": tk.IntVar(),
            "vespene_cost": tk.IntVar(),
            "build_time": tk.IntVar(),
            "supply_required": tk.IntVar(),
            "supply_provided": tk.IntVar(),
            "ground_weapon": tk.IntVar(),
            "air_weapon": tk.IntVar(),
            "sight_range": tk.IntVar(),
            "unit_size": tk.IntVar(),
        }

        fields = [
            ("유닛/건물 이름 (TBL):", "name"),
            ("최대 체력 (HP):", "hp"),
            ("최대 보호막 (Shield):", "shield"),
            ("기본 방어력:", "armor"),
            ("미네랄 비용:", "mineral_cost"),
            ("가스 비용:", "vespene_cost"),
            ("생산/건설 시간 (프레임):", "build_time"),
            ("요구 인구수 (2배수, 2=1인구):", "supply_required"),
            ("제공 인구수 (2배수):", "supply_provided"),
            ("지상 무기 ID (0~130):", "ground_weapon"),
            ("공중 무기 ID (0~130):", "air_weapon"),
            ("시야 범위 (타일):", "sight_range"),
            ("유닛 크기 (0독립/1소/2중/3대):", "unit_size"),
        ]

        for row_idx, (label_text, key) in enumerate(fields):
            ttk.Label(right_frame, text=label_text).grid(row=row_idx, column=0, sticky=tk.W, pady=4, padx=6)
            ttk.Entry(right_frame, textvariable=self.unit_vars[key], width=32).grid(row=row_idx, column=1, sticky=tk.W, pady=4)

        action_row = len(fields)
        ttk.Button(right_frame, text="변경사항 적용", command=self._apply_unit_changes).grid(
            row=action_row, column=0, columnspan=2, sticky=tk.W, pady=12, padx=6
        )

        batch_frame = ttk.LabelFrame(right_frame, text="전체 유닛 일괄 밸런스 조정", padding=8)
        batch_frame.grid(row=action_row + 1, column=0, columnspan=2, sticky=tk.EW, pady=8)
        self.batch_hp_pct = tk.IntVar(value=100)
        ttk.Label(batch_frame, text="전체 체력 배율(%):").pack(side=tk.LEFT)
        ttk.Entry(batch_frame, textvariable=self.batch_hp_pct, width=8).pack(side=tk.LEFT, padx=4)
        ttk.Button(batch_frame, text="전체 일괄 적용", command=self._apply_batch_hp).pack(side=tk.LEFT, padx=4)

    def _refresh_unit_list(self):
        keyword = self.unit_search_var.get().strip().lower()
        self.unit_listbox.delete(0, tk.END)
        for idx in range(228):
            name = self.project.tbl_strings[idx + 1] if (idx + 1) < len(self.project.tbl_strings) else f"슬롯 #{idx}"
            label = f"[{idx:03d}] {name}"
            if not keyword or keyword in label.lower():
                self.unit_listbox.insert(tk.END, label)

    def _on_unit_select(self, _event):
        sel = self.unit_listbox.curselection()
        if not sel:
            return
        text = self.unit_listbox.get(sel[0])
        idx = int(text[1:4])
        self.selected_unit_id = idx
        u = self.project.units_data
        self.unit_vars["name"].set(self.project.tbl_strings[idx + 1] if (idx + 1) < len(self.project.tbl_strings) else "")
        self.unit_vars["hp"].set(u["hit_points"][idx] // 256)
        self.unit_vars["shield"].set(u["shield_amount"][idx])
        self.unit_vars["armor"].set(u["armor"][idx])
        self.unit_vars["mineral_cost"].set(u["mineral_cost"][idx])
        self.unit_vars["vespene_cost"].set(u["vespene_cost"][idx])
        self.unit_vars["build_time"].set(u["build_time"][idx])
        self.unit_vars["supply_required"].set(u["supply_required"][idx])
        self.unit_vars["supply_provided"].set(u["supply_provided"][idx])
        self.unit_vars["ground_weapon"].set(u["ground_weapon"][idx])
        self.unit_vars["air_weapon"].set(u["air_weapon"][idx])
        self.unit_vars["sight_range"].set(u["sight_range"][idx])
        self.unit_vars["unit_size"].set(u["unit_size"][idx])

    def _apply_unit_changes(self):
        self._push_undo()
        idx = self.selected_unit_id
        u = self.project.units_data
        if (idx + 1) < len(self.project.tbl_strings):
            self.project.tbl_strings[idx + 1] = self.unit_vars["name"].get()
        u["hit_points"][idx] = max(1, self.unit_vars["hp"].get()) * 256
        u["shield_amount"][idx] = max(0, self.unit_vars["shield"].get())
        u["armor"][idx] = max(0, self.unit_vars["armor"].get())
        u["mineral_cost"][idx] = max(0, self.unit_vars["mineral_cost"].get())
        u["vespene_cost"][idx] = max(0, self.unit_vars["vespene_cost"].get())
        u["build_time"][idx] = max(1, self.unit_vars["build_time"].get())
        u["supply_required"][idx] = max(0, self.unit_vars["supply_required"].get())
        u["supply_provided"][idx] = max(0, self.unit_vars["supply_provided"].get())
        u["ground_weapon"][idx] = min(130, max(0, self.unit_vars["ground_weapon"].get()))
        u["air_weapon"][idx] = min(130, max(0, self.unit_vars["air_weapon"].get()))
        u["sight_range"][idx] = min(11, max(1, self.unit_vars["sight_range"].get()))
        u["unit_size"][idx] = min(3, max(0, self.unit_vars["unit_size"].get()))
        self._refresh_unit_list()
        self.status_var.set(f"유닛 #{idx} 속성이 업데이트되었습니다.")

    def _clone_selected_unit(self):
        self._push_undo()
        src = self.selected_unit_id
        target = next((i for i in range(200, 228) if self.project.units_data["hit_points"][i] == 0), None)
        if target is None:
            messagebox.showwarning("슬롯 부족", "기본 228개 슬롯이 가득 찼습니다. [6. 리소스 및 슬롯 확장] 탭에서 확장 슬롯을 추가하세요.")
            return
        for field in self.project.units_data:
            if len(self.project.units_data[field]) == 228:
                self.project.units_data[field][target] = self.project.units_data[field][src]
        src_name = self.project.tbl_strings[src + 1]
        self.project.tbl_strings[target + 1] = f"{src_name} (복제)"
        self._refresh_unit_list()
        self.status_var.set(f"유닛 #{src}을(를) 슬롯 #{target}에 복제했습니다.")

    def _reset_selected_unit(self):
        self.undo()

    def _apply_batch_hp(self):
        self._push_undo()
        pct = self.batch_hp_pct.get() / 100.0
        for i in range(228):
            cur = self.project.units_data["hit_points"][i]
            if cur > 0:
                self.project.units_data["hit_points"][i] = max(256, int(cur * pct))
        self._on_unit_select(None)
        self.status_var.set(f"전체 활성 유닛 체력을 {self.batch_hp_pct.get()}%로 일괄 변경했습니다.")

    def _init_weapons_tab(self):
        frame = ttk.LabelFrame(self.tab_weapons, text="무기 데이터 편집 (weapons.dat - 130 슬롯)", padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        self.weapon_id_var = tk.IntVar(value=0)
        self.weapon_vars = {
            "damage_amount": tk.IntVar(),
            "damage_bonus": tk.IntVar(),
            "weapon_cooldown": tk.IntVar(),
            "maximum_range": tk.IntVar(),
            "weapon_type": tk.IntVar(),
            "inner_splash_radius": tk.IntVar(),
            "medium_splash_radius": tk.IntVar(),
            "outer_splash_radius": tk.IntVar(),
        }

        top = ttk.Frame(frame)
        top.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(top, text="무기 슬롯 ID (0~129):").pack(side=tk.LEFT)
        spin = ttk.Spinbox(top, from_=0, to=129, textvariable=self.weapon_id_var, width=8, command=self._load_weapon_fields)
        spin.pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="불러오기", command=self._load_weapon_fields).pack(side=tk.LEFT)

        grid = ttk.Frame(frame)
        grid.pack(fill=tk.X)
        w_fields = [
            ("기본 공격력:", "damage_amount"),
            ("업그레이드당 추가 공격력:", "damage_bonus"),
            ("공격 쿨타임 (프레임, 낮을수록 빠름):", "weapon_cooldown"),
            ("최대 사거리 (픽셀, 32=1타일):", "maximum_range"),
            ("공격 유형 (1폭발/2진동/3일반/4방무):", "weapon_type"),
            ("내부 스플래시 반경:", "inner_splash_radius"),
            ("중간 스플래시 반경:", "medium_splash_radius"),
            ("외부 스플래시 반경:", "outer_splash_radius"),
        ]
        for r, (lbl, k) in enumerate(w_fields):
            ttk.Label(grid, text=lbl).grid(row=r, column=0, sticky=tk.W, pady=4, padx=6)
            ttk.Entry(grid, textvariable=self.weapon_vars[k], width=24).grid(row=r, column=1, sticky=tk.W, pady=4)

        ttk.Button(frame, text="무기 변경사항 적용", command=self._save_weapon_fields).pack(anchor=tk.W, pady=12, padx=6)
        self._load_weapon_fields()

    def _load_weapon_fields(self):
        wid = min(129, max(0, self.weapon_id_var.get()))
        w = self.project.weapons_data
        for k, var in self.weapon_vars.items():
            var.set(w[k][wid])

    def _save_weapon_fields(self):
        self._push_undo()
        wid = min(129, max(0, self.weapon_id_var.get()))
        w = self.project.weapons_data
        for k, var in self.weapon_vars.items():
            w[k][wid] = max(0, var.get())
        self.status_var.set(f"무기 #{wid} 설정이 저장되었습니다.")

    def _init_tech_tab(self):
        frame = ttk.LabelFrame(self.tab_tech, text="업그레이드 최대 단계 확장 및 연구 비용 설정 (upgrades.dat)", padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        self.upg_id_var = tk.IntVar(value=0)
        self.upg_vars = {
            "mineral_cost_base": tk.IntVar(),
            "mineral_cost_factor": tk.IntVar(),
            "vespene_cost_base": tk.IntVar(),
            "vespene_cost_factor": tk.IntVar(),
            "research_time_base": tk.IntVar(),
            "max_repeats": tk.IntVar(),
        }

        top = ttk.Frame(frame)
        top.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(top, text="업그레이드 슬롯 ID (0~60):").pack(side=tk.LEFT)
        ttk.Spinbox(top, from_=0, to=60, textvariable=self.upg_id_var, width=8, command=self._load_upg_fields).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="불러오기", command=self._load_upg_fields).pack(side=tk.LEFT)

        grid = ttk.Frame(frame)
        grid.pack(fill=tk.X)
        u_fields = [
            ("기본 미네랄 비용:", "mineral_cost_base"),
            ("단계당 추가 미네랄:", "mineral_cost_factor"),
            ("기본 가스 비용:", "vespene_cost_base"),
            ("단계당 추가 가스:", "vespene_cost_factor"),
            ("기본 연구 시간 (프레임):", "research_time_base"),
            ("최대 연구 단계 (기본 3 -> 최대 255 확장 가능):", "max_repeats"),
        ]
        for r, (lbl, k) in enumerate(u_fields):
            ttk.Label(grid, text=lbl).grid(row=r, column=0, sticky=tk.W, pady=4, padx=6)
            ttk.Entry(grid, textvariable=self.upg_vars[k], width=24).grid(row=r, column=1, sticky=tk.W, pady=4)

        ttk.Button(frame, text="업그레이드 설정 적용", command=self._save_upg_fields).pack(anchor=tk.W, pady=12, padx=6)
        self._load_upg_fields()

    def _load_upg_fields(self):
        uid = min(60, max(0, self.upg_id_var.get()))
        u = self.project.upgrades_data
        for k, var in self.upg_vars.items():
            var.set(u[k][uid])

    def _save_upg_fields(self):
        self._push_undo()
        uid = min(60, max(0, self.upg_id_var.get()))
        u = self.project.upgrades_data
        for k, var in self.upg_vars.items():
            u[k][uid] = max(0, var.get())
        self.status_var.set(f"업그레이드 #{uid} 설정이 저장되었습니다.")

    def _init_ai_tab(self):
        container = ttk.Frame(self.tab_ai)
        container.pack(fill=tk.BOTH, expand=True)

        left = ttk.LabelFrame(container, text="AI 전략 성향 및 동적 판단 설정", padding=12)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        ai = self.project.ai_profiles[0]
        self.ai_archetype_var = tk.StringVar(value=ai["archetype"])
        self.ai_agg_var = tk.IntVar(value=ai["aggression"])
        self.ai_def_var = tk.IntVar(value=ai["defense"])
        self.ai_exp_var = tk.IntVar(value=ai["expansion"])
        self.ai_counter_var = tk.BooleanVar(value=ai["use_counter_units"])
        self.ai_scout_var = tk.BooleanVar(value=ai["dynamic_scout_reaction"])
        self.ai_harass_var = tk.BooleanVar(value=ai["multi_prong_harass"])

        ttk.Label(left, text="AI 기본 전략 아키타입:").grid(row=0, column=0, sticky=tk.W, pady=4)
        ttk.Combobox(
            left,
            textvariable=self.ai_archetype_var,
            values=["공격형", "수비형", "물량형", "견제형", "확장형", "기술 발전형", "균형형"],
            state="readonly",
        ).grid(row=0, column=1, sticky=tk.W, pady=4)

        ttk.Label(left, text="공격성 지수 (0~100):").grid(row=1, column=0, sticky=tk.W, pady=4)
        ttk.Scale(left, from_=0, to=100, variable=self.ai_agg_var, orient=tk.HORIZONTAL).grid(row=1, column=1, sticky=tk.EW)

        ttk.Label(left, text="방어성 지수 (0~100):").grid(row=2, column=0, sticky=tk.W, pady=4)
        ttk.Scale(left, from_=0, to=100, variable=self.ai_def_var, orient=tk.HORIZONTAL).grid(row=2, column=1, sticky=tk.EW)

        ttk.Label(left, text="확장성 지수 (0~100):").grid(row=3, column=0, sticky=tk.W, pady=4)
        ttk.Scale(left, from_=0, to=100, variable=self.ai_exp_var, orient=tk.HORIZONTAL).grid(row=3, column=1, sticky=tk.EW)

        ttk.Checkbutton(left, text="상대 종족/병력 구성 분석 후 카운터 유닛 자동 생산", variable=self.ai_counter_var).grid(
            row=4, column=0, columnspan=2, sticky=tk.W, pady=4
        )
        ttk.Checkbutton(left, text="정찰 결과에 따른 실시간 전략 전환", variable=self.ai_scout_var).grid(
            row=5, column=0, columnspan=2, sticky=tk.W, pady=4
        )
        ttk.Checkbutton(left, text="멀티 견제 및 동시다발적 병력 분산 공격", variable=self.ai_harass_var).grid(
            row=6, column=0, columnspan=2, sticky=tk.W, pady=4
        )

        ttk.Button(left, text="AI 전략 프로파일 저장", command=self._save_ai_profile).grid(row=7, column=0, pady=12, sticky=tk.W)

        right = ttk.LabelFrame(container, text="코딩 없는 조건-행동(IF-THEN) AI 규칙 빌더", padding=12)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.ai_rules_listbox = tk.Listbox(right, font=("맑은 고딕", 10))
        self.ai_rules_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self.ai_cond_var = tk.StringVar(value="정찰로 상대 빠른 멀티 확인 시")
        self.ai_act_var = tk.StringVar(value="즉시 올인 러시 또는 동반 멀티 전환")

        ttk.Label(right, text="조건 (IF):").pack(anchor=tk.W)
        ttk.Combobox(
            right,
            textvariable=self.ai_cond_var,
            values=[
                "정찰로 상대 빠른 멀티 확인 시",
                "상대 공중 유닛 비율 >= 30%",
                "아군 병력 우위 >= 1.5배 달성 시",
                "본진 자원 고갈 임박 시",
                "신규 커스텀 유닛 테크트리 해금 시",
            ],
        ).pack(fill=tk.X, pady=2)

        ttk.Label(right, text="행동 (THEN):").pack(anchor=tk.W)
        ttk.Combobox(
            right,
            textvariable=self.ai_act_var,
            values=[
                "즉시 올인 러시 또는 동반 멀티 전환",
                "대공 카운터 유닛 생산 비중 2배 증가",
                "병력 2개 부대로 분산하여 양방향 동시 타격",
                "전 병력 후퇴 후 방어 라인 재구축",
                "신규 커스텀 유닛 주력 편성",
            ],
        ).pack(fill=tk.X, pady=2)

        ttk.Button(right, text="+ AI 규칙 추가", command=self._add_ai_rule).pack(anchor=tk.W, pady=6)
        self._refresh_ai_rules()

    def _refresh_ai_rules(self):
        self.ai_rules_listbox.delete(0, tk.END)
        for idx, rule in enumerate(self.project.ai_profiles[0]["rules"]):
            self.ai_rules_listbox.insert(tk.END, f"[{idx + 1}] 만약 ({rule['condition']}) -> ({rule['action']})")

    def _add_ai_rule(self):
        self._push_undo()
        self.project.ai_profiles[0]["rules"].append({
            "condition": self.ai_cond_var.get(),
            "action": self.ai_act_var.get(),
        })
        self._refresh_ai_rules()
        self.status_var.set("새 AI 전략 규칙이 추가되었습니다.")

    def _save_ai_profile(self):
        self._push_undo()
        ai = self.project.ai_profiles[0]
        ai["archetype"] = self.ai_archetype_var.get()
        ai["aggression"] = int(self.ai_agg_var.get())
        ai["defense"] = int(self.ai_def_var.get())
        ai["expansion"] = int(self.ai_exp_var.get())
        ai["use_counter_units"] = self.ai_counter_var.get()
        ai["dynamic_scout_reaction"] = self.ai_scout_var.get()
        ai["multi_prong_harass"] = self.ai_harass_var.get()
        self.status_var.set("고급 컴퓨터 AI 설정이 저장되었습니다.")

    def _init_engine_tab(self):
        frame = ttk.LabelFrame(self.tab_engine, text="x86 게임 엔진 확장 플러그인 설정 (SCRE_Engine.dll)", padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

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
            "start_workers": tk.IntVar(value=ext["start_workers"]),
        }
        self.ext_bools = {
            "multi_building_production": tk.BooleanVar(value=ext["multi_building_production"]),
            "auto_worker_mine": tk.BooleanVar(value=ext["auto_worker_mine"]),
            "auto_production": tk.BooleanVar(value=ext["auto_production"]),
            "auto_research": tk.BooleanVar(value=ext["auto_research"]),
        }

        num_items = [
            ("최대 인구수 상한 (기본 200 -> 300, 400 등 자유 설정):", "max_supply"),
            ("부대 선택 인원 제한 (기본 12 -> 최대 255 확장):", "max_selection_limit"),
            ("생산 대기열 슬롯 수 (기본 5 -> 최대 15):", "production_queue_size"),
            ("일꾼 1회 미네랄 채취량 (기본 8):", "mineral_gather_amount"),
            ("일꾼 1회 가스 채취량 (기본 8):", "gas_gather_amount"),
            ("전체 생산/건설 속도 배율 (%, 기본 100):", "global_build_speed_percent"),
            ("게임 시작 시 보유 미네랄 (기본 50):", "start_minerals"),
            ("게임 시작 시 보유 가스 (기본 0):", "start_gas"),
            ("게임 시작 시 일꾼 수 (기본 4):", "start_workers"),
        ]
        for r, (lbl, k) in enumerate(num_items):
            ttk.Label(frame, text=lbl).grid(row=r, column=0, sticky=tk.W, pady=4, padx=6)
            ttk.Entry(frame, textvariable=self.ext_vars[k], width=16).grid(row=r, column=1, sticky=tk.W, pady=4)

        bool_items = [
            ("여러 건물 동시 선택 및 통합 생산 명령 활성화", "multi_building_production"),
            ("게임 시작 및 생산 완료 시 일꾼 자동 자원 채취", "auto_worker_mine"),
            ("지정 건물 자동 반복 생산 기능 활성화", "auto_production"),
            ("자동 연구 및 자동 업그레이드 시스템 활성화", "auto_research"),
        ]
        for idx, (lbl, k) in enumerate(bool_items):
            ttk.Checkbutton(frame, text=lbl, variable=self.ext_bools[k]).grid(
                row=len(num_items) + idx, column=0, columnspan=2, sticky=tk.W, pady=3, padx=6
            )

        ttk.Button(frame, text="엔진 확장 설정 적용", command=self._save_engine_ext).grid(
            row=len(num_items) + len(bool_items), column=0, sticky=tk.W, pady=12, padx=6
        )

    def _save_engine_ext(self):
        self._push_undo()
        for k, var in self.ext_vars.items():
            self.project.engine_extensions[k] = var.get()
        for k, var in self.ext_bools.items():
            self.project.engine_extensions[k] = var.get()
        self.status_var.set("편의성 및 x86 게임 엔진 확장 설정이 저장되었습니다.")

    def _init_resources_tab(self):
        frame = ttk.LabelFrame(self.tab_resources, text="유닛 슬롯 확장 (228개 돌파) 및 신규 종족 구조 관리", padding=12)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="코스모나시(Cosmonarchy)급 대규모 개조를 위해 기존 228개 유닛 테이블 외에 확장 슬롯을 동적 할당합니다.",
        ).pack(anchor=tk.W, pady=(0, 8))

        self.ext_unit_listbox = tk.Listbox(frame, height=10)
        self.ext_unit_listbox.pack(fill=tk.X, pady=4)

        row = ttk.Frame(frame)
        row.pack(fill=tk.X, pady=6)
        self.new_ext_name = tk.StringVar(value="신규 커스텀 유닛 #1")
        ttk.Entry(row, textvariable=self.new_ext_name, width=30).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(row, text="+ 확장 유닛 슬롯 추가 (ID 228+)", command=self._add_extended_unit).pack(side=tk.LEFT)

    def _add_extended_unit(self):
        self._push_undo()
        new_id = 228 + len(self.project.extended_units)
        name = self.new_ext_name.get().strip() or f"확장 유닛 #{new_id}"
        self.project.extended_units.append({"id": new_id, "name": name, "hp": 150, "mineral_cost": 100})
        self.ext_unit_listbox.insert(tk.END, f"[확장 ID {new_id}] {name} (HP: 150, 미네랄: 100)")
        self.status_var.set(f"확장 유닛 슬롯 #{new_id} ({name})가 추가되었습니다.")

    def _build_status_bar(self):
        self.status_var = tk.StringVar(value="준비 완료 - StarCraft Revolution Editor (1.16.1)")
        bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(8, 4))
        bar.pack(side=tk.BOTTOM, fill=tk.X)

    def _refresh_all_views(self):
        self._refresh_unit_list()
        self._load_weapon_fields()
        self._load_upg_fields()
        self._refresh_ai_rules()

    def new_project(self):
        self._push_undo()
        self.project = ModProject("새_스타크래프트_모드")
        self.baseline_snapshot = self._snapshot()
        self._refresh_all_views()
        self.status_var.set("신규 모드 프로젝트가 초기화되었습니다.")

    def open_project(self):
        path = filedialog.askopenfilename(title="모드 프로젝트 열기", filetypes=[("Project JSON", "project.json"), ("All Files", "*.*")])
        if not path:
            return
        self.project = ModProject.load(path)
        self.baseline_snapshot = self._snapshot()
        self._refresh_all_views()
        self.status_var.set(f"프로젝트 불러오기 완료: {self.project.name}")

    def clone_project(self):
        self.project.name = f"{self.project.name}_복제본"
        self.project.project_path = os.path.join(self.project.base_dir, self.project.name.replace(" ", "_"))
        saved = self.project.save()
        messagebox.showinfo("복제 완료", f"프로젝트가 복제되어 저장되었습니다:\n{saved}")

    def import_game_data(self):
        folder = filedialog.askdirectory(title="원본 1.16.1 데이터(arr/rez)가 있는 폴더 선택")
        if not folder:
            return
        try:
            loaded = self.project.import_from_game_dir(folder)
            if not loaded:
                messagebox.showwarning("파일 없음", "선택한 폴더에서 units.dat, weapons.dat 또는 stat_txt.tbl을 찾지 못했습니다.")
                return
            self._refresh_all_views()
            messagebox.showinfo("추출 로드 완료", f"다음 원본 데이터 파일을 성공적으로 불러왔습니다:\n{', '.join(loaded)}")
        except Exception as exc:
            messagebox.showerror("로드 오류", str(exc))

    def save_project(self):
        path = self.project.save()
        self.status_var.set(f"프로젝트 저장 및 자동 백업 완료: {path}")

    def run_validation(self):
        warnings = self.project.validate()
        if not warnings:
            messagebox.showinfo("검증 통과", "데이터 충돌이나 잘못된 설정이 발견되지 않았습니다!")
        else:
            messagebox.showwarning("데이터 검증 경고", "\n".join(warnings))

    def show_diff_dialog(self):
        base = json.loads(self.baseline_snapshot)
        diffs = []
        for idx in range(228):
            old_hp = base["units_data"]["hit_points"][idx] // 256
            new_hp = self.project.units_data["hit_points"][idx] // 256
            if old_hp != new_hp:
                diffs.append(f"유닛 #{idx} ({self.project.tbl_strings[idx + 1]}): 체력 {old_hp} -> {new_hp}")
        if base["engine_extensions"] != self.project.engine_extensions:
            diffs.append(f"엔진 확장 설정 변경됨: 최대 인구수 {self.project.engine_extensions['max_supply']}")
        msg = "\n".join(diffs) if diffs else "초기 상태와 비교하여 변경된 항목이 없습니다."
        messagebox.showinfo("수정 전후 데이터 비교", msg)

    def build_mod(self):
        warnings = self.project.validate()
        if warnings:
            if not messagebox.askyesno("경고 무시 및 빌드", "다음 경고가 있습니다. 계속 빌드할까요?\n\n" + "\n".join(warnings)):
                return
        self.project.save()
        builder = ModBuilder(self.project)
        build_dir, zip_path = builder.build()
        self.status_var.set(f"빌드 성공! 배포 ZIP 생성됨: {zip_path}")
        messagebox.showinfo(
            "원클릭 모드 빌드 완료",
            f"실제 1.16.1 바이너리(.dat/.tbl) 및 엔진 플러그인 설정이 빌드되었습니다.\n\n"
            f"- 빌드 폴더: {build_dir}\n"
            f"- 배포용 ZIP: {zip_path}",
        )

    def launch_game(self):
        self.build_mod()
        launcher = "SCRE_Launcher.exe"
        if os.path.exists(launcher):
            subprocess.Popen([launcher])
            self.status_var.set("SCRE_Launcher.exe를 통해 스타크래프트 1.16.1을 실행했습니다.")
        else:
            messagebox.showinfo(
                "실행 안내",
                "빌드된 파일과 함께 GitHub Actions에서 빌드된 SCRE_Launcher.exe 및 SCRE_Engine.dll을\n"
                "보유 중인 스타크래프트 1.16.1 폴더에 넣고 SCRE_Launcher.exe를 실행하세요.",
            )
