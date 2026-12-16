#!/usr/bin/env python3
"""
check_submission.py -- read-only, offline pre-submission check for Team 15 (Assignments 3 and 4).

    python -B scripts/check_submission.py              # check this repo
    python -B scripts/check_submission.py --root DIR   # check a copy somewhere else

Run it with -B so Python does not write __pycache__ next to team_motion.py.
It never writes, moves or deletes anything, and never touches the network or the board.

What it checks:
  1. repo layout: the 4 model files, the 4 results files, the 4 plots, the notebook (TEAM, TODOs,
     outputs), the sketch's model.h, a stray doorbell_gesture/build/ folder, and what git tracks
  2. every model_<name>.npz: loads, kind/name/bits, shapes, dtypes, value ranges, mu/sd identical
     to model_float.npz, and (for ptq8/ptq2) that the weights re-quantise from model_float.npz
  3. every results_<name>.json: loads, team, model name, weight bits, model_bytes, kernels,
     accuracy recomputed from the answers, bench rows present
  4. provenance: re-runs the board's integer (or float) forward pass on the 120 test windows
     from the .npz and compares answers and scores with the results file, so a results file
     measured on a different model version is caught

Exit code 0 if nothing FAILed, 1 otherwise. WARN lines need a human look but do not fail.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True

import numpy as np

TEAM = 15
NAMES = ["float", "ptq8", "ptq2", "qat2"]
BITS = {"float": 32, "ptq8": 8, "ptq2": 2, "qat2": 2}
PLOTS = ["gestures.png", "ptq_vs_qat.png", "placement.png", "verdict.png"]
SIZES = [600, 64, 32, 6]
KERNELS_INT8 = ["c", "ansi", "simd"]

counts = {"PASS": 0, "WARN": 0, "FAIL": 0}


def say(level, msg):
    counts[level] += 1
    print(f"  [{level}] {msg}")


def info(msg):
    print(f"  [info] {msg}")


def section(t):
    print(f"\n== {t}")


# ------------------------------------------------------------------ the board's maths, in NumPy
def normalise(win, mu, sd):
    """(float)x - mu / sd per channel, float32, flattened sample by sample like mlp.h."""
    return ((win.astype(np.float32) - mu) / sd).astype(np.float32).reshape(len(win), -1)


def int_forward_board(d, A):
    """mlp.h int8 path with kernel c, scales computed the way export_model.py writes model.h."""
    n = 3
    in0 = np.float32(float(d["in_scale0"]))
    q = np.floor(A / in0 + np.float32(0.5)).astype(np.float32)
    x = np.clip(q, -127, 127).astype(np.int32)
    for i in range(n):
        acc = x @ d[f"Wq{i}"].astype(np.int32).T + d[f"bq{i}"].astype(np.int32)
        if i < n - 1:
            req = np.float32(float(d[f"in_scale{i}"]) * float(d[f"w_scale{i}"]) / float(d[f"in_scale{i+1}"]))
            y = np.floor(acc.astype(np.float32) * req + np.float32(0.5))
            x = np.clip(y, 0, 127).astype(np.int32)
        else:
            out = np.float32(float(d[f"in_scale{i}"]) * float(d[f"w_scale{i}"]))
            return acc.astype(np.float32) * out


def float_forward(d, A):
    for i in range(3):
        A = (A @ d[f"W{i}"].astype(np.float32).T + d[f"b{i}"].astype(np.float32)).astype(np.float32)
        if i < 2:
            A = np.maximum(A, 0)
    return A


def quantise_tensor(W, bits):
    """Same as the notebook's TODO 1, used only to check where ptq8/ptq2 came from."""
    qmax = 2 ** (bits - 1) - 1
    s = np.max(np.abs(W)) / qmax
    if not s:
        s = 1.0
    return np.clip(np.floor(W / s + 0.5), -qmax, qmax).astype(np.int8), s


def expected_bytes(name):
    w = sum(a * b for a, b in zip(SIZES[:-1], SIZES[1:]))
    b = sum(SIZES[1:])
    return w * 4 + b * 4 if name == "float" else w * 1 + b * 4


# ------------------------------------------------------------------ checks
def check_layout(root):
    section("1. repo layout")
    nb_path = os.path.join(root, "doorbell_gesture.ipynb")
    for f in [f"model_{n}.npz" for n in NAMES] + [f"results_{n}.json" for n in NAMES]:
        p = os.path.join(root, f)
        if os.path.isfile(p):
            say("PASS", f"{f} present")
        else:
            alt = [os.path.join(dd, f) for dd in ("models", "results") if os.path.isfile(os.path.join(root, dd, f))]
            if alt:
                say("FAIL", f"{f} is only in {alt[0]}: the notebook and scripts read it from the repo root")
            else:
                say("FAIL", f"{f} missing")
    for f in PLOTS:
        say("PASS" if os.path.isfile(os.path.join(root, f)) else "FAIL", f"plot {f} " + ("present" if os.path.isfile(os.path.join(root, f)) else "missing"))

    if os.path.isdir(os.path.join(root, "doorbell_gesture", "build")):
        say("FAIL", "stray doorbell_gesture/build/ folder: build output belongs in wokwi/build/ (gitignored), "
                    "not next to the sketch that must be submitted exactly as uploaded")
    else:
        say("PASS", "no stray doorbell_gesture/build/ folder")

    mh = os.path.join(root, "doorbell_gesture", "model.h")
    if os.path.isfile(mh):
        txt = open(mh, encoding="utf-8", errors="replace").read(4000)
        m = re.search(r'#define MODEL_NAME "([^"]*)"', txt)
        src = re.search(r"written by export_model.py from (\S+)", txt)
        name = m.group(1) if m else "?"
        if name == "demo":
            say("WARN", "doorbell_gesture/model.h is still the demo model: commit the model.h of the last model "
                        "actually uploaded (README: 'the sketch exactly as you uploaded it')")
        elif name in NAMES:
            say("PASS", f"doorbell_gesture/model.h holds team model '{name}' (from {src.group(1) if src else '?'})")
        else:
            say("WARN", f"doorbell_gesture/model.h holds unknown model '{name}'")
    else:
        say("FAIL", "doorbell_gesture/model.h missing")

    if not os.path.isfile(nb_path):
        say("FAIL", "doorbell_gesture.ipynb missing")
        return
    nb = json.load(open(nb_path, encoding="utf-8"))
    cells = nb["cells"]
    code = [("".join(c["source"]), c) for c in cells if c["cell_type"] == "code"]
    allsrc = "\n".join(s for s, _ in code)
    teams = re.findall(r"^\s*TEAM\s*=\s*(\S+)", allsrc, re.M)
    if teams and all(t == str(TEAM) for t in teams):
        say("PASS", f"notebook sets TEAM = {TEAM}")
    else:
        say("FAIL", f"notebook TEAM assignments: {teams or 'none found'} (expected {TEAM})")
    live = [ln.strip() for ln in allsrc.splitlines() if "raise NotImplementedError" in ln and not ln.strip().startswith("#")]
    if live:
        say("FAIL", f"notebook still raises NotImplementedError: {live}")
    else:
        say("PASS", "no live NotImplementedError: TODO 1, 2a, 2b, 3, 4 implemented")
    for fn in ("quantise_tensor", "calibrate", "quantise", "int_forward", "fake_quant"):
        if not re.search(rf"^def {fn}\(", allsrc, re.M):
            say("FAIL", f"notebook has no def {fn}()")

    def out_text(marker):
        for s, c in code:
            if marker in s:
                outs = c.get("outputs", [])
                txt = "".join("".join(o.get("text", "")) + "".join(o.get("data", {}).get("text/plain", "")) for o in outs)
                return bool(outs), txt, c.get("execution_count")
        return None, "", None

    # (label, marker in the cell source, model names whose rows must appear in the printed output)
    for label, marker, need in [("Task 3 same-answer check", "same answer on", []), ("Task 4 PTQ table", "PTQ[b] = accuracy", []),
                                ("Task 5 PTQ/QAT plot", "ptq_vs_qat.png", []), ("Task 6 save models", "save_int('model_ptq8.npz'", []),
                                ("Task 6 board vs laptop", "same as laptop on", NAMES), ("Task 7 placement", "placement.png", NAMES),
                                ("Task 8 kernels", "simd speed-up over c", ["ptq8", "ptq2", "qat2"]), ("Task 9 verdict", "verdict.png", NAMES)]:
        ok, txt, ex = out_text(marker)
        rows = {ln.split()[0] for ln in txt.splitlines() if ln.split()}
        missing = [n for n in need if n not in rows]
        if ok is None:
            say("WARN", f"notebook: cell for {label} not found")
        elif not ok:
            say("FAIL", f"notebook: {label} cell has no outputs (execution_count={ex})")
        elif "missing board results" in txt or missing:
            say("FAIL", f"notebook: {label} cell ran before all board results existed (no rows for {missing or 'some models'}): re-run it")
        else:
            say("PASS", f"notebook: {label} cell has outputs" + (" for all models" if need else ""))
    m = re.search(r"same answer on ([\d.]+)% of windows", "".join(
        "".join(o.get("text", "")) for _, c in code for o in c.get("outputs", [])))
    if m:
        say("PASS" if float(m.group(1)) == 100.0 else "FAIL", f"notebook: 8-bit int_forward gives the same answer as float on {m.group(1)}% of windows")
    errs = [o for _, c in code for o in c.get("outputs", []) if o.get("output_type") == "error"]
    if errs:
        say("FAIL", f"notebook has {len(errs)} saved error output(s): {[e.get('ename') for e in errs]}")

    try:
        tracked = set(subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, check=True).stdout.split())
    except Exception:
        info("git not available here: skipped the tracked-files check")
        return
    need = [f"model_{n}.npz" for n in NAMES] + [f"results_{n}.json" for n in NAMES] + PLOTS + \
           ["doorbell_gesture.ipynb", "doorbell_gesture/doorbell_gesture.ino", "doorbell_gesture/mlp.h", "doorbell_gesture/model.h"]
    untracked = [f for f in need if os.path.isfile(os.path.join(root, f)) and f not in tracked]
    if untracked:
        say("WARN", f"present locally but not tracked by git (owner must commit): {untracked}")
    else:
        info("every deliverable that exists locally is tracked by git")


def load_npz(root, name):
    p = os.path.join(root, f"model_{name}.npz")
    if not os.path.isfile(p):
        return None
    try:
        with np.load(p, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    except Exception as e:
        say("FAIL", f"model_{name}.npz does not load: {e}")
        return None


def check_npz(root, models):
    section("2. model .npz files")
    ref = models.get("float")
    for name in NAMES:
        d = models.get(name)
        if d is None:
            say("FAIL", f"model_{name}.npz missing or unreadable")
            continue
        errs = []
        kind, nm = str(d.get("kind", "?")), str(d.get("name", "?"))
        want_kind = "float" if name == "float" else "int8"
        if kind != want_kind: errs.append(f"kind={kind}, expected {want_kind}")
        if nm != name: errs.append(f"name={nm}, expected {name}")
        if name != "float":
            bits = int(d["bits"]) if "bits" in d else None
            if bits != BITS[name]: errs.append(f"bits={bits}, expected {BITS[name]}")
        for k in ("mu", "sd"):
            if k not in d or d[k].shape != (6,): errs.append(f"{k} missing or not shape (6,)")
        pre = "W" if name == "float" else "Wq"
        shapes = []
        for i in range(3):
            W, b = d.get(f"{pre}{i}"), d.get(f"b{i}" if name == "float" else f"bq{i}")
            if W is None or b is None:
                errs.append(f"layer {i} arrays missing"); continue
            shapes.append(f"{pre}{i}{tuple(W.shape)}")
            if W.shape != (SIZES[i + 1], SIZES[i]): errs.append(f"{pre}{i} shape {W.shape}")
            if b.shape != (SIZES[i + 1],): errs.append(f"bias {i} shape {b.shape}")
            if name == "float":
                if W.dtype != np.float32: errs.append(f"W{i} dtype {W.dtype}")
            else:
                qmax = 2 ** (BITS[name] - 1) - 1
                if W.dtype != np.int8: errs.append(f"Wq{i} dtype {W.dtype}, must be int8")
                if np.abs(W.astype(int)).max() > qmax: errs.append(f"Wq{i} outside +-{qmax}")
                if b.dtype != np.int32: errs.append(f"bq{i} dtype {b.dtype}, must be int32")
                for k in (f"w_scale{i}", f"in_scale{i}"):
                    if k not in d or not float(d[k]) > 0: errs.append(f"{k} missing or not positive")
        if ref is not None and name != "float" and "mu" in d and "sd" in d:
            if np.array_equal(d["mu"], ref["mu"]) and np.array_equal(d["sd"], ref["sd"]):
                say("PASS", f"model_{name}.npz: mu/sd identical to model_float.npz")
            else:
                say("FAIL", f"model_{name}.npz: mu/sd differ from model_float.npz (different normalisation or run)")
        if errs:
            say("FAIL", f"model_{name}.npz: " + "; ".join(errs))
            continue
        say("PASS", f"model_{name}.npz: kind={kind} name={nm} bits={BITS[name]} {' '.join(shapes)}")
        if name != "float":
            uniq = np.unique(d["Wq0"])
            info(f"model_{name}.npz: {len(uniq)} distinct weight values in layer 0"
                 + (f" {uniq.tolist()}" if len(uniq) <= 7 else ""))

    # provenance between models
    if ref is not None:
        for name, bits in (("ptq8", 8), ("ptq2", 2)):
            d = models.get(name)
            if d is None or "Wq0" not in d: continue
            same = all(np.array_equal(quantise_tensor(ref[f"W{i}"], bits)[0], d[f"Wq{i}"]) for i in range(3))
            say("PASS" if same else "WARN", f"model_{name}.npz weights " + (
                "re-quantise exactly from model_float.npz" if same else
                "do NOT re-quantise from model_float.npz: different float model, or a changed quantiser"))
    p2, q2 = models.get("ptq2"), models.get("qat2")
    if p2 is not None and q2 is not None and "Wq0" in p2 and "Wq0" in q2:
        if all(np.array_equal(p2[f"Wq{i}"], q2[f"Wq{i}"]) for i in range(3)):
            say("WARN", "qat2 weights are identical to ptq2: QAT result was probably not the one saved")
        else:
            say("PASS", "qat2 weights differ from ptq2 (QAT fine-tuning is in the file)")


def check_results(root, models, windows, labels):
    section("3. results_*.json and 4. provenance (re-run on the 120 test windows)")
    for name in NAMES:
        p = os.path.join(root, f"results_{name}.json")
        if not os.path.isfile(p):
            say("FAIL", f"results_{name}.json missing (Member 4: run_on_board.py with model_{name}.npz on the board)")
            continue
        try:
            r = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            say("FAIL", f"results_{name}.json does not parse: {e}")
            continue
        inf = r.get("info", {})
        errs = []
        if r.get("team") != TEAM: errs.append(f"team={r.get('team')}, expected {TEAM}")
        if r.get("model") != name: errs.append(f"model={r.get('model')}, expected {name}")
        if inf.get("model") != name: errs.append(f"info.model={inf.get('model')}")
        want_type = "float32" if name == "float" else "int8"
        if inf.get("model_type") != want_type: errs.append(f"info.model_type={inf.get('model_type')}, expected {want_type}")
        if inf.get("weight_bits") != BITS[name]: errs.append(f"info.weight_bits={inf.get('weight_bits')}, expected {BITS[name]}")
        if inf.get("model_bytes") != expected_bytes(name):
            errs.append(f"info.model_bytes={inf.get('model_bytes')}, expected {expected_bytes(name):,}")
        want_k = ["c"] if name == "float" else KERNELS_INT8
        ans = r.get("answers", {})
        if sorted(ans) != sorted(want_k): errs.append(f"answers for kernels {sorted(ans)}, expected {want_k}")
        for k, a in ans.items():
            if len(a) != 120: errs.append(f"answers[{k}] has {len(a)} entries"); continue
            acc = round(float((np.array(a) == labels).mean()), 4)
            if abs(acc - r.get("accuracy", {}).get(k, -1)) > 1e-4:
                errs.append(f"accuracy[{k}]={r.get('accuracy', {}).get(k)} but answers give {acc}")
        if errs:
            say("FAIL", f"results_{name}.json: " + "; ".join(errs))
        else:
            say("PASS", f"results_{name}.json: team {TEAM}, model {name}, {BITS[name]}-bit, "
                        f"{inf['model_bytes']:,} bytes, kernels {','.join(want_k)}, "
                        f"accuracy " + ", ".join(f"{k} {r['accuracy'][k]:.3f}" for k in want_k))
        places = {b.get("place") for b in r.get("bench", [])}
        for pl in ("flash", "sram", "psram"):
            rows = [b for b in r.get("bench", []) if b.get("place") == pl]
            if pl in r.get("place_errors", {}):
                info(f"results_{name}.json: {pl}: {r['place_errors'][pl]}")
            elif len(rows) < 2 * len(want_k):
                say("WARN", f"results_{name}.json: only {len(rows)} bench rows for {pl} (expected {2 * len(want_k)})")
        if not places:
            say("FAIL", f"results_{name}.json: no bench rows at all")

        d = models.get(name)
        if d is None:
            say("FAIL", f"results_{name}.json: cannot verify provenance, model_{name}.npz missing")
            continue
        A = normalise(windows, d["mu"].astype(np.float32), d["sd"].astype(np.float32))
        sc = float_forward(d, A) if name == "float" else int_forward_board(d, A)
        lap = sc.argmax(1)
        board_c = np.array(ans.get("c", []))
        if len(board_c) != 120:
            say("FAIL", f"results_{name}.json: no kernel c answers to compare")
            continue
        diff = int((board_c != lap).sum())
        lap_acc = float((lap == labels).mean())
        if diff == 0:
            say("PASS", f"provenance {name}: board kernel c = model_{name}.npz forward pass on 120/120 windows (laptop acc {lap_acc:.3f})")
        elif diff <= 2:
            say("WARN", f"provenance {name}: board c differs from model_{name}.npz on {diff}/120 windows "
                        f"(near-tie rounding? check those windows) (laptop acc {lap_acc:.3f})")
        else:
            say("FAIL", f"provenance {name}: board c differs from model_{name}.npz on {diff}/120 windows: "
                        f"results were measured on a DIFFERENT model version; re-export and re-measure")
        bs = r.get("scores")
        if bs is not None and np.shape(bs) == (120, 6):
            tol = 1e-2 if name == "float" else 1e-3
            bad = int((np.abs(np.array(bs, np.float32) - sc).max(1) > tol).sum())
            say("PASS" if bad <= 2 else "FAIL",
                f"provenance {name}: board scores match recomputed scores within {tol} on {120 - bad}/120 windows")
        else:
            say("WARN", f"results_{name}.json: no usable 'scores' array to compare")
        for k in want_k[1:]:
            same = int((np.array(ans[k]) == board_c).sum())
            info(f"{name}: kernel {k} agrees with c on {same}/120")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--root", default=os.path.dirname(here), help="repo root to check (default: this repo)")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    print(f"check_submission.py: Team {TEAM}, root {root}")
    sys.path.insert(0, root)
    try:
        from team_motion import GESTURES, get_window, test_list
    except Exception as e:
        print(f"cannot import team_motion.py from {root}: {e}")
        return 1
    tl = test_list(TEAM)
    windows = np.array([get_window(TEAM, w, test=True) for w, _ in tl])
    labels = np.array([GESTURES.index(g) for _, g in tl])
    if windows.shape != (120, 100, 6):
        print(f"unexpected test set shape {windows.shape}")
        return 1

    check_layout(root)
    models = {n: d for n in NAMES if (d := load_npz(root, n)) is not None}
    check_npz(root, models)
    check_results(root, models, windows, labels)

    print(f"\nSUMMARY: {counts['PASS']} pass, {counts['WARN']} warn, {counts['FAIL']} fail")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
