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
