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
