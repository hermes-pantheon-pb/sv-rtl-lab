#!/usr/bin/env python3
"""
Master End-to-End Verification & VCD Baking Suite (sv-rtl-lab — Parts I–V, 80 Exercises:
16 Concept Checks M1.0–M16.0 + 64 HDL Labs M1.1–M16.4).
Usage:
  python3 verify_all.py --parts part2 --bake
  python3 verify_all.py --parts all --bake
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

LAB_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, LAB_DIR)

import eda_runner

PART_EX_ATTR = {
    "part1": ("modules.part1_data", "ALL_PART1_EXERCISES", "part1_vcds.json"),
    "part2": ("modules.part2_data", "ALL_PART2_EXERCISES", "part2_vcds.json"),
    "part3": ("modules.part3_data", "ALL_PART3_EXERCISES", "part3_vcds.json"),
    "part4": ("modules.part4_data", "ALL_PART4_EXERCISES", "part4_vcds.json"),
    "part5": ("modules.part5_data", "ALL_PART5_EXERCISES", "part5_vcds.json"),
}


def verify_part(part_key: str, bake: bool) -> int:
    mod_name, attr_name, vcd_file = PART_EX_ATTR[part_key]
    mod = importlib.import_module(mod_name)
    exercises = getattr(mod, attr_name)

    vcds = {}
    fails = 0
    print(f"\n==================== {part_key.upper()} ({len(exercises)} exercises) ====================")
    for ex in exercises:
        eid = ex["id"]
        et = ex.get("editTarget", "dut")
        if et == "tb":
            rg = eda_runner.run_exercise_action(ex, "grade", ex["solutionDut"], ex["solutionTb"], "real")
            rs = eda_runner.run_exercise_action(ex, "grade", ex["starterDut"], ex["starterTb"], "real")
        else:
            rg = eda_runner.run_exercise_action(ex, "grade", ex["solutionDut"], ex["gradeTb"], "real")
            rs = eda_runner.run_exercise_action(ex, "grade", ex["starterDut"], ex["gradeTb"], "real")

        g_vcd = (rg.get("sim") or {}).get("rawVcd", "")
        s_vcd = (rs.get("sim") or {}).get("rawVcd", "")
        vcds[eid] = {"goldenVcd": g_vcd, "starterVcd": s_vcd}
        if bake:
            ex["goldenVcd"] = g_vcd
            ex["starterVcd"] = s_vcd

        if et == "tb":
            rg_sa = eda_runner.run_exercise_action(ex, "grade", ex["solutionDut"], ex["solutionTb"], "standalone")
            rs_sa = eda_runner.run_exercise_action(ex, "grade", ex["starterDut"], ex["starterTb"], "standalone")
        else:
            rg_sa = eda_runner.run_exercise_action(ex, "grade", ex["solutionDut"], ex["gradeTb"], "standalone")
            rs_sa = eda_runner.run_exercise_action(ex, "grade", ex["starterDut"], ex["gradeTb"], "standalone")

        ok = rg["passed"] and (not rs["passed"]) and rg_sa["passed"] and (not rs_sa["passed"]) and bool(g_vcd)
        if eid in ("M3.2", "M8.2"):
            ok = ok and (rs.get("synth") or {}).get("latches", 0) > 0 and (rg.get("synth") or {}).get("latches", 0) == 0

        if ok:
            print(f"  [PASS] {eid:5s} ({et:3s}) | Real(g=True, s_fail=True) | Standalone(g=True, s_fail=True) | gVCD={len(g_vcd)}B")
        else:
            fails += 1
            print(f"  [FAIL] {eid:5s} ({et:3s}) | real_g={rg['passed']} real_s_fail={not rs['passed']} sa_g={rg_sa['passed']} sa_s_fail={not rs_sa['passed']} gVCD={len(g_vcd)}B")
            if not rg["passed"]:
                print("    REAL GOLD STAGES:", rg["stages"])
                print("    REAL GOLD LINT  :", (rg.get("lint") or {}).get("raw", "")[:350])
                print("    REAL GOLD SIM   :", (rg.get("sim") or {}).get("stdout", "")[:250], (rg.get("sim") or {}).get("stderr", "")[:250])
                print("    REAL GOLD SYNTH :", (rg.get("synth") or {}).get("raw", "")[:250])
            if rs["passed"]:
                print("    REAL STARTER UNEXPECTEDLY PASSED!")
            if not rg_sa["passed"]:
                print("    SA   GOLD STAGES:", rg_sa["stages"])
                print("    SA   GOLD LINT  :", (rg_sa.get("lint") or {}).get("raw", "")[:250])
                print("    SA   GOLD SIM   :", (rg_sa.get("sim") or {}).get("stdout", "")[:250])
            if rs_sa["passed"]:
                print("    SA   STARTER UNEXPECTEDLY PASSED!")

    if bake:
        out_path = os.path.join(LAB_DIR, "modules", vcd_file)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(vcds, f)
        print(f"  -> Baked {len(vcds)} VCD pairs to {out_path}")

    return fails


def verify_concept_checks() -> int:
    from modules.concept_checks import CONCEPT_CHECKS, grade_concept_check

    fails = 0
    print(f"\n==================== CONCEPT CHECKS ({len(CONCEPT_CHECKS)} exercises) ====================")
    for ex in CONCEPT_CHECKS:
        eid = ex["id"]
        good_ans = {}
        bad_ans = {}
        for q in ex["questions"]:
            if q["type"] == "mcq":
                good_ans[q["id"]] = q["answerIndex"]
                bad_ans[q["id"]] = (q["answerIndex"] + 1) % len(q["options"])
            else:
                good_ans[q["id"]] = q["acceptedAnswers"][0]
                bad_ans[q["id"]] = "__wrong_answer__"
        rg = grade_concept_check(ex, good_ans)
        rb = grade_concept_check(ex, bad_ans)
        ok = rg["passed"] and (not rb["passed"]) and rb["correctCount"] == 0 and rg["totalCount"] == 3
        if ok:
            print(f"  [PASS] {eid:5s} (concept) | 3/3 canonical PASS | 0/3 wrong FAIL")
        else:
            fails += 1
            print(f"  [FAIL] {eid:5s} (concept) | good={rg} bad={rb}")
    return fails


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parts", nargs="+", default=["all"], help="part1 part2 ... concepts or all")
    parser.add_argument("--bake", action="store_true")
    args = parser.parse_args()

    run_all = "all" in args.parts
    keys = list(PART_EX_ATTR.keys()) if run_all else [k for k in args.parts if k in PART_EX_ATTR]
    total_fails = 0
    if run_all or "concepts" in args.parts:
        total_fails += verify_concept_checks()
    for k in keys:
        total_fails += verify_part(k, bake=args.bake)
    print(f"\nTOTAL FAILURES ACROSS {args.parts}: {total_fails}")
    return 1 if total_fails else 0


if __name__ == "__main__":
    sys.exit(main())
