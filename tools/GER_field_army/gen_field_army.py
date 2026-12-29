# -*- coding: utf-8 -*-
"""
人民红军战区机制 · 多军区 GUI（AOR）· 11.28 策划案

按 docs/red_army_warzone/人民红军战区机制_11.28.docx：
  - 四个军区 tag：GER 中央（东+南）、HAN 北部、RHI 西部（含鲁尔）、WUR 西南
  - 每个军区一套 MIL_* 变量：军区武装人力、军区等级、建设度、野战军存量、下放槽位
  - 开局固定 60k 军区武装；月增长按等级 30/40/50/55k
  - 军区等级 lv1-4：野战军上限 12/18/25/30，军区武装上限 150/300/400/500k
    到达等级给加成：lv1 4 工人旅；lv2 +40k 人力 +7 工人旅；
                  lv3 +50k 人力 +5 正规师；lv4 +60k 人力 +6 正规师
  - 建设度 100% 升一级（西南军区固定，不升级）
  - 无产阶级组织度：lv1/2/3 建设度 +30/50/70%；lv4 直接升一级；
    初始建设度 2%，组织度 lv4/3/2 额外 +5/3/2 点初始建设度
  - 转换只扣军区武装人力；下放/解散/整编同前

生成：
  history/units/MIL_warzone_templates.txt
  common/scripted_effects/MIL_warzone_effects.txt
  common/scripted_guis/MIL_warzone.txt
  interface/MIL_warzone.gui
  localisation/simp_chinese/gui/MIL_warzone_l_simp_chinese.yml
  common/on_actions/MIL_warzone_on_actions.txt
"""

from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# 数据
# ---------------------------------------------------------------------------

COSTS = {
    "reg": {"men": 11350, "k": "11.35", "tpl": "野战军·正规师", "tpl_id": 1, "loc": "正规师"},
    "worker": {"men": 7050, "k": "7.05", "tpl": "野战军·工人旅", "tpl_id": 2, "loc": "工人旅"},
}

# 11.28 等级表
LEVELS = {
    1: {"army_cap": 12, "mp_cap": 150000, "monthly": 30000,
        "reward_mp": 0, "reward_reg": 0, "reward_worker": 4},
    2: {"army_cap": 18, "mp_cap": 300000, "monthly": 40000,
        "reward_mp": 40000, "reward_reg": 0, "reward_worker": 7},
    3: {"army_cap": 25, "mp_cap": 400000, "monthly": 50000,
        "reward_mp": 50000, "reward_reg": 5, "reward_worker": 0},
    4: {"army_cap": 30, "mp_cap": 500000, "monthly": 55000,
        "reward_mp": 60000, "reward_reg": 6, "reward_worker": 0},
}

START_MP = 60000
BUILD_COST_MP = 10000
BUILD_COST_PP = 25
BUILD_GAIN_BASE = 10          # 每次扩建 +10 点建设度
SLOTS = list(range(1001, 1009))

STATE_INFO = {
    64: ("勃兰登堡", 375), 62: ("波美拉尼亚", 3340), 66: ("下西里西亚", 9570),
    5: ("东普鲁士", 11386), 65: ("萨克森", 514), 53: ("上巴伐利亚", 532),
    59: ("汉诺威", 6325), 838: ("汉堡", 9347), 61: ("梅克伦堡", 11276),
    56: ("威悉-埃姆斯", 11360), 58: ("石勒苏益格-荷尔斯泰因", 3231),
    57: ("威斯特法伦", 495), 854: ("明斯特", 6535), 1115: ("利珀", 13376),
    1101: ("莱茵黑森", 11547),
    52: ("符腾堡", 708), 837: ("北符腾堡", 11499), 841: ("南符腾堡", 6934),
}

DISTRICTS = [
    {"tag": "GER", "title": "中央军区 · 东部与南部", "org_bonus": 1, "construction_fixed": 0,
     "states": [64, 62, 66, 5, 65, 53]},
    {"tag": "HAN", "title": "北部军区", "org_bonus": 0, "construction_fixed": 0,
     "states": [59, 838, 61, 56, 58]},
    {"tag": "RHI", "title": "西部军区（含鲁尔）", "org_bonus": 0, "construction_fixed": 0,
     "states": [57, 854, 1115, 1101]},
    {"tag": "WUR", "title": "西南军区", "org_bonus": 0, "construction_fixed": 1,
     "states": [52, 837, 841]},
]

# 内战划州用：每个军区的完整州范围（按 GER_region_game 的 16 区映射展开）
DISTRICT_FULL_STATES = {
    "HAN": [56, 853, 866, 59, 1108, 1112, 1116, 1117, 1132,
            58, 838, 839, 855, 862, 1043, 1113, 1125, 61, 1110],
    "RHI": [42, 836, 850, 1101, 1118, 1119, 57, 51, 859, 854, 1115],
    "WUR": [50, 837, 841, 860],
}

DISTRICT_BY_TAG = {d["tag"]: d for d in DISTRICTS}
OTHER_DISTRICTS = [d for d in DISTRICTS if d["tag"] != "GER"]
ALL_STATES = [sid for d in DISTRICTS for sid in d["states"]]


def write_text(rel_path, text):
    path = MOD_ROOT / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.rstrip() + "\n")
    print("wrote", rel_path)


def write_loc(rel_path, text):
    path = MOD_ROOT / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text.rstrip() + "\n")
    print("wrote", rel_path)


# ---------------------------------------------------------------------------
# 模板
# ---------------------------------------------------------------------------

TEMPLATE_REG = """division_template = {
    name = "野战军·正规师"
    division_names_group = AOR_GEN_INF
    regiments = {
        infantry = { x = 0 y = 0 }
        infantry = { x = 0 y = 1 }
        infantry = { x = 0 y = 2 }
        infantry = { x = 1 y = 0 }
        infantry = { x = 1 y = 1 }
        infantry = { x = 1 y = 2 }
        infantry = { x = 2 y = 0 }
        infantry = { x = 2 y = 1 }
        infantry = { x = 2 y = 2 }
        artillery_brigade = { x = 3 y = 0 }
    }
    support = {
        recon = { x = 0 y = 0 }
        artillery = { x = 0 y = 1 }
        engineer = { x = 0 y = 2 }
        Machine_gun = { x = 0 y = 3 }
        field_hospital = { x = 0 y = 4 }
    }
}"""

TEMPLATE_WORKER = """division_template = {
    name = "野战军·工人旅"
    division_names_group = AOR_GEN_INF
    regiments = {
        infantry = { x = 0 y = 0 }
        infantry = { x = 0 y = 1 }
        infantry = { x = 0 y = 2 }
        infantry = { x = 1 y = 0 }
        infantry = { x = 1 y = 1 }
        infantry = { x = 1 y = 2 }
    }
    support = {
        engineer = { x = 0 y = 0 }
        Machine_gun = { x = 0 y = 1 }
        military_police = { x = 0 y = 2 }
    }
}"""


def gen_templates():
    return "\n\n".join([TEMPLATE_REG, TEMPLATE_WORKER])


# ---------------------------------------------------------------------------
# scripted_effects
# ---------------------------------------------------------------------------

def gen_apply_level():
    lines = []
    lines.append("# 应用当前等级的：上限、月增长、到达等级奖励。由 init / 升级调用。")
    lines.append("MIL_apply_level = {")
    for lvl in (1, 2, 3, 4):
        data = LEVELS[lvl]
        kw = "if" if lvl == 1 else "else_if"
        lines.append(f"    {kw} = {{")
        lines.append(f"        limit = {{ check_variable = {{ MIL_level = {lvl} }} }}")
        lines.append(f"        set_variable = {{ MIL_army_cap = {data['army_cap']} }}")
        lines.append(f"        set_variable = {{ MIL_mp_cap = {data['mp_cap']} }}")
        lines.append(f"        set_variable = {{ MIL_monthly = {data['monthly']} }}")
        if data["reward_mp"]:
            lines.append(f"        add_to_variable = {{ MIL_mp = {data['reward_mp']} }}")
        if data["reward_reg"]:
            lines.append(f"        add_to_variable = {{ MIL_regular = {data['reward_reg']} }}")
        if data["reward_worker"]:
            lines.append(f"        add_to_variable = {{ MIL_worker = {data['reward_worker']} }}")
        lines.append("    }")
    lines.append("    if = {")
    lines.append("        limit = { check_variable = { MIL_mp > MIL_mp_cap } }")
    lines.append("        set_variable = { MIL_mp = MIL_mp_cap }")
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def gen_init():
    lines = []
    lines.append("MIL_init = {")
    lines.append("    if = {")
    lines.append("        limit = {")
    lines.append("            NOT = { has_country_flag = MIL_initialized }")
    lines.append("            OR = {")
    for d in DISTRICTS:
        lines.append(f"                tag = {d['tag']}")
    lines.append("            }")
    lines.append("        }")
    lines.append("")
    lines.append("        # ---- 模板 ----")
    lines.append("        if = {")
    lines.append("            limit = {")
    lines.append("                NOT = { has_country_flag = MIL_templates_loaded }")
    lines.append('                NOT = { has_template = "野战军·正规师" }')
    lines.append('                NOT = { has_template = "野战军·工人旅" }')
    lines.append("            }")
    lines.append('            load_oob = "MIL_warzone_templates"')
    lines.append("            set_country_flag = MIL_templates_loaded")
    lines.append("        }")
    lines.append("        if = {")
    lines.append('            limit = { has_template = "野战军·正规师" }')
    lines.append('            set_division_template_lock = { division_template = "野战军·正规师" is_locked = yes }')
    lines.append("        }")
    lines.append("        if = {")
    lines.append('            limit = { has_template = "野战军·工人旅" }')
    lines.append('            set_division_template_lock = { division_template = "野战军·工人旅" is_locked = yes }')
    lines.append("        }")
    for _tpl in ["国防军步兵师", "骑兵旅", "国土防卫旅", "柏林警卫团", "cavalery division"]:
        lines.append("        if = {")
        lines.append(f"            limit = {{ tag = GER has_template = \"{_tpl}\" }}")
        lines.append(f'            set_division_template_lock = {{ division_template = "{_tpl}" is_locked = yes }}')
        lines.append("        }")
    lines.append("")
    lines.append("        # ---- 各军区差异 ----")
    for i, d in enumerate(DISTRICTS):
        kw = "if" if i == 0 else "else_if"
        lines.append(f"        {kw} = {{")
        lines.append(f"            limit = {{ tag = {d['tag']} }}")
        lines.append(f"            set_variable = {{ MIL_org_bonus = {d['org_bonus']} }}")
        lines.append(f"            set_variable = {{ MIL_construction_fixed = {d['construction_fixed']} }}")
        lines.append("        }")
    lines.append("")
    lines.append("        # ---- 常数 ----")
    lines.append(f"        set_variable = {{ MIL_cost_reg = {COSTS['reg']['men']} }}")
    lines.append(f"        set_variable = {{ MIL_cost_worker = {COSTS['worker']['men']} }}")
    lines.append(f"        set_variable = {{ MIL_cost_reg_k = {COSTS['reg']['k']} }}")
    lines.append(f"        set_variable = {{ MIL_cost_worker_k = {COSTS['worker']['k']} }}")
    lines.append("")
    lines.append("        # ---- 开局：固定 60k 人力、lv1、建设度 2% ----")
    lines.append(f"        set_variable = {{ MIL_mp = {START_MP} }}")
    lines.append("        set_variable = { MIL_regular = 0 }")
    lines.append("        set_variable = { MIL_worker = 0 }")
    lines.append("        set_variable = { MIL_level = 1 }")
    lines.append("        set_variable = { MIL_construction = 2 }")
    lines.append(f"        set_variable = {{ MIL_construction_gain = {BUILD_GAIN_BASE} }}")
    lines.append("")
    lines.append("        # ---- 无产阶级组织度（只给中央军区） ----")
    lines.append("        if = {")
    lines.append("            limit = { check_variable = { MIL_org_bonus = 1 } has_variable = GER_socialization_organization_level }")
    lines.append("            if = {")
    lines.append("                limit = { check_variable = { GER_socialization_organization_level > 3.99 } }")
    lines.append("                add_to_variable = { MIL_construction = 5 }")
    lines.append("                set_country_flag = MIL_org4_pending")
    lines.append("            }")
    lines.append("            else_if = {")
    lines.append("                limit = { check_variable = { GER_socialization_organization_level > 2.99 } }")
    lines.append("                add_to_variable = { MIL_construction = 3 }")
    lines.append("                set_variable = { MIL_construction_gain = 17 }")
    lines.append("            }")
    lines.append("            else_if = {")
    lines.append("                limit = { check_variable = { GER_socialization_organization_level > 1.99 } }")
    lines.append("                add_to_variable = { MIL_construction = 2 }")
    lines.append("                set_variable = { MIL_construction_gain = 15 }")
    lines.append("            }")
    lines.append("            else_if = {")
    lines.append("                limit = { check_variable = { GER_socialization_organization_level > 0.99 } }")
    lines.append("                set_variable = { MIL_construction_gain = 13 }")
    lines.append("            }")
    lines.append("        }")
    lines.append("")
    lines.append("        # ---- 应用 lv1（4 工人旅），组织度 lv4 直接再升一级 ----")
    lines.append("        MIL_apply_level = yes")
    lines.append("        if = {")
    lines.append("            limit = { has_country_flag = MIL_org4_pending check_variable = { MIL_level < 4 } }")
    lines.append("            clr_country_flag = MIL_org4_pending")
    lines.append("            add_to_variable = { MIL_level = 1 }")
    lines.append("            MIL_apply_level = yes")
    lines.append("            set_country_flag = MIL_org4_applied")
    lines.append("        }")
    lines.append("")
    lines.append("        # ---- 槽位 ----")
    lines.append("        set_variable = { MIL_active_reg = 0 }")
    lines.append("        set_variable = { MIL_active_worker = 0 }")
    lines.append("        set_variable = { MIL_used = 0 }")
    lines.append("        set_variable = { MIL_mpk = 0 }")
    lines.append("        set_variable = { MIL_mp_cap_k = 0 }")
    lines.append("        set_variable = { MIL_army_total = 0 }")
    for slot in SLOTS:
        lines.append(f"        set_variable = {{ MIL_alive_{slot} = 0 }}")
        lines.append(f"        set_variable = {{ MIL_tpl_{slot} = 0 }}")
    lines.append("")
    lines.append("        set_country_flag = MIL_initialized")
    lines.append("        MIL_mp_sync = yes")
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def gen_sync():
    lines = []
    lines.append("MIL_mp_sync = {")
    lines.append("    set_variable = { MIL_mpk = MIL_mp }")
    lines.append("    divide_variable = { MIL_mpk = 1000 }")
    lines.append("    set_variable = { MIL_mp_cap_k = MIL_mp_cap }")
    lines.append("    divide_variable = { MIL_mp_cap_k = 1000 }")
    lines.append("    set_variable = { MIL_active_reg = 0 }")
    lines.append("    set_variable = { MIL_active_worker = 0 }")
    lines.append("    set_variable = { MIL_used = 0 }")
    for slot in SLOTS:
        lines.append("    if = {")
        lines.append(f"        limit = {{ check_variable = {{ MIL_alive_{slot} = 1 }} }}")
        lines.append("        add_to_variable = { MIL_used = 1 }")
        lines.append("        if = {")
        lines.append(f"            limit = {{ check_variable = {{ MIL_tpl_{slot} = 1 }} }}")
        lines.append("            add_to_variable = { MIL_active_reg = 1 }")
        lines.append("        }")
        lines.append("        else = {")
        lines.append("            add_to_variable = { MIL_active_worker = 1 }")
        lines.append("        }")
        lines.append("    }")
    lines.append("    set_variable = { MIL_army_total = MIL_regular }")
    lines.append("    add_to_variable = { MIL_army_total = MIL_worker }")
    lines.append("    add_to_variable = { MIL_army_total = MIL_active_reg }")
    lines.append("    add_to_variable = { MIL_army_total = MIL_active_worker }")
    lines.append("}")
    return "\n".join(lines)


def gen_convert(tpl):
    c = COSTS[tpl]
    stored = "regular" if tpl == "reg" else "worker"
    return f"""MIL_convert_{tpl} = {{
    if = {{
        limit = {{
            has_template = "{c['tpl']}"
            check_variable = {{ MIL_mp > {c['men'] - 0.01} }}
            check_variable = {{ MIL_army_total < MIL_army_cap }}
        }}
        subtract_from_variable = {{ MIL_mp = {c['men']} }}
        add_to_variable = {{ MIL_{stored} = 1 }}
        MIL_mp_sync = yes
    }}
}}"""


def gen_build():
    return f"""# 扩建：+{BUILD_GAIN_BASE} 点建设度（组织度会加成），满 100 升级
MIL_build = {{
    if = {{
        limit = {{
            check_variable = {{ MIL_construction_fixed = 0 }}
            check_variable = {{ MIL_level < 4 }}
            check_variable = {{ MIL_mp > {BUILD_COST_MP - 0.01} }}
            has_political_power > {BUILD_COST_PP - 0.01}
        }}
        subtract_from_variable = {{ MIL_mp = {BUILD_COST_MP} }}
        add_political_power = -{BUILD_COST_PP}
        add_to_variable = {{ MIL_construction = MIL_construction_gain }}
        if = {{
            limit = {{ check_variable = {{ MIL_construction > 99.99 }} }}
            subtract_from_variable = {{ MIL_construction = 100 }}
            add_to_variable = {{ MIL_level = 1 }}
            MIL_apply_level = yes
        }}
        MIL_mp_sync = yes
    }}
}}"""


def gen_deploy(state_id, tpl):
    c = COSTS[tpl]
    stored = "regular" if tpl == "reg" else "worker"
    prov = STATE_INFO[state_id][1]
    lines = []
    lines.append(f"# 下放 1 个{c['loc']}到 {state_id} 州（{prov} 省）")
    lines.append(f"MIL_deploy_{state_id}_{tpl} = {{")
    lines.append("    if = {")
    lines.append("        limit = {")
    lines.append(f"            check_variable = {{ MIL_{stored} > 0 }}")
    lines.append(f'            has_template = "{c["tpl"]}"')
    lines.append(f"            controls_state = {state_id}")
    lines.append("        }")
    for i, slot in enumerate(SLOTS):
        kw = "if" if i == 0 else "else_if"
        lines.append(f"        {kw} = {{")
        lines.append(f"            limit = {{ NOT = {{ check_variable = {{ MIL_alive_{slot} = 1 }} }} }}")
        lines.append(f"            subtract_from_variable = {{ MIL_{stored} = 1 }}")
        lines.append(f"            set_variable = {{ MIL_alive_{slot} = 1 }}")
        lines.append(f"            set_variable = {{ MIL_tpl_{slot} = {c['tpl_id']} }}")
        lines.append(f"            {state_id} = {{")
        lines.append("                create_unit = {")
        lines.append(f'                    division = "name = \\"\\" division_template = \\"{c["tpl"]}\\" start_experience_factor = 0.2 start_equipment_factor = 1"')
        lines.append("                    owner = ROOT")
        lines.append(f"                    prioritize_location = {prov}")
        lines.append(f"                    id = {slot}")
        lines.append("                }")
        lines.append("            }")
        lines.append("            MIL_mp_sync = yes")
        lines.append("        }")
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def gen_disband(tpl):
    c = COSTS[tpl]
    lines = []
    lines.append(f"# 解散 1 个已下放的{c['loc']}，人力回军区池")
    lines.append(f"MIL_disband_{tpl} = {{")
    for i, slot in enumerate(reversed(SLOTS)):
        kw = "if" if i == 0 else "else_if"
        lines.append(f"    {kw} = {{")
        lines.append("        limit = {")
        lines.append(f"            check_variable = {{ MIL_alive_{slot} = 1 }}")
        lines.append(f"            check_variable = {{ MIL_tpl_{slot} = {c['tpl_id']} }}")
        lines.append("        }")
        lines.append(f"        delete_unit = {{ id = {slot} disband = yes }}")
        lines.append(f"        add_manpower = -{c['men']}")
        lines.append(f"        add_to_variable = {{ MIL_mp = {c['men']} }}")
        lines.append(f"        set_variable = {{ MIL_alive_{slot} = 0 }}")
        lines.append(f"        set_variable = {{ MIL_tpl_{slot} = 0 }}")
        lines.append("    }")
    lines.append("    MIL_mp_sync = yes")
    lines.append("}")
    return "\n".join(lines)


def gen_consolidate():
    lines = []
    lines.append("MIL_consolidate = {")
    for slot in SLOTS:
        lines.append(f"    delete_unit = {{ id = {slot} }}")
    for slot in SLOTS:
        lines.append(f"    set_variable = {{ MIL_alive_{slot} = 0 }}")
        lines.append(f"    set_variable = {{ MIL_tpl_{slot} = 0 }}")
    lines.append("    MIL_mp_sync = yes")
    lines.append("}")
    return "\n".join(lines)


def gen_daily():
    return """# 每日：兜底初始化 + 同步；组织度变化时更新建设度加成/直接升级。
MIL_daily_tick = {
    MIL_init = yes
    if = {
        limit = { has_country_flag = MIL_initialized }
        if = {
            limit = { check_variable = { MIL_org_bonus = 1 } has_variable = GER_socialization_organization_level }
            if = {
                limit = { check_variable = { GER_socialization_organization_level > 3.99 } }
                set_variable = { MIL_construction_gain = 10 }
                if = {
                    limit = { NOT = { has_country_flag = MIL_org4_applied } check_variable = { MIL_level < 4 } }
                    set_country_flag = MIL_org4_applied
                    add_to_variable = { MIL_level = 1 }
                    MIL_apply_level = yes
                }
            }
            else_if = {
                limit = { check_variable = { GER_socialization_organization_level > 2.99 } }
                set_variable = { MIL_construction_gain = 17 }
            }
            else_if = {
                limit = { check_variable = { GER_socialization_organization_level > 1.99 } }
                set_variable = { MIL_construction_gain = 15 }
            }
            else_if = {
                limit = { check_variable = { GER_socialization_organization_level > 0.99 } }
                set_variable = { MIL_construction_gain = 13 }
            }
            else = {
                set_variable = { MIL_construction_gain = 10 }
            }
        }
        MIL_mp_sync = yes
    }
}"""


def gen_monthly():
    return """# 每月：按等级加军区武装人力，封顶；AI 每月跑一次。
MIL_monthly_tick = {
    MIL_init = yes
    if = {
        limit = { has_country_flag = MIL_initialized }
        add_to_variable = { MIL_mp = MIL_monthly }
        if = {
            limit = { check_variable = { MIL_mp > MIL_mp_cap } }
            set_variable = { MIL_mp = MIL_mp_cap }
        }
        if = {
            limit = { is_ai = yes num_of_controlled_states > 0 }
            MIL_ai_tick = yes
        }
        MIL_mp_sync = yes
    }
}"""


def gen_ai():
    lines = []
    lines.append("MIL_ai_tick = {")
    lines.append("    if = {")
    lines.append("        limit = {")
    lines.append("            check_variable = { MIL_mp > 29999.99 }")
    lines.append("            check_variable = { MIL_army_total < MIL_army_cap }")
    lines.append("        }")
    lines.append("        MIL_convert_reg = yes")
    lines.append("    }")
    lines.append("    if = {")
    lines.append("        limit = { check_variable = { MIL_regular > 0 } has_war = yes }")
    for i, d in enumerate(DISTRICTS):
        kw = "if" if i == 0 else "else_if"
        lines.append(f"        {kw} = {{")
        lines.append(f"            limit = {{ tag = {d['tag']} }}")
        lines.append(f"            MIL_deploy_{d['states'][0]}_reg = yes")
        lines.append("        }")
    lines.append("    }")
    lines.append("    if = {")
    lines.append("        limit = { check_variable = { MIL_worker > 0 } has_war = yes }")
    for i, d in enumerate(DISTRICTS):
        kw = "if" if i == 0 else "else_if"
        second = d["states"][1] if len(d["states"]) > 1 else d["states"][0]
        lines.append(f"        {kw} = {{")
        lines.append(f"            limit = {{ tag = {d['tag']} }}")
        lines.append(f"            MIL_deploy_{second}_worker = yes")
        lines.append("        }")
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def gen_reset():
    lines = []
    lines.append("# 调试/重测：effect GER MIL_reset")
    lines.append("MIL_reset = {")
    lines.append("    clr_country_flag = MIL_initialized")
    lines.append("    clr_country_flag = MIL_org4_pending")
    lines.append("    clr_country_flag = MIL_org4_applied")
    for tag in ("HAN", "RHI", "WUR"):
        lines.append(f"    clr_country_flag = MIL_setup_{tag}")
    for slot in SLOTS:
        lines.append(f"    delete_unit = {{ id = {slot} }}")
        lines.append(f"    clear_variable = MIL_alive_{slot}")
        lines.append(f"    clear_variable = MIL_tpl_{slot}")
    for v in ("mp", "mpk", "mp_cap", "mp_cap_k", "level", "construction", "construction_gain",
              "construction_fixed", "monthly", "army_cap", "army_total",
              "regular", "worker", "active_reg", "active_worker", "used",
              "org_bonus", "cost_reg", "cost_worker", "cost_reg_k", "cost_worker_k"):
        lines.append(f"    clear_variable = MIL_{v}")
    lines.append("    MIL_init = yes")
    lines.append("}")
    lines.append("")
    lines.append("MIL_test_status = {")
    lines.append('    log = "MIL: level=[?MIL_level] mp=[?MIL_mp]/[?MIL_mp_cap] '
                 'construction=[?MIL_construction] army=[?MIL_army_total]/[?MIL_army_cap] '
                 'regular=[?MIL_regular] worker=[?MIL_worker]"')
    lines.append("}")
    return "\n".join(lines)


def gen_setup():
    lines = []
    lines.append("# 内战划州接口（GER 调）：把北部/西部/西南的完整州范围划给 HAN/RHI/WUR，")
    lines.append("# 并把它们释放成 GER 的傀儡；随后初始化它们的军区 GUI。")
    lines.append("# 内战的启动事件里调用一次即可：effect GER MIL_setup_districts")
    lines.append("# 如果内战里这三个 tag 是对立 tag、不是傀儡，把 release_puppet 换成")
    lines.append("# transfer_state + 阵营/关系处理。")
    lines.append("MIL_setup_districts = {")
    lines.append("    if = {")
    lines.append("        limit = { tag = GER }")
    for tag in ("HAN", "RHI", "WUR"):
        states = DISTRICT_FULL_STATES[tag]
        lines.append(f"        # ---- {tag} ----")
        lines.append("        if = {")
        lines.append(f"            limit = {{ NOT = {{ has_country_flag = MIL_setup_{tag} }} }}")
        for sid in states:
            lines.append(f"            {sid} = {{ add_core_of = {tag} }}")
        lines.append(f"            release_puppet = {tag}")
        lines.append(f"            {tag} = {{ MIL_init = yes }}")
        lines.append(f"            set_country_flag = MIL_setup_{tag}")
        lines.append("        }")
    lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def gen_support():
    """中央军区对其他军区的支援/划拨（从 GER 的 MIL_* 转到目标 tag）。"""
    lines = []
    for d in OTHER_DISTRICTS:
        tag = d["tag"]
        lines.append(f"# 支援 {tag}：GER 军区武装人力 → {tag} 军区武装人力（10K 一步）")
        lines.append(f"MIL_support_mp_{tag} = {{")
        lines.append("    if = {")
        lines.append(f"        limit = {{ country_exists = {tag} {tag} = {{ has_country_flag = MIL_initialized check_variable = {{ MIL_mp < MIL_mp_cap }} }} check_variable = {{ MIL_mp > 9999.99 }} }}")
        lines.append("        subtract_from_variable = { MIL_mp = 10000 }")
        lines.append(f"        {tag} = {{")
        lines.append("            add_to_variable = { MIL_mp = 10000 }")
        lines.append("            if = { limit = { check_variable = { MIL_mp > MIL_mp_cap } } set_variable = { MIL_mp = MIL_mp_cap } }")
        lines.append("            MIL_mp_sync = yes")
        lines.append("        }")
        lines.append("        MIL_mp_sync = yes")
        lines.append("    }")
        lines.append("}")
        for tpl, stored in (("reg", "regular"), ("worker", "worker")):
            lines.append(f"# 划拨 1 个{'正规师' if tpl == 'reg' else '工人旅'}给 {tag}")
            lines.append(f"MIL_support_{tpl}_{tag} = {{")
            lines.append("    if = {")
            lines.append(f"        limit = {{ country_exists = {tag} {tag} = {{ has_country_flag = MIL_initialized check_variable = {{ MIL_army_total < MIL_army_cap }} }} check_variable = {{ MIL_{stored} > 0 }} }}")
            lines.append(f"        subtract_from_variable = {{ MIL_{stored} = 1 }}")
            lines.append(f"        {tag} = {{")
            lines.append(f"            add_to_variable = {{ MIL_{stored} = 1 }}")
            lines.append("            MIL_mp_sync = yes")
            lines.append("        }")
            lines.append("        MIL_mp_sync = yes")
            lines.append("    }")
            lines.append("}")
    return "\n".join(lines)


def gen_effects():
    parts = []
    parts.append("""# ============================================================================
# 人民红军战区机制 · 多军区通用核心（11.28 等级版）
# 由 tools/GER_field_army/gen_field_army.py 生成，不要手改。
#
# 每个军区 tag 各自持有同一套 MIL_* 变量：
#   MIL_level / MIL_construction / MIL_construction_gain / MIL_construction_fixed
#   MIL_mp / MIL_mp_cap / MIL_monthly / MIL_army_cap / MIL_army_total
#   MIL_regular / MIL_worker（储存师数）
#   MIL_active_reg / MIL_active_worker / MIL_used
#   MIL_alive_<slot> / MIL_tpl_<slot>（1001-1008）
#
# 军区：GER 中央、HAN 北部、RHI 西部、WUR 西南（西南建设度固定，不升级）。
# ============================================================================""")
    parts.append(gen_apply_level())
    parts.append(gen_init())
    parts.append(gen_sync())
    parts.append(gen_convert("reg"))
    parts.append(gen_convert("worker"))
    parts.append(gen_build())
    for sid in ALL_STATES:
        for tpl in ("reg", "worker"):
            parts.append(gen_deploy(sid, tpl))
    for tpl in ("reg", "worker"):
        parts.append(gen_disband(tpl))
    parts.append(gen_consolidate())
    parts.append(gen_daily())
    parts.append(gen_monthly())
    parts.append(gen_ai())
    parts.append(gen_setup())
    parts.append(gen_support())
    parts.append(gen_reset())
    return "\n\n".join(parts)


# ---------------------------------------------------------------------------
# scripted_guis
# ---------------------------------------------------------------------------

def gen_gui_def(d):
    tag = d["tag"]
    lines = []
    lines.append(f"    # {d['title']}")
    lines.append(f"    MIL_warzone_{tag} = {{")
    lines.append("        context_type = player_context")
    lines.append(f'        window_name = "MIL_warzone_window_{tag}"')
    lines.append("        ai_enabled = { always = no }")
    lines.append("        visible = {")
    lines.append(f"            tag = {tag}")
    lines.append("            has_global_flag = AOR_GER_civil_war_started")
    lines.append("            has_country_flag = MIL_initialized")
    lines.append("            has_country_flag = MIL_open")
    lines.append("        }")
    lines.append("        triggers = {")
    lines.append("            MIL_btn_convert_reg_click_enabled = {")
    lines.append('                has_template = "野战军·正规师"')
    lines.append(f"                check_variable = {{ MIL_mp > {COSTS['reg']['men'] - 0.01} }}")
    lines.append("                check_variable = { MIL_army_total < MIL_army_cap }")
    lines.append("            }")
    lines.append("            MIL_btn_convert_worker_click_enabled = {")
    lines.append('                has_template = "野战军·工人旅"')
    lines.append(f"                check_variable = {{ MIL_mp > {COSTS['worker']['men'] - 0.01} }}")
    lines.append("                check_variable = { MIL_army_total < MIL_army_cap }")
    lines.append("            }")
    lines.append("            MIL_btn_build_click_enabled = {")
    lines.append("                check_variable = { MIL_construction_fixed = 0 }")
    lines.append("                check_variable = { MIL_level < 4 }")
    lines.append(f"                check_variable = {{ MIL_mp > {BUILD_COST_MP - 0.01} }}")
    lines.append(f"                has_political_power > {BUILD_COST_PP - 0.01}")
    lines.append("            }")
    for tpl in ("reg", "worker"):
        lines.append(f"            MIL_btn_disband_{tpl}_click_enabled = {{")
        lines.append(f"                check_variable = {{ MIL_active_{tpl} > 0 }}")
        lines.append("            }")
    lines.append("            MIL_btn_consolidate_click_enabled = {")
    lines.append("                check_variable = { MIL_used > 0 }")
    lines.append("            }")
    for sid in d["states"]:
        for tpl in ("reg", "worker"):
            stored = "regular" if tpl == "reg" else "worker"
            lines.append(f"            MIL_btn_{sid}_{tpl}_click_enabled = {{")
            lines.append('                has_template = "' + COSTS[tpl]["tpl"] + '"')
            lines.append(f"                check_variable = {{ MIL_{stored} > 0 }}")
            lines.append("                check_variable = { MIL_used < 8 }")
            lines.append(f"                controls_state = {sid}")
            lines.append("            }")
    lines.append("        }")
    lines.append("        effects = {")
    lines.append("            MIL_btn_convert_reg_click = { MIL_convert_reg = yes }")
    lines.append("            MIL_btn_convert_worker_click = { MIL_convert_worker = yes }")
    lines.append("            MIL_btn_build_click = { MIL_build = yes }")
    lines.append("            MIL_btn_disband_reg_click = { MIL_disband_reg = yes }")
    lines.append("            MIL_btn_disband_worker_click = { MIL_disband_worker = yes }")
    lines.append("            MIL_btn_consolidate_click = { MIL_consolidate = yes }")
    for sid in d["states"]:
        for tpl in ("reg", "worker"):
            lines.append(f"            MIL_btn_{sid}_{tpl}_click = {{ MIL_deploy_{sid}_{tpl} = yes }}")
    lines.append("        }")
    lines.append("    }")
    return "\n".join(lines)


def gen_scripted_gui():
    lines = []
    lines.append("# 由 tools/GER_field_army/gen_field_army.py 生成，不要手改。")
    lines.append("scripted_gui = {")
    lines.append("    MIL_warzone_button = {")
    lines.append("        context_type = player_context")
    lines.append('        window_name = "MIL_warzone_entry_bg"')
    lines.append('        parent_window_name = "MapmodesInterface_Ingame"')
    lines.append("        ai_enabled = { always = no }")
    lines.append("        # 内战爆发（1922.7.23）才出现，开局不显示")
    lines.append("        visible = { has_global_flag = AOR_GER_civil_war_started has_country_flag = MIL_initialized }")
    lines.append("        effects = {")
    lines.append("            MIL_warzone_button_click = {")
    lines.append("                if = {")
    lines.append("                    limit = { has_country_flag = MIL_open }")
    lines.append("                    clr_country_flag = MIL_open")
    lines.append("                }")
    lines.append("                else = {")
    lines.append("                    set_country_flag = MIL_open")
    lines.append("                    clr_country_flag = MIL_overview_open")
    lines.append("                    MIL_mp_sync = yes")
    lines.append("                }")
    lines.append("            }")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    for d in DISTRICTS:
        lines.append(gen_gui_def(d))
        lines.append("")
    lines.append(gen_overview_gui_def())
    lines.append("")
    lines.append("}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# interface
# ---------------------------------------------------------------------------

def gui_text(name, x, y, w, h, font, key, align="left", tooltip=None, ind=12):
    p = " " * ind
    out = []
    out.append(p + "instantTextboxType = {")
    out.append(p + f'    name = "{name}"')
    out.append(p + f"    position = {{ x = {x} y = {y} }}")
    out.append(p + f'    font = "{font}"')
    out.append(p + f'    text = "{key}"')
    out.append(p + f"    maxWidth = {w}")
    out.append(p + f"    maxHeight = {h}")
    out.append(p + f"    format = {align}")
    if tooltip:
        out.append(p + f'    pdx_tooltip = "{tooltip}"')
    out.append(p + "    alwaystransparent = yes")
    out.append(p + "}")
    return out


def gui_button(name, x, y, sprite, text_key=None, tooltip=None, font="hoi_16mbs", ind=12):
    p = " " * ind
    out = []
    out.append(p + "buttonType = {")
    out.append(p + f'    name = "{name}"')
    out.append(p + f"    position = {{ x = {x} y = {y} }}")
    out.append(p + f'    quadTextureSprite = "{sprite}"')
    if text_key:
        out.append(p + f'    buttonText = "{text_key}"')
        out.append(p + f'    buttonFont = "{font}"')
    if tooltip:
        out.append(p + f'    pdx_tooltip = "{tooltip}"')
    out.append(p + "    clicksound = click_default")
    out.append(p + "}")
    return out


def gen_window(d):
    tag = d["tag"]
    lines = []
    lines.append(f"    # {d['title']}")
    lines.append("    containerWindowType = {")
    lines.append(f'        name = "MIL_warzone_window_{tag}"')
    lines.append("        position = { x = 440 y = 46 }")
    lines.append("        size = { width = 760 height = 600 }")
    lines.append("        moveable = yes")
    lines.append('        background = { name = "window_bg" quadTextureSprite = "GFX_tiled_plain_bg" position = { x = 0 y = 0 } size = { width = 760 height = 600 } }')
    lines.append('        background = { name = "window_lined" quadTextureSprite = "GFX_tiled_plain_bg_lined" position = { x = 1 y = 1 } size = { width = 758 height = 598 } }')
    lines.append('        background = { name = "title_bg" quadTextureSprite = "GFX_GER_region_game_frame" position = { x = 16 y = 12 } size = { width = 728 height = 40 } }')
    lines.append('        background = { name = "panel_bg_left" quadTextureSprite = "GFX_GER_region_game_frame" position = { x = 16 y = 60 } size = { width = 360 height = 524 } }')
    lines.append('        background = { name = "panel_bg_right" quadTextureSprite = "GFX_GER_region_game_frame" position = { x = 384 y = 60 } size = { width = 360 height = 524 } }')
    lines += gui_text("MIL_title", 30, 22, 380, 26, "hoi_18mbs", f"MIL_title_{tag}", ind=8)
    lines += gui_text("MIL_subtitle", 396, 22, 334, 26, "hoi_16mbs", "MIL_subtitle", "right", ind=8)
    lines.append("        containerWindowType = {")
    lines.append('            name = "MIL_panel_left"')
    lines.append("            position = { x = 16 y = 60 }")
    lines.append("            size = { width = 360 height = 524 }")
    lines.append("            alwaystransparent = yes")
    lines += gui_text("MIL_value_level", 16, 10, 330, 26, "hoi_18mbs", "MIL_value_level")
    lines += gui_text("MIL_value_mp", 16, 40, 330, 30, "hoi_18mbs", "MIL_value_mp")
    lines += gui_text("MIL_value_monthly", 16, 76, 330, 24, "hoi_16mbs", "MIL_value_monthly")
    lines += gui_text("MIL_value_army", 16, 104, 330, 24, "hoi_16mbs", "MIL_value_army")
    lines += gui_text("MIL_value_store", 16, 132, 330, 24, "hoi_16mbs", "MIL_value_store")
    lines += gui_text("MIL_value_deployed", 16, 160, 330, 24, "hoi_16mbs", "MIL_value_deployed")
    lines += gui_button("MIL_btn_convert_reg", 16, 196, "GFX_button_148x34", "MIL_btn_convert_reg", "MIL_btn_convert_reg_tt")
    lines += gui_button("MIL_btn_convert_worker", 176, 196, "GFX_button_148x34", "MIL_btn_convert_worker", "MIL_btn_convert_worker_tt")
    lines += gui_button("MIL_btn_build", 16, 238, "GFX_button_148x34", "MIL_btn_build", "MIL_btn_build_tt")
    lines += gui_button("MIL_btn_disband_reg", 16, 280, "GFX_button_148x34", "MIL_btn_disband_reg", "MIL_btn_disband_reg_tt")
    lines += gui_button("MIL_btn_disband_worker", 176, 280, "GFX_button_148x34", "MIL_btn_disband_worker", "MIL_btn_disband_worker_tt")
    lines += gui_button("MIL_btn_consolidate", 16, 322, "GFX_button_148x34", "MIL_btn_consolidate", "MIL_btn_consolidate_tt")
    lines += gui_text("MIL_hint_left", 16, 366, 332, 150, "hoi_16mbs", "MIL_hint_left")
    lines.append("        }")
    lines.append("        containerWindowType = {")
    lines.append('            name = "MIL_panel_right"')
    lines.append("            position = { x = 384 y = 60 }")
    lines.append("            size = { width = 360 height = 524 }")
    lines.append("            alwaystransparent = yes")
    lines += gui_text("MIL_label_deploy", 16, 10, 330, 26, "hoi_18mbs", "MIL_label_deploy")
    for i, sid in enumerate(d["states"]):
        y = 48 + i * 40
        lines += gui_text(f"MIL_state_{sid}", 16, y + 7, 104, 24, "hoi_16mbs", f"MIL_state_{sid}")
        lines += gui_button(f"MIL_btn_{sid}_reg", 126, y, "GFX_button_94x31", "MIL_btn_reg", "MIL_btn_deploy_tt")
        lines += gui_button(f"MIL_btn_{sid}_worker", 226, y, "GFX_button_94x31", "MIL_btn_worker", "MIL_btn_deploy_tt")
    lines += gui_text("MIL_hint_right", 16, 300, 332, 200, "hoi_16mbs", "MIL_hint_right")
    lines.append("        }")
    lines.append("    }")
    return "\n".join(lines)


def gen_overview_window():
    lines = []
    lines.append("    # 其他军区总览（中央军区玩家用：查看/支援 HAN/RHI/WUR）")
    lines.append("    containerWindowType = {")
    lines.append('        name = "MIL_overview_window"')
    lines.append("        position = { x = 440 y = 120 }")
    lines.append("        size = { width = 760 height = 300 }")
    lines.append("        moveable = yes")
    lines.append('        background = { name = "window_bg" quadTextureSprite = "GFX_tiled_plain_bg" position = { x = 0 y = 0 } size = { width = 760 height = 300 } }')
    lines.append('        background = { name = "window_lined" quadTextureSprite = "GFX_tiled_plain_bg_lined" position = { x = 1 y = 1 } size = { width = 758 height = 298 } }')
    lines.append('        background = { name = "title_bg" quadTextureSprite = "GFX_GER_region_game_frame" position = { x = 16 y = 12 } size = { width = 728 height = 40 } }')
    lines += gui_text("MIL_overview_title", 30, 22, 380, 26, "hoi_18mbs", "MIL_overview_title", ind=8)
    lines += gui_text("MIL_overview_subtitle", 396, 22, 334, 26, "hoi_16mbs", "MIL_overview_subtitle", "right", ind=8)
    for i, d in enumerate(OTHER_DISTRICTS):
        tag = d["tag"]
        y = 70 + i * 64
        lines += gui_text(f"MIL_overview_name_{tag}", 20, y + 7, 100, 24, "hoi_18mbs", f"MIL_overview_name_{tag}")
        lines += gui_text(f"MIL_overview_stats1_{tag}", 120, y + 2, 320, 20, "hoi_16mbs", f"MIL_overview_stats1_{tag}")
        lines += gui_text(f"MIL_overview_stats2_{tag}", 120, y + 22, 320, 20, "hoi_16mbs", f"MIL_overview_stats2_{tag}")
        lines += gui_button(f"MIL_ov_mp_{tag}", 450, y + 8, "GFX_button_94x31", "MIL_ov_mp", f"MIL_ov_mp_tt", "hoi_16mbs")
        lines += gui_button(f"MIL_ov_reg_{tag}", 544, y + 8, "GFX_button_94x31", "MIL_ov_reg", f"MIL_ov_reg_tt", "hoi_16mbs")
        lines += gui_button(f"MIL_ov_worker_{tag}", 638, y + 8, "GFX_button_94x31", "MIL_ov_worker", f"MIL_ov_worker_tt", "hoi_16mbs")
    lines += gui_text("MIL_overview_hint", 20, 250, 720, 34, "hoi_16mbs", "MIL_overview_hint")
    lines.append("    }")
    return "\n".join(lines)


def gen_overview_gui_def():
    lines = []
    lines.append("    # 其他军区总览：入口 + 窗口（只给中央 GER 看）")
    lines.append("    MIL_overview_button = {")
    lines.append("        context_type = player_context")
    lines.append('        window_name = "MIL_overview_entry_bg"')
    lines.append('        parent_window_name = "MapmodesInterface_Ingame"')
    lines.append("        ai_enabled = { always = no }")
    lines.append("        visible = { tag = GER has_global_flag = AOR_GER_civil_war_started has_country_flag = MIL_initialized }")
    lines.append("        effects = {")
    lines.append("            MIL_overview_button_click = {")
    lines.append("                if = {")
    lines.append("                    limit = { has_country_flag = MIL_overview_open }")
    lines.append("                    clr_country_flag = MIL_overview_open")
    lines.append("                }")
    lines.append("                else = {")
    lines.append("                    set_country_flag = MIL_overview_open")
    lines.append("                    clr_country_flag = MIL_open")
    lines.append("                }")
    lines.append("            }")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    lines.append("    MIL_overview_gui = {")
    lines.append("        context_type = player_context")
    lines.append('        window_name = "MIL_overview_window"')
    lines.append("        ai_enabled = { always = no }")
    lines.append("        visible = {")
    lines.append("            tag = GER")
    lines.append("            has_global_flag = AOR_GER_civil_war_started")
    lines.append("            has_country_flag = MIL_initialized")
    lines.append("            has_country_flag = MIL_overview_open")
    lines.append("        }")
    lines.append("        triggers = {")
    for d in OTHER_DISTRICTS:
        tag = d["tag"]
        lines.append(f"            MIL_ov_mp_{tag}_click_enabled = {{")
        lines.append(f"                country_exists = {tag}")
        lines.append(f"                {tag} = {{ has_country_flag = MIL_initialized check_variable = {{ MIL_mp < MIL_mp_cap }} }}")
        lines.append("                check_variable = { MIL_mp > 9999.99 }")
        lines.append("            }")
        for tpl, stored in (("reg", "regular"), ("worker", "worker")):
            lines.append(f"            MIL_ov_{tpl}_{tag}_click_enabled = {{")
            lines.append(f"                country_exists = {tag}")
            lines.append(f"                {tag} = {{ has_country_flag = MIL_initialized check_variable = {{ MIL_army_total < MIL_army_cap }} }}")
            lines.append(f"                check_variable = {{ MIL_{stored} > 0 }}")
            lines.append("            }")
    lines.append("        }")
    lines.append("        effects = {")
    for d in OTHER_DISTRICTS:
        tag = d["tag"]
        lines.append(f"            MIL_ov_mp_{tag}_click = {{ MIL_support_mp_{tag} = yes }}")
        lines.append(f"            MIL_ov_reg_{tag}_click = {{ MIL_support_reg_{tag} = yes }}")
        lines.append(f"            MIL_ov_worker_{tag}_click = {{ MIL_support_worker_{tag} = yes }}")
    lines.append("        }")
    lines.append("    }")
    return "\n".join(lines)


def gen_gui():
    lines = []
    lines.append("# 由 tools/GER_field_army/gen_field_army.py 生成，不要手改。")
    lines.append("guiTypes = {")
    lines.append("    containerWindowType = {")
    lines.append('        name = "MIL_warzone_entry_bg"')
    lines.append("        # 挂在原版地图模式面板（MapmodesInterface_Ingame，左上角在屏幕 右-631 / 下-244）下：只在地图界面显示，开国策树等全屏界面时随面板隐藏（TNO 同法）")
    lines.append("        position = { x = 559 y = -334 }")
    lines.append("        size = { width = 72 height = 72 }")
    lines.append("        buttonType = {")
    lines.append('            name = "MIL_warzone_button"')
    lines.append('            quadTextureSprite = "GFX_AOR_map_btn_warzone"')
    lines.append("            position = { x = 0 y = 0 }")
    lines.append('            pdx_tooltip = "MIL_entry_tt"')
    lines.append("            clicksound = click_default")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    lines.append("    containerWindowType = {")
    lines.append('        name = "MIL_overview_entry_bg"')
    lines.append("        position = { x = 559 y = -404 }")
    lines.append("        size = { width = 72 height = 72 }")
    lines.append("        buttonType = {")
    lines.append('            name = "MIL_overview_button"')
    lines.append('            quadTextureSprite = "GFX_AOR_map_btn_overview"')
    lines.append("            position = { x = 0 y = 0 }")
    lines.append('            pdx_tooltip = "MIL_overview_entry_tt"')
    lines.append("            clicksound = click_default")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    for d in DISTRICTS:
        lines.append(gen_window(d))
        lines.append("")
    lines.append(gen_overview_window())
    lines.append("")
    lines.append("}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# localisation
# ---------------------------------------------------------------------------

def gen_loc():
    lines = []
    lines.append("l_simp_chinese:")
    lines.append(" # 由 tools/GER_field_army/gen_field_army.py 生成，不要手改。")
    lines.append(' MIL_entry_text: "军区"')
    lines.append(' MIL_entry_tt: "打开/关闭§Y军区§!：军区武装人力、野战军存量、下放与建设。"')
    for d in DISTRICTS:
        lines.append(f' MIL_title_{d["tag"]}: "{d["title"]}"')
    lines.append(' MIL_subtitle: "军区武装 / 野战军"')
    lines.append(' MIL_overview_entry_text: "军区总览"')
    lines.append(' MIL_overview_entry_tt: "打开/关闭§Y军区总览§!：查看/支援其他军区（北部 HAN、西部 RHI、西南 WUR）。"')
    lines.append(' MIL_overview_title: "其他军区"')
    lines.append(' MIL_overview_subtitle: "支援 / 划拨"')
    for d in OTHER_DISTRICTS:
        tag = d["tag"]
        short = {"HAN": "北部军区", "RHI": "西部军区", "WUR": "西南军区"}.get(tag, tag)
        lines.append(f' MIL_overview_name_{tag}: "{short}"')
        lines.append(f' MIL_overview_stats1_{tag}: "Lv.[?{tag}.MIL_level]  人力 §Y[?{tag}.MIL_mpk]K§!/[?{tag}.MIL_mp_cap_k]K"')
        lines.append(f' MIL_overview_stats2_{tag}: "野战军 §Y[?{tag}.MIL_army_total]§!/[?{tag}.MIL_army_cap]"')
    lines.append(' MIL_ov_mp: "支援10K"')
    lines.append(' MIL_ov_reg: "划拨正规"')
    lines.append(' MIL_ov_worker: "划拨工人"')
    lines.append(' MIL_overview_hint: "其他军区是独立 tag，玩家不直接操作它们的窗口；这里集中查看等级/人力/野战军，并从中央军区划资源过去。"')
    lines.append(' MIL_value_level: "军区 Lv.§Y[?MIL_level|0]§!　建设度 §Y[?MIL_construction|1]%§!"')
    lines.append(' MIL_value_mp: "军区武装 §Y[?MIL_mpk|1]K§! / §Y[?MIL_mp_cap_k|1]K§!"')
    lines.append(' MIL_value_monthly: "月增长 §G+[?MIL_monthly|0]§! 人"')
    lines.append(' MIL_value_army: "野战军 §Y[?MIL_army_total|0]§!/[?MIL_army_cap|0]（上限）"')
    lines.append(' MIL_value_store: "存量 正规 §Y[?MIL_regular|0]§! · 工人 §Y[?MIL_worker|0]§!"')
    lines.append(' MIL_value_deployed: "已下放 §Y[?MIL_used|0]§!/8"')
    lines.append(' MIL_btn_convert_reg: "转换正规师"')
    lines.append(' MIL_btn_convert_worker: "转换工人旅"')
    lines.append(' MIL_btn_build: "扩建 +[?MIL_construction_gain|0]"')
    lines.append(' MIL_btn_disband_reg: "解散 1 个正规师"')
    lines.append(' MIL_btn_disband_worker: "解散 1 个工人旅"')
    lines.append(' MIL_btn_consolidate: "整编清点"')
    lines.append(' MIL_label_deploy: "下放地点（点一次下放 1 个师）"')
    lines.append(' MIL_btn_reg: "正规师"')
    lines.append(' MIL_btn_worker: "工人旅"')
    lines.append("")
    lines.append(" # 州名")
    for sid in ALL_STATES:
        lines.append(f' MIL_state_{sid}: "{STATE_INFO[sid][0]}"')
    lines.append("")
    lines.append(" # 工具提示")
    lines.append(' MIL_btn_convert_reg_tt: "花 §Y[?MIL_cost_reg_k|2]K§! 军区武装人力，储存 1 个§Y野战军·正规师§!。\\n储存的师不占地图，等你在右侧「下放地点」下放。\\n野战军总数不能超过当前等级上限。"')
    lines.append(' MIL_btn_convert_worker_tt: "花 §Y[?MIL_cost_worker_k|2]K§! 军区武装人力，储存 1 个§Y野战军·工人旅§!。\\n储存的师不占地图，等你在右侧「下放地点」下放。\\n野战军总数不能超过当前等级上限。"')
    lines.append(' MIL_btn_build_tt: "扩建军区：消耗 §Y10000§! 军区武装人力 + §Y25§! 政治点数，建设度 §G+10§!点（组织度会提高）。\\n建设度到 §Y100%§! 时军区等级 +1，解锁更高的野战军/人力上限和月增长。\\n西南军区建设度固定，不能扩建。"')
    lines.append(' MIL_btn_disband_reg_tt: "解散 1 个已下放的正规师：\\n· 引擎按编制退人力/装备到国家池/库存\\n· 脚本把同额人力从国家池扣走，加回军区武装人力"')
    lines.append(' MIL_btn_disband_worker_tt: "解散 1 个已下放的工人旅：\\n· 引擎按编制退人力/装备到国家池/库存\\n· 脚本把同额人力从国家池扣走，加回军区武装人力"')
    lines.append(' MIL_btn_consolidate_tt: "§R整编清点：删掉本军区所有已下放的野战军师，不返还人力/装备。§!\\n\\n阵亡不会通知脚本；确认要清空时点一次。"')
    lines.append(' MIL_btn_deploy_tt: "从存量下放 1 个师到该州首府省。\\n下放不额外扣人力（转换时已经扣过），装备从国家库存出。"')
    lines.append(' MIL_ov_mp_tt: "从中央军区划 §Y10K§! 军区武装人力给该军区。\\n目标人力不能超过它的等级上限。"')
    lines.append(' MIL_ov_reg_tt: "从中央军区划 §Y1 个正规师§! 给该军区（计入对方存量）。\\n目标野战军不能超过它的等级上限。"')
    lines.append(' MIL_ov_worker_tt: "从中央军区划 §Y1 个工人旅§! 给该军区（计入对方存量）。\\n目标野战军不能超过它的等级上限。"')
    lines.append(' MIL_hint_left: "§H军区等级§!\\n· 开局 60K、Lv.1；建设度 100% 升级。\\n· Lv.1 给 4 工人旅；Lv.2 +40K 人力\\n  +7 工人旅；Lv.3 +50K +5 正规师；\\n  Lv.4 +60K +6 正规师。\\n· 升级还会提高野战军上限、人力上限、\\n  月增长（12/18/25/30、150/300/400/500K）。\\n· 西南军区建设度固定，不升级。"')
    lines.append(' MIL_hint_right: "§H下放§!\\n· 点州名旁的「正规师 / 工人旅」，\\n  从存量下放 1 个师到该州。\\n· 最多同时下放 8 个师；\\n  槽满了先解散或整编。\\n· 只有控制该州时按钮才可用。\\n· 野战军总数（存量+已下放）\\n  不能超过当前等级上限。"')
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# on_actions
# ---------------------------------------------------------------------------

def gen_on_actions():
    lines = []
    lines.append("# 由 tools/GER_field_army/gen_field_army.py 生成，不要手改。")
    lines.append("on_actions = {")
    lines.append("    on_startup = {")
    lines.append("        effect = {")
    lines.append("            every_country = {")
    lines.append("                limit = {")
    lines.append("                    OR = {")
    for d in DISTRICTS:
        lines.append(f"                        tag = {d['tag']}")
    lines.append("                    }")
    lines.append("                }")
    lines.append("                MIL_init = yes")
    lines.append("            }")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    for d in DISTRICTS:
        lines.append(f"    on_daily_{d['tag']} = {{")
        lines.append("        effect = { MIL_daily_tick = yes }")
        lines.append("    }")
    for d in DISTRICTS:
        lines.append(f"    on_monthly_{d['tag']} = {{")
        lines.append("        effect = { MIL_monthly_tick = yes }")
        lines.append("    }")
    lines.append("}")
    return "\n".join(lines)


def main():
    write_text("history/units/MIL_warzone_templates.txt", gen_templates())
    write_text("common/scripted_effects/MIL_warzone_effects.txt", gen_effects())
    write_text("common/scripted_guis/MIL_warzone.txt", gen_scripted_gui())
    write_text("interface/MIL_warzone.gui", gen_gui())
    write_loc("localisation/simp_chinese/gui/MIL_warzone_l_simp_chinese.yml", gen_loc())
    write_text("common/on_actions/MIL_warzone_on_actions.txt", gen_on_actions())


if __name__ == "__main__":
    main()
