#!/usr/bin/env python3
"""Check headline inequalities in results.json. Exit 1 on any failure."""
import json, os, sys
r = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")))
checks = []
def chk(name, cond): checks.append((name, bool(cond)))
e1n, e1a = r["E1_single_stream"]["null_p50"], r["E1_single_stream"]["alt_p60"]
chk("E1 e-process type-I <= 0.05+3SE", e1n["e_process_plugin_shrunk"]["rate"] <= 0.05 + 3*e1n["e_process_plugin_shrunk"]["se"])
chk("E1 naive peeked type-I >= 0.25", e1n["naive_peeked_z_two_sided"]["rate"] >= 0.25)
chk("E1 power p=.6 >= 0.99", e1a["e_process_plugin_shrunk"]["rate"] >= 0.99)
chk("E1 CS width in [0.08,0.13]", 0.08 <= e1n["cs_width_betting_n1000"]["mean"] <= 0.13)
chk("E1b naive N=5000 >= 0.50, e <= 0.05+3SE-ish", r["E1b_horizon"]["N5000"]["naive_peeked_z_two_sided"] >= 0.50 and r["E1b_horizon"]["N5000"]["e_process"] <= 0.065)
chk("E2 shortcut==brute 600/600", r["E2_guard"]["shortcut_vs_brute_agree"] == 600)
chk("E2 e-BH null any-false <= 0.10", r["E2_guard"]["null"]["ebh_any_false"]["mean"] <= 0.10)
f = r["E3_fleet"]
chk("E3 e fleet FWER <= 0.05+3SE", f["null"]["e_process"]["family_false_alarm_rate"] <= 0.05 + 3*f["null"]["e_process"]["se"])
chk("E3 fixed fleet FWER <= 0.05+3SE", f["null"]["fixed_horizon"]["family_false_alarm_rate"] <= 0.05 + 3*f["null"]["fixed_horizon"]["se"])
chk("E3 naive fleet FWER >= 3x e", f["null"]["naive_peek"]["family_false_alarm_rate"] >= 3*f["null"]["e_process"]["family_false_alarm_rate"])
chk("E3 step delay e <= fixed/1.5", f["step"]["e_process"]["median_delay"] <= f["step"]["fixed_horizon"]["median_delay"]/1.5)
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
sys.exit(0 if all(ok for _, ok in checks) else 1)
