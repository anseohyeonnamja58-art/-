from editor.core.project_manager import ModProject
from editor.core.builder import ModBuilder

def create_sample_mod():
    proj = ModProject("샘플_코스모나시_확장모드")
    proj.units_data["hit_points"][0] = 65 * 256
    proj.units_data["armor"][0] = 2
    proj.weapons_data["damage_amount"][0] = 9
    proj.engine_extensions["max_supply"] = 400
    proj.engine_extensions["max_selection_limit"] = 36
    proj.engine_extensions["auto_worker_mine"] = True
    proj.engine_extensions["multi_building_production"] = True
    proj.save()
    builder = ModBuilder(proj)
    return builder.build()

if __name__ == "__main__":
    b_dir, z_path = create_sample_mod()
    print(f"샘플 모드 빌드 완료: {z_path}")
