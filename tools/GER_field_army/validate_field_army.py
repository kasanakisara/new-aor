# -*- coding: utf-8 -*-
"""AOR 军区（MIL_warzone）静态校验：括号、GUI 元素名、scripted_gui 绑定、localisation 键。

不依赖游戏本体，纯文本检查。运行：
  python tools/GER_field_army/validate_field_army.py
"""

import re
import sys
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[2]
EFFECT_FILE = MOD_ROOT / "common/scripted_effects/MIL_warzone_effects.txt"
GUI_FILE = MOD_ROOT / "common/scripted_guis/MIL_warzone.txt"
INTERFACE_FILE = MOD_ROOT / "interface/MIL_warzone.gui"
LOC_FILE = MOD_ROOT / "localisation/simp_chinese/gui/MIL_warzone_l_simp_chinese.yml"
ON_ACTION_FILE = MOD_ROOT / "common/on_actions/MIL_warzone_on_actions.txt"

# 这些 loc 键来自原版/共用文件，不在本文件里定义
EXTERNAL_LOC_KEYS = {"CLOSE", "ESCAPE"}

errors = []
warnings = []


def strip_comments(text):
    out = []
    for line in text.splitlines():
        # 去掉行内 # 注释（本文件里没有字符串内 # 的情况）
        idx = line.find("#")
        if idx >= 0:
            line = line[:idx]
        out.append(line)
    return "\n".join(out)


def check_braces(path):
    text = strip_comments(path.read_text(encoding="utf-8"))
    stack = []
    for i, ch in enumerate(text):
        if ch == "{":
            stack.append(i)
        elif ch == "}":
            if not stack:
                errors.append(f"{path.name}: 第 {text.count(chr(10), 0, i) + 1} 行多一个 }}")
                return
            stack.pop()
    if stack:
        line = text.count("\n", 0, stack[-1]) + 1
        errors.append(f"{path.name}: 未闭合的 {{ 从第 {line} 行开始")
    else:
        print(f"braces ok: {path.relative_to(MOD_ROOT)}")


def names_in_gui(text):
    """所有 name = "..." 的元素名"""
    return set(re.findall(r'^\s*name\s*=\s*"([^"]+)"', text, re.M))


def main():
    for p in (EFFECT_FILE, GUI_FILE, INTERFACE_FILE, ON_ACTION_FILE):
        check_braces(p)

    gui_text = INTERFACE_FILE.read_text(encoding="utf-8")
    gui_names = names_in_gui(gui_text)

    # --- 窗口/入口容器名 ---
    for window in re.findall(r'window_name\s*=\s*"([^"]+)"', GUI_FILE.read_text(encoding="utf-8")):
        if window not in gui_names:
            errors.append(f"scripted_gui window_name 引用了不存在的容器: {window}")

    # --- scripted_gui 绑定 ---
    sg_text = strip_comments(GUI_FILE.read_text(encoding="utf-8"))
    define_names = set(re.findall(r"^\s*([A-Za-z_0-9]+)\s*=\s*\{", sg_text, re.M))
    bound = set()
    for key in re.findall(r"^\s*([A-Za-z_0-9]+)\s*=\s*\{", sg_text, re.M):
        for suffix in ("_click_enabled", "_visible", "_click"):
            if key.endswith(suffix):
                base = key[: -len(suffix)]
                bound.add(base)
                if base not in gui_names:
                    errors.append(f"scripted_gui 绑定了 GUI 中不存在的元素: {key} -> {base}")
                break
    # 每个按钮至少被绑定一次？只检查按钮元素
    for name in sorted(gui_names):
        if name.startswith("MIL_btn_") and name not in bound:
            warnings.append(f"按钮未被 scripted_gui 绑定: {name}")

    # --- 脚本效果调用是否存在（排除 scripted_gui 的绑定键） ---
    eff_text = strip_comments(EFFECT_FILE.read_text(encoding="utf-8"))
    defined_effects = set(re.findall(r"^([A-Za-z_0-9]+)\s*=\s*\{", eff_text, re.M))
    called = set()
    for m in re.finditer(r"\b(MIL_[A-Za-z_0-9]+)\s*=\s*(?:yes|\{)", sg_text + "\n" + eff_text):
        name = m.group(1)
        if name.endswith(("_click", "_click_enabled", "_visible")):
            continue
        if name in define_names:
            continue
        called.add(name)
    for c in sorted(called):
        if c not in defined_effects:
            errors.append(f"调用了未定义的 scripted_effect: {c}")

    # --- loc 键 ---
    loc_text = LOC_FILE.read_text(encoding="utf-8-sig")
    defined_loc = set(re.findall(r"^\s*([A-Za-z_0-9.]+)\s*:", loc_text, re.M))
    used_loc = set()
    for pattern in (r'^\s*text\s*=\s*"([^"]+)"', r'^\s*buttonText\s*=\s*"([^"]+)"',
                    r'pdx_tooltip\s*=\s*"([^"]+)"'):
        used_loc |= set(re.findall(pattern, gui_text, re.M))
    for key in sorted(used_loc):
        if key in EXTERNAL_LOC_KEYS:
            continue
        if key not in defined_loc:
            errors.append(f"loc 缺失: {key}")

    # --- 变量使用一致性（只检查明确的变量名，避免把效果名当变量） ---
    used_vars = set(re.findall(r"\b(MIL_(?:mp|mpk|population|construction|construction_pct|owned_fraction|weekly|"
                              r"regular|worker|active_reg|active_worker|used|day|initial_reg|initial_worker|"
                              r"org_bonus|cost_reg|cost_worker|cost_reg_k|cost_worker_k))\b", eff_text))
    defined_vars = set(re.findall(r"(?:set_variable|add_to_variable|subtract_from_variable|divide_variable|multiply_variable)\s*=\s*\{\s*(MIL_[A-Za-z_0-9]+)", eff_text))
    for v in sorted(used_vars):
        if v not in defined_vars:
            warnings.append(f"变量只读未写（或在其他文件初始化）: {v}")

    # --- 入口按钮位置不要和地区博弈重叠 ---
    if 'name = "MIL_warzone_entry_bg"' in gui_text:
        entry = re.search(r'name = "MIL_warzone_entry_bg".*?position = \{ x = (-?\d+) y = (-?\d+) \}',
                          gui_text, re.S)
        if entry and entry.groups() != ("549", "-274"):
            warnings.append(f"入口按钮位置 {entry.groups()}，确认没有和地图右下 2x2 方钮（地区博弈 469,-194 / 议会 549,-194）重叠")

    print()
    for w in warnings:
        print("warn:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        sys.exit(1)
    print("\nOK: 全部静态检查通过")


if __name__ == "__main__":
    main()
