import os
import json
import zipfile
from typing import Tuple
from .project_manager import ModProject
from .dat_parser import (
    UNITS_PARSER,
    WEAPONS_PARSER,
    UPGRADES_PARSER,
    TECHDATA_PARSER,
    TblHandler,
)


class ModBuilder:
    def __init__(self, project: ModProject):
        self.project = project

    def build(self) -> Tuple[str, str]:
        build_dir = os.path.join(self.project.project_path, "build")
        arr_dir = os.path.join(build_dir, "arr")
        rez_dir = os.path.join(build_dir, "rez")
        os.makedirs(arr_dir, exist_ok=True)
        os.makedirs(rez_dir, exist_ok=True)

        with open(os.path.join(arr_dir, "units.dat"), "wb") as f:
            f.write(UNITS_PARSER.serialize(self.project.units_data))

        with open(os.path.join(arr_dir, "weapons.dat"), "wb") as f:
            f.write(WEAPONS_PARSER.serialize(self.project.weapons_data))

        with open(os.path.join(arr_dir, "upgrades.dat"), "wb") as f:
            f.write(UPGRADES_PARSER.serialize(self.project.upgrades_data))

        with open(os.path.join(arr_dir, "techdata.dat"), "wb") as f:
            f.write(TECHDATA_PARSER.serialize(self.project.techdata_data))

        with open(os.path.join(rez_dir, "stat_txt.tbl"), "wb") as f:
            f.write(TblHandler.serialize(self.project.tbl_strings))

        plugin_cfg = {
            "mod_name": self.project.name,
            "version": self.project.version,
            "engine_extensions": self.project.engine_extensions,
            "extended_units": self.project.extended_units,
            "ai_profiles": self.project.ai_profiles,
        }
        with open(os.path.join(build_dir, "scre_runtime.json"), "w", encoding="utf-8") as f:
            json.dump(plugin_cfg, f, ensure_ascii=False, indent=2)

        zip_filename = f"{self.project.name.replace(' ', '_')}_v{self.project.version}.zip"
        zip_path = os.path.join(self.project.project_path, zip_filename)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for root, _, files in os.walk(build_dir):
                for file in files:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, build_dir)
                    zf.write(full_path, rel_path)

        return build_dir, zip_path
