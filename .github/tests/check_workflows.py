#!/usr/bin/env python3
"""Static checks of every workflow and action: YAML, shell syntax of each run block, and
that the scripts, steps, jobs, inputs and local actions they name exist."""
import glob
import os
import re
import subprocess
import sys

import yaml

EXPR = re.compile(r"\$\{\{.*?\}\}", re.S)
errors = []


def shell_ok(where, step):
    # GitHub turns a block with ${{ }} into one format() call, braces doubled, of at most 21000 characters.
    if EXPR.search(step["run"]) and len(step["run"]) + step["run"].count("{") + step["run"].count("}") > 20500:
        errors.append(f"{where}: too long for a run block with ${{{{ }}}}, move part of it to a script")
    if step.get("shell", "bash") != "bash":
        return
    r = subprocess.run(["bash", "-n"], input=EXPR.sub("X", step["run"]), capture_output=True, text=True)
    if r.returncode or r.stderr:
        errors.append(f"{where}: {r.stderr.strip().splitlines()[0] if r.stderr else 'shell syntax'}")


def exprs(node):
    text = yaml.safe_dump(node, width=10**9, allow_unicode=True)
    found = " ".join(EXPR.findall(text))
    # "if:" takes an expression with or without the braces.
    steps = node if isinstance(node, list) else node.get("steps", []) if isinstance(node, dict) else []
    return " ".join([found] + [str(s.get("if", "")) for s in steps if isinstance(s, dict)])


def no_empty(where, node):
    # GitHub rejects the whole file for a key with nothing under it.
    for k, v in node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ():
        if v is None:
            errors.append(f"{where}: {k} is empty")
        no_empty(f"{where}: {k}", v)


def inputs_ok(where, node, declared):
    for n in set(re.findall(r"\binputs\.([\w-]+)", exprs(node))):
        if n not in declared:
            errors.append(f"{where}: inputs.{n} is not declared")


def steps_ok(where, steps, text):
    ids = {s["id"] for s in steps if "id" in s}
    for n in set(re.findall(r"\bsteps\.([\w-]+)\.", text)):
        if n not in ids:
            errors.append(f"{where}: steps.{n} does not exist")
    for s in steps:
        name = f"{where}: {s.get('name') or s.get('id') or s.get('uses')}"
        if "run" in s:
            shell_ok(name, s)
        use = s.get("uses", "").replace("./action-source/", "./")
        if use.startswith("./"):
            f = next((p for p in (f"{use}/action.yml", f"{use}/action.yaml") if os.path.exists(p)), "")
            if not f:
                errors.append(f"{name}: {use} does not exist")
                continue
            called = yaml.safe_load(open(f, encoding="utf-8")).get("inputs") or {}
            with_ = s.get("with") or {}
            for n in with_.keys() - called.keys():
                errors.append(f"{name}: {use} has no input {n}")
            for n, v in called.items():
                if v.get("required") and "default" not in v and n not in with_:
                    errors.append(f"{name}: {use} needs {n}")


for f in sorted(glob.glob(".github/workflows/*.yml") + glob.glob(".github/actions/**/action.yml", recursive=True)):
    raw = open(f, encoding="utf-8").read()
    for s in set(re.findall(r"\.github/(?:scripts|tests)/[\w./-]+\.(?:sh|py|tsv)", raw)):
        if not os.path.exists(s):
            errors.append(f"{f}: {s} does not exist")
    try:
        d = yaml.safe_load(raw)
    except yaml.YAMLError as e:
        errors.append(f"{f}: {e}")
        continue
    if "runs" in d:
        steps = d["runs"].get("steps", [])
        steps_ok(f, steps, exprs(steps) + exprs(d.get("outputs") or {}))
        inputs_ok(f, steps, d.get("inputs") or {})
        continue
    on = d.get("on", d.get(True)) or {}
    declared = {}
    for k in ("workflow_dispatch", "workflow_call"):
        if isinstance(on, dict) and k in on:
            typed = (on[k] or {}).get("inputs") or {}
            declared.update(typed)
            errors += [f"{f}: input {n} of {k} has no type" for n, v in typed.items() if "type" not in (v or {})]
    if isinstance(on, dict) and len(((on.get("workflow_dispatch") or {}).get("inputs")) or {}) > 25:
        errors.append(f"{f}: more than 25 workflow_dispatch inputs")
    inputs_ok(f, d["jobs"], declared)
    no_empty(f, d["jobs"])
    for name, job in d["jobs"].items():
        where = f"{f}: {name}"
        needs = job.get("needs", [])
        needs = [needs] if isinstance(needs, str) else needs
        text = exprs(job) + str(job.get("if", ""))
        for n in set(needs) - d["jobs"].keys():
            errors.append(f"{where}: needs {n}, which does not exist")
        for n in set(re.findall(r"\bneeds\.([\w-]+)", text)) - set(needs):
            errors.append(f"{where}: reads needs.{n} without listing it in needs")
        for j, o in set(re.findall(r"\bneeds\.([\w-]+)\.outputs\.([\w-]+)", text)):
            target = d["jobs"].get(j, {})
            if "uses" not in target and o not in (target.get("outputs") or {}):
                errors.append(f"{where}: {j} has no output {o}")
        if "uses" in job:
            if job["uses"].startswith("./"):
                c = yaml.safe_load(open(job["uses"], encoding="utf-8"))
                called = (c.get("on", c.get(True))["workflow_call"] or {}).get("inputs") or {}
                for n in (job.get("with") or {}).keys() - called.keys():
                    errors.append(f"{where}: {job['uses']} has no input {n}")
                for n, v in called.items():
                    if v.get("required") and n not in (job.get("with") or {}):
                        errors.append(f"{where}: {job['uses']} needs {n}")
        else:
            steps_ok(where, job["steps"], text)

for e in errors:
    print(f"::error::{e}")
print(f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
