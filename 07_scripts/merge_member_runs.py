#!/usr/bin/env python3
"""
merge_member_runs.py  (Member 5)

Collects what each group member sends after running `python 07_scripts/run_all.py` on their own computer.
Put the files they send in 05_logs/from_members/ and name them with the person, for example:
    05_logs/from_members/Fahimeh_runtime_by_machine.csv      (their 05_logs/runtime_by_machine.csv)
    05_logs/from_members/Fahimeh_run_all_output.txt          (the text printed by run_all.py, saved or pasted into a file)
Then run:   python 07_scripts/merge_member_runs.py
Output: 05_logs/group_runs_summary.csv and a table printed in the terminal (copy it into the report, table 3).

Per person it reports: computer (OS text of the log), mean runtime of stage 1 for Pipeline A and B, the number of runs, the
input that was used, and the result line of the hash comparison (identical, or numerically equivalent, or not).
"""
import csv
import glob
import os
import re

FOLDER = "05_logs/from_members"
OUT = "05_logs/group_runs_summary.csv"

people = {}
for path in sorted(glob.glob(os.path.join(FOLDER, "*_runtime_by_machine.csv"))):
    person = os.path.basename(path).replace("_runtime_by_machine.csv", "")
    people.setdefault(person, {"runtime": [], "input": "", "result": "no run_all output file"})
    with open(path, newline="", encoding="utf-8") as handle:
        people[person]["runtime"] = list(csv.DictReader(handle))

for path in sorted(glob.glob(os.path.join(FOLDER, "*_run_all_output.txt"))):
    person = os.path.basename(path).replace("_run_all_output.txt", "")
    people.setdefault(person, {"runtime": [], "input": "", "result": ""})
    text = open(path, encoding="utf-8", errors="replace").read()
    match = re.search(r"Input check: (\S+) is the (raw tile|cropped file of Member 2)", text)
    people[person]["input"] = match.group(2) if match else "unknown (no Input check line)"
    if "Result: all outputs identical" in text:
        people[person]["result"] = "all hashes identical to the reference"
    elif "the numbers agree with the reference" in text:
        people[person]["result"] = "hashes differ, numbers agree"
    elif "do NOT agree" in text:
        people[person]["result"] = "NUMBERS DO NOT AGREE (check versions and input)"
    else:
        people[person]["result"] = "no Result line found (the run may have stopped with an error)"

if not people:
    raise SystemExit(f"No files in {FOLDER}. See the top of this script for the file names.")

rows = []
for person, info in people.items():
    stage1 = {}
    for r in info["runtime"]:
        if r["step"] in ("pipeline_A", "pipeline_B"):
            stage1[r["pipeline"]] = r
    machine = next((r["machine"] for r in info["runtime"]), "unknown")
    rows.append({
        "person": person, "computer": machine, "input": info["input"],
        "runs": stage1["A"]["n_runs"] if "A" in stage1 else "",
        "pipeline_A_stage1_mean_s": stage1["A"]["mean_s"] if "A" in stage1 else "",
        "pipeline_B_stage1_mean_s": stage1["B"]["mean_s"] if "B" in stage1 else "",
        "B_over_A": round(float(stage1["B"]["mean_s"]) / float(stage1["A"]["mean_s"]), 2) if "A" in stage1 and "B" in stage1 else "",
        "hash_result": info["result"],
    })
with open(OUT, "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print("| person | computer | input | runs | A (s) | B (s) | B/A | hash result |")
print("|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['person']} | {r['computer'][:40]} | {r['input']} | {r['runs']} | {r['pipeline_A_stage1_mean_s']} | "
          f"{r['pipeline_B_stage1_mean_s']} | {r['B_over_A']} | {r['hash_result']} |")
