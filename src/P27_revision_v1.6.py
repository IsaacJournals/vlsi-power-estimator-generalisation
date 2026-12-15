"""Further analyses (version 1.6). Runs on top of STANDARD v1.4 and the v1.5 held-out cores; inputs are read-only.
Outputs go to P27_OUT.

  Guard bands  size tertile cuts from the training families only; mean and median margins; margin per size tertile.
  Prior v2     liberty prior with per-node fan-out load (sum of reference-cell input capacitance over the actual fan-out)
               and internal power from the library tables; LibPrior2Only, PhysLib2XGB@rtl, PhysLib2XGB@rtl+seq under
               leave-one-family-out and on the six cores.
  SOG          operator-graph baseline: AND/NOT/DFF graph statistics plus transition-density propagation (Najm) on the
               technology-independent gate graph; XGBoost on these design-level features (SOG-XGB, SOG+RTL-XGB).
  GNNs         graph models with structural node features (fan-in, fan-out, logic level, distance to a flip-flop):
               GNN-SAGE and GNN-GIN (global mean/sum readout); learning rate and early stopping chosen on an inner
               held-out training family, then refit on all training families for the chosen epochs.
  Cores        register-file flip-flops, flip-flop share of label and prior, label/prior ratio.
  Workload     PicoRV32 (Dhrystone, 10 runs) and SERV (Zephyr hello): register and input toggle rates from simulation of
               the technology-independent netlist; OpenSTA power with workload activity; OpenROAD placement,
               repair_design, clock tree synthesis and placement parasitics; 2 x 2 label settings (vectorless/workload x
               pre-layout/placed). Nangate45 only.
Every stage writes its own tables; a stage that fails is logged and the others continue.
"""
import os, sys, json, glob, re, math, time, shutil, zipfile, subprocess, importlib.util, datetime, traceback
from collections import Counter, defaultdict, deque

V14 = os.environ["P27_V14"]
V15 = os.environ["P27_V15"]
OUT = os.environ["P27_OUT"]
PIPE = os.environ.get("P27_PIPE", "/content/P27_pipeline_v1.4.py")
os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("p27", PIPE)
p27 = importlib.util.module_from_spec(spec)
sys.modules["p27"] = p27
spec.loader.exec_module(p27)
CFG, OUTD, log = p27.CFG, p27.OUTD, p27.log
CFG["MODEL_VERSION"] = "1.6-revision"
A0 = "0.1"
SEEDS = [11, 22, 33]
STAGES = os.environ.get("P27_STAGES", "R31,R12,R22,R13,R11,R21").split(",")
EDA = os.environ.get("P27_EDA", "/content/eda/bin")
STATUS = {}


def stage(name):
    def deco(fn):
        def run(*a, **k):
            if name not in STAGES:
                STATUS[name] = "skipped"
                return None
            t0 = time.time()
            log(f"=== stage {name} start")
            try:
                r = fn(*a, **k)
                STATUS[name] = f"ok ({(time.time() - t0) / 60:.1f} min)"
                p27.micro_checkpoint(name, "ON_OBJECTIVE", [OUTD["tables"]])
                return r
            except Exception as e:
                STATUS[name] = f"FAILED: {type(e).__name__}: {str(e)[:200]}"
                log(traceback.format_exc())
                return None
        return run
    return deco


def bench_of(lib):
    import pandas as pd
    df = pd.read_csv(os.path.join(V14, "features", f"features_{lib}.csv"))
    df["dup_of"] = df.dup_of.fillna("")
    return df[(df.dup_of == "") & ~df.qc_excluded & (df.family != "riscv")].reset_index(drop=True)


def cores_of(lib):
    import pandas as pd
    df = pd.read_csv(os.path.join(V15, "features", f"features_heldout_{lib}.csv"))
    return df[~df.qc_excluded].reset_index(drop=True)


def prenet_path(key):
    for base in (V14, V15):
        p = os.path.join(base, "labels", key + "_files", "pre_net.json")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(key)


def load_module(key):
    js = json.load(open(prenet_path(key)))
    mods = {k: v for k, v in js["modules"].items() if not v.get("attributes", {}).get("blackbox")}
    tops = [k for k, v in mods.items() if str(v.get("attributes", {}).get("top", "0")).strip("0") != ""]
    return mods[(tops or list(mods))[0]]


# ------------------------------------------------------------------ gate-graph utilities (pin-aware)
def gate_graph(mod):
    """Cells (type, inputs by pin, output bit), net drivers and fan-outs, primary-input bits, FF list."""
    cells = []
    for name, c in mod["cells"].items():
        t = c["type"]
        if t == "$scopeinfo":
            continue
        conn = c["connections"]
        dirs = c.get("port_directions", {})
        outs = [p for p, d in dirs.items() if d == "output"] or [p for p in conn if p in ("Y", "Q")]
        ins = {p: conn[p][0] for p in conn if p not in outs and conn[p] and isinstance(conn[p][0], int)}
        consts = {p: conn[p][0] for p in conn if p not in outs and conn[p] and not isinstance(conn[p][0], int)}
        out = conn[outs[0]][0] if outs and conn[outs[0]] else None
        cells.append(dict(name=name, type=t, ins=ins, consts=consts, out=out, ff=p27.is_ff(t)))
    driver = {c["out"]: i for i, c in enumerate(cells) if isinstance(c["out"], int)}
    fanout = Counter()
    for c in cells:
        for b in c["ins"].values():
            fanout[b] += 1
    pis = set()
    for pn, p in mod["ports"].items():
        if p["direction"] == "input":
            pis |= {b for b in p["bits"] if isinstance(b, int)}
    for pn, p in mod["ports"].items():          # output ports count as one load each
        if p["direction"] == "output":
            for b in p["bits"]:
                if isinstance(b, int):
                    fanout[b] += 1
    return cells, driver, fanout, pis


def comb_order(cells, driver):
    """Topological order of combinational cells (flip-flop outputs and primary inputs are sources)."""
    indeg, users = [0] * len(cells), defaultdict(list)
    for i, c in enumerate(cells):
        if c["ff"]:
            continue
        for b in c["ins"].values():
            j = driver.get(b)
            if j is not None and not cells[j]["ff"]:
                indeg[i] += 1
                users[j].append(i)
    q = deque(i for i, c in enumerate(cells) if not c["ff"] and indeg[i] == 0)
    order = []
    while q:
        i = q.popleft()
        order.append(i)
        for k in users[i]:
            indeg[k] -= 1
            if indeg[k] == 0:
                q.append(k)
    seen = set(order)
    rest = [i for i, c in enumerate(cells) if not c["ff"] and i not in seen]   # combinational loops (rare)
    return order + rest


def density_propagation(cells, driver, pis, act, iters=4):
    """Signal probability P and transition density D (transitions per cycle) by Najm's method with the Boolean
    difference of each simple gate; primary inputs P = 0.5, D = act; flip-flops P(Q) = P(D), D(Q) = E-gated
    min(D(D), 2P(1 - P)); a few sweeps settle sequential feedback."""
    P, D = {}, {}
    for b in pis:
        P[b], D[b] = 0.5, act
    for c in cells:
        if c["ff"] and isinstance(c["out"], int):
            P[c["out"]], D[c["out"]] = 0.5, act
    order = comb_order(cells, driver)
    gp = lambda b: P.get(b, 0.5)
    gd = lambda b: D.get(b, act)
    for _ in range(iters):
        for i in order:
            c = cells[i]
            o = c["out"]
            if not isinstance(o, int):
                continue
            t, n = c["type"], c["ins"]
            a, b, s = n.get("A"), n.get("B"), n.get("S")
            pa, pb = (gp(a) if a is not None else 0.5), (gp(b) if b is not None else 0.5)
            da, db = (gd(a) if a is not None else 0.0), (gd(b) if b is not None else 0.0)
            if t in ("$_AND_", "$_NAND_"):
                p, d = pa * pb, pb * da + pa * db
                if t == "$_NAND_":
                    p = 1 - p
            elif t in ("$_OR_", "$_NOR_"):
                p, d = 1 - (1 - pa) * (1 - pb), (1 - pb) * da + (1 - pa) * db
                if t == "$_NOR_":
                    p = 1 - p
            elif t in ("$_XOR_", "$_XNOR_"):
                p, d = pa + pb - 2 * pa * pb, da + db
                if t == "$_XNOR_":
                    p = 1 - p
            elif t == "$_ANDNOT_":
                p, d = pa * (1 - pb), (1 - pb) * da + pa * db
            elif t == "$_ORNOT_":
                p, d = 1 - (1 - pa) * pb, pb * da + (1 - pa) * db
            elif t in ("$_NOT_", "$_BUF_"):
                p, d = (1 - pa) if t == "$_NOT_" else pa, da
            elif t == "$_MUX_":
                ps, ds = (gp(s), gd(s)) if s is not None else (0.5, 0.0)
                p = (1 - ps) * pa + ps * pb
                d = (1 - ps) * da + ps * db + (pa + pb - 2 * pa * pb) * ds
            else:
                ins = list(n.values())
                p = 0.5
                d = sum(gd(x) for x in ins) / max(1, len(ins))
            P[o], D[o] = min(max(p, 0.0), 1.0), min(d, 2.0)
        for c in cells:
            if c["ff"] and isinstance(c["out"], int):
                dd = c["ins"].get("D")
                pd_ = gp(dd) if dd is not None else 0.5
                dq = min(gd(dd) if dd is not None else act, 2 * pd_ * (1 - pd_))
                e = c["ins"].get("E")
                if e is not None:
                    dq *= gp(e)
                P[c["out"]], D[c["out"]] = pd_, dq
    return P, D


# ------------------------------------------------------------------ stage R31: guard bands
@stage("R31")
def r31():
    """Guard bands as in v1.5, with tertile cuts from the training families only; mean and median margins."""
    import numpy as np, pandas as pd
    a15 = importlib.util.spec_from_file_location("a15", os.environ.get("P27_ADDON", "/content/P27_addon_v1.5.py"))
    m15 = importlib.util.module_from_spec(a15)
    sys.modules["a15"] = m15
    os.environ.setdefault("P27_V14", V14)
    a15.loader.exec_module(m15)
    df = bench_of("nangate45")
    fam = df.family.values
    lg = np.log10(df.n_gates.values + 1)
    y = np.log10(df[f"P_total_{A0}"].values)
    rows = []
    for seed in SEEDS:
        for m in (os.environ["P27_GB_MODELS"].split(",") if os.environ.get("P27_GB_MODELS") else m15.GB_MODELS):
            for tf in sorted(set(fam)):
                tr, te = np.where(fam != tf)[0], np.where(fam == tf)[0]
                cuts = np.quantile(lg[tr], [1 / 3, 2 / 3])           # training families only
                sbin = np.digitize(lg, cuts)
                r, ci = m15.oof_residuals(m, df, tr, A0, seed)
                cfam = fam[ci]
                w = np.array([1.0 / (cfam == f).sum() for f in cfam])
                p = m15.fit_predict(m, df.iloc[tr], df.iloc[te], A0, seed)
                q = {f"const@{lev:.2f}": m15.qhi(r, lev) for lev in m15.LEVELS}
                q["famw@0.90"] = m15.qhi(r, 0.90, w)
                for j, i in enumerate(te):
                    sel = sbin[ci] == sbin[i]
                    qm = m15.qhi(r[sel], 0.90) if sel.sum() >= 8 else q["const@0.90"]
                    qmw = m15.qhi(r[sel], 0.90, w[sel]) if sel.sum() >= 8 else q["famw@0.90"]
                    rr = y[i] - p[j]
                    row = dict(model=m, seed=seed, key=df.key.iloc[i], family=tf, size_bin=int(sbin[i]), ratio=10 ** rr)
                    for k_, qq in list(q.items()) + [("mondsize@0.90", qm), ("mondsize_famw@0.90", qmw)]:
                        row[f"{k_}_cov"], row[f"{k_}_factor"] = bool(rr <= qq), 10 ** qq
                    for mg in (0.30, 0.50, 1.00):
                        row[f"fixed+{int(mg * 100)}%_cov"], row[f"fixed+{int(mg * 100)}%_factor"] = bool(10 ** rr <= 1 + mg), 1 + mg
                    rows.append(row)
    G = pd.DataFrame(rows)
    G.to_csv(os.path.join(OUTD["predictions"], "guardbands_v16_traincuts.csv"), index=False)
    S = m15.summarise_gb(G)
    S.to_csv(os.path.join(OUTD["tables"], "guardband_summary_v16_traincuts.csv"), index=False)
    rules = sorted({c[:-4] for c in G.columns if c.endswith("_cov")})
    D = []
    for (m, b), g in G.groupby(["model", "size_bin"]):
        for r_ in rules:
            f = g[f"{r_}_factor"]
            D.append(dict(model=m, size_bin=b, rule=r_, n=len(g), coverage=float(g[f"{r_}_cov"].mean()), factor_median=float(f.median()),
                          factor_q25=float(f.quantile(0.25)), factor_q75=float(f.quantile(0.75)), factor_mean=float(f.mean())))
    pd.DataFrame(D).to_csv(os.path.join(OUTD["tables"], "guardband_by_size_v16.csv"), index=False)
    log("\n" + S[S.rule.isin(["const@0.90", "mondsize@0.90", "mondsize_famw@0.90", "fixed+30%", "fixed+50%"])].to_string(index=False))


# ------------------------------------------------------------------ stage R12: liberty prior v2
def liberty_cells(libkey):
    """Per reference cell: input-pin capacitances, clock-pin capacitance, leakage, mean internal energy per output
    transition (output-pin internal_power tables) and per clock edge (clock-pin internal_power), all in SI units."""
    lib = os.path.join(CFG["SRC"], CFG["LIBS"][libkey])
    txt = open(lib, errors="ignore").read()
    cap_unit = 1e-15 if re.search(r"capacitive_load_unit\s*\(\s*1(\.0+)?\s*,\s*\"?ff", txt, re.I) else 1e-12
    leak_unit = {"1nW": 1e-9, "1uW": 1e-6, "1pW": 1e-12, "1mW": 1e-3}[re.search(r'leakage_power_unit\s*:\s*"?(\w+)"?', txt).group(1)]
    vdd = float(re.search(r"nom_voltage\s*:\s*([\d.]+)", txt).group(1))
    e_unit = cap_unit * 1.0                                   # internal energy unit = capacitance unit x (1 V)^2

    def block(s, start):
        depth, i = 1, start
        while depth:
            depth += {"{": 1, "}": -1}.get(s[i], 0)
            i += 1
        return s[start:i]

    def mean_power(pb):
        vals = []
        for g in re.finditer(r"(rise_power|fall_power|power)\s*\([^)]*\)\s*\{", pb):
            body = block(pb, g.end())
            for v in re.finditer(r"values\s*\(([^;]*)\)", body):
                vals += [float(x) for x in re.findall(r"-?[\d.]+(?:[eE][-+]?\d+)?", v.group(1))]
        return (sum(vals) / len(vals)) if vals else 0.0

    out = {}
    for t, cell in p27.REF_CELLS[libkey].items():
        m = re.search(r'cell\s*\(\s*"?' + re.escape(cell) + r'"?\s*\)\s*\{', txt)
        body = block(txt, m.end())
        leak = float(re.search(r"cell_leakage_power\s*:\s*([\d.eE+-]+)", body).group(1)) * leak_unit
        caps, clkcap, e_out, e_clk = [], 0.0, [], 0.0
        for pm in re.finditer(r'\bpin\s*\(\s*"?(\w+)"?\s*\)\s*\{', body):
            pb = block(body, pm.end())
            dirn = re.search(r"direction\s*:\s*\"?(\w+)", pb)
            dirn = dirn.group(1) if dirn else ""
            c = re.search(r"\bcapacitance\s*:\s*([\d.eE+-]+)", pb)
            is_clk = bool(re.search(r"clock\s*:\s*\"?true", pb))
            ip = [block(pb, g.end()) for g in re.finditer(r"internal_power\s*\([^)]*\)\s*\{", pb)]
            if dirn == "input":
                if is_clk:
                    clkcap += float(c.group(1)) * cap_unit if c else 0.0
                    e_clk += sum(mean_power(x) for x in ip) * e_unit       # per edge, all arcs of the clock pin
                elif c:
                    caps.append(float(c.group(1)) * cap_unit)
            elif dirn == "output" and ip:
                e_out.append(sum(mean_power(x) for x in ip) / len(ip) * e_unit)   # mean over related pins
        out[t] = dict(cin=sum(caps) / max(1, len(caps)), clkcap=clkcap, leak=leak, e_int=(sum(e_out) / len(e_out)) if e_out else 0.0,
                      e_clk=e_clk, vdd=vdd)
    json.dump(out, open(os.path.join(OUTD["features"], f"liberty_cells_{libkey}.json"), "w"), indent=1)
    return out


def prior_v2(mod, libkey, LC, acts):
    cells, driver, fanout, pis = gate_graph(mod)
    f = 1e9 / CFG["CLOCK_NS"]
    cin_avg = sum(v["cin"] for k, v in LC.items() if k != "FF") / (len(LC) - 1)
    res = {str(a): 0.0 for a in acts}
    res_ff = {str(a): 0.0 for a in acts}
    for c in cells:
        pt = p27.prior_type(c["type"])
        if pt is None or pt not in LC:
            continue
        L = LC[pt]
        o = c["out"]
        cload = fanout.get(o, 0) * cin_avg
        for a in acts:
            e = a * f * (0.5 * cload * L["vdd"] ** 2 + L["e_int"]) + L["leak"]
            if pt == "FF":
                e += f * (2 * L["e_clk"] + L["clkcap"] * L["vdd"] ** 2)
                res_ff[str(a)] += e
            res[str(a)] += e
    return res, res_ff


@stage("R12")
def r12():
    import numpy as np, pandas as pd
    a15 = sys.modules.get("a15")
    out_rows, frames = [], {}
    for lib in ["nangate45"]:
        LC = liberty_cells(lib)
        log(f"liberty v2 {lib}: " + json.dumps({k: {kk: f"{vv:.3g}" for kk, vv in v.items()} for k, v in LC.items()}))
        for kind, df in (("bench", bench_of(lib)), ("cores", cores_of(lib))):
            v2, v2ff = [], []
            for k in df.key:
                p, pff = prior_v2(load_module(k), lib, LC, CFG["ACTIVITIES"])
                v2.append(p); v2ff.append(pff)
            for a in [str(x) for x in CFG["ACTIVITIES"]]:
                df[f"P_physlib2_{a}"] = [d[a] for d in v2]
                df[f"pffs_lib2_{a}"] = [d2[a] / d[a] if d[a] > 0 else 0 for d, d2 in zip(v2, v2ff)]
            frames[kind] = df
            df.to_csv(os.path.join(OUTD["features"], f"features_prior2_{kind}_{lib}.csv"), index=False)
    B, C = frames["bench"], frames["cores"]
    y = np.log10(B[f"P_total_{A0}"].values)
    fam = B.family.values

    def fitpred(name, tr, te, seed):
        ytr = np.log10(tr[f"P_total_{A0}"].values)
        pr_tr, pr_te = np.log10(tr[f"P_physlib2_{A0}"].values), np.log10(te[f"P_physlib2_{A0}"].values)
        if name == "LibPrior2Only":
            return pr_te + float(np.median(ytr - pr_tr))
        X = (lambda d: p27.Xof(d, "rtl")) if name == "PhysLib2XGB@rtl" else \
            (lambda d: np.c_[p27.Xof(d, "rtl"), d["ff_frac"].values, d[f"pffs_lib2_{A0}"].values])
        est, grid = p27.tabular_models(seed)["XGB"]
        return pr_te + p27.fit_tuned(est, grid, X(tr), ytr - pr_tr, tr.family.values).predict(X(te))
    preds = []
    for seed in SEEDS:
        for name in ["LibPrior2Only", "PhysLib2XGB@rtl", "PhysLib2XGB@rtl+seq"]:
            for tf in sorted(set(fam)):
                tr, te = B[fam != tf], B[fam == tf]
                p = fitpred(name, tr, te, seed)
                preds.append(pd.DataFrame(dict(key=te.key.values, family=tf, model=name, seed=seed, y=np.log10(te[f"P_total_{A0}"].values), pred=p)))
    P = pd.concat(preds, ignore_index=True)
    v15 = pd.read_csv(os.path.join(V15, "predictions", "lofo_predictions_with_ensemble.csv"))
    ALL = pd.concat([v15, P], ignore_index=True)
    P.to_csv(os.path.join(OUTD["predictions"], "lofo_prior2.csv"), index=False)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in ALL.groupby(["model", "seed"])])
    summ = per.groupby("model").agg(MALE=("MALE", "mean"), MdAPE=("MdAPE", "mean"), MAPE=("MAPE", "mean")).reset_index().sort_values("MALE")
    summ.to_csv(os.path.join(OUTD["tables"], "prior2_lofo_summary.csv"), index=False)
    st = p27.paired_stats(ALL, "PhysLib2XGB@rtl", ["PhysLibXGB@rtl", "PhysLibXGB@rtl+seq", "PhysLib2XGB@rtl+seq", "NNLS-energy", "LibPrior2Only", "LibPriorOnly", "PriorOnly"])
    st.to_csv(os.path.join(OUTD["tables"], "prior2_paired.csv"), index=False)
    # per-type prior comparison and cores
    rows = []
    for seed in [11, 22, 33, 44, 55]:
        for name in ["LibPrior2Only", "PhysLib2XGB@rtl", "PhysLib2XGB@rtl+seq"]:
            p = fitpred(name, B, C, seed)
            for k, yy, pp in zip(C.key, np.log10(C[f"P_total_{A0}"].values), p):
                rows.append(dict(model=name, seed=seed, key=k, y=yy, pred=pp, ratio=10 ** (yy - pp)))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUTD["predictions"], "cores_prior2.csv"), index=False)
    pd.DataFrame([dict(model=m, **p27.metrics(g.groupby("key").y.first(), g.groupby("key").pred.mean())) for m, g in R.groupby("model")]).to_csv(
        os.path.join(OUTD["tables"], "cores_prior2_metrics.csv"), index=False)
    log("\n" + summ.head(12).to_string(index=False))


# ------------------------------------------------------------------ stage R22: operator-graph (SOG) + density baseline
SOG_AND = {"$_AND_": 1, "$_NAND_": 1, "$_OR_": 1, "$_NOR_": 1, "$_ANDNOT_": 1, "$_ORNOT_": 1, "$_XOR_": 3, "$_XNOR_": 3, "$_MUX_": 3}
SOG_NOT = {"$_NAND_": 1, "$_OR_": 3, "$_NOR_": 2, "$_ANDNOT_": 1, "$_ORNOT_": 2, "$_XNOR_": 1, "$_MUX_": 1, "$_NOT_": 1, "$_XOR_": 2}


def sog_features(mod, act):
    cells, driver, fanout, pis = gate_graph(mod)
    P, D = density_propagation(cells, driver, pis, act)
    n_and = sum(SOG_AND.get(c["type"], 0) for c in cells)
    n_not = sum(SOG_NOT.get(c["type"], 0) for c in cells)
    n_ff = sum(1 for c in cells if c["ff"])
    outs = [c["out"] for c in cells if isinstance(c["out"], int)]
    dens = [D.get(o, 0.0) for o in outs]
    dfo = [D.get(o, 0.0) * fanout.get(o, 0) for o in outs]
    ffd = [D.get(c["out"], 0.0) for c in cells if c["ff"] and isinstance(c["out"], int)]
    w_and = sum(D.get(c["out"], 0.0) * SOG_AND.get(c["type"], 0) for c in cells if isinstance(c["out"], int))
    return dict(sog_and=n_and, sog_not=n_not, sog_ff=n_ff, sog_nodes=n_and + n_not + n_ff, dens_sum=sum(dens), dens_fo_sum=sum(dfo),
                dens_ff_sum=sum(ffd), dens_mean=(sum(dens) / len(dens)) if dens else 0.0, dens_and_sum=w_and,
                fo_sum=sum(fanout.get(o, 0) for o in outs), n_pi=len(pis))


SOG_COLS = ["sog_and", "sog_not", "sog_ff", "sog_nodes", "dens_sum", "dens_fo_sum", "dens_ff_sum", "dens_mean", "dens_and_sum", "fo_sum", "n_pi"]


@stage("R22")
def r22():
    import numpy as np, pandas as pd
    lib = "nangate45"
    frames = {}
    for kind, df in (("bench", bench_of(lib)), ("cores", cores_of(lib))):
        F = [sog_features(load_module(k), float(A0)) for k in df.key]
        for c in SOG_COLS:
            df[c] = [f[c] for f in F]
        frames[kind] = df
        df[["key", "family", "name"] + SOG_COLS].to_csv(os.path.join(OUTD["features"], f"sog_{kind}_{lib}.csv"), index=False)
    B, C = frames["bench"], frames["cores"]
    X = lambda d: np.log1p(d[SOG_COLS].clip(lower=0).astype(float).values)
    Xd = lambda d: np.c_[X(d), np.log1p(d[p27.FEATSETS["rtl"]].clip(lower=0).astype(float).values)]
    fam = B.family.values
    preds, rows = [], []
    for seed in SEEDS:
        for name, XX in (("SOG-XGB", X), ("SOG+RTL-XGB", Xd)):
            for tf in sorted(set(fam)):
                tr, te = B[fam != tf], B[fam == tf]
                est, grid = p27.tabular_models(seed)["XGB"]
                m = p27.fit_tuned(est, grid, XX(tr), np.log10(tr[f"P_total_{A0}"].values), tr.family.values)
                preds.append(pd.DataFrame(dict(key=te.key.values, family=tf, model=name, seed=seed, y=np.log10(te[f"P_total_{A0}"].values), pred=m.predict(XX(te)))))
    for seed in [11, 22, 33, 44, 55]:
        for name, XX in (("SOG-XGB", X), ("SOG+RTL-XGB", Xd)):
            est, grid = p27.tabular_models(seed)["XGB"]
            m = p27.fit_tuned(est, grid, XX(B), np.log10(B[f"P_total_{A0}"].values), B.family.values)
            for k, yy, pp in zip(C.key, np.log10(C[f"P_total_{A0}"].values), m.predict(XX(C))):
                rows.append(dict(model=name, seed=seed, key=k, y=yy, pred=pp, ratio=10 ** (yy - pp)))
    P = pd.concat(preds, ignore_index=True)
    P.to_csv(os.path.join(OUTD["predictions"], "lofo_sog.csv"), index=False)
    v15 = pd.read_csv(os.path.join(V15, "predictions", "lofo_predictions_with_ensemble.csv"))
    ALL = pd.concat([v15, P], ignore_index=True)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in ALL.groupby(["model", "seed"])])
    per.groupby("model").agg(MALE=("MALE", "mean"), MdAPE=("MdAPE", "mean"), MAPE=("MAPE", "mean"), Spearman=("Spearman", "mean")).reset_index().sort_values("MALE").to_csv(
        os.path.join(OUTD["tables"], "sog_lofo_summary.csv"), index=False)
    p27.paired_stats(ALL, "PhysLibXGB@rtl+seq", ["SOG-XGB", "SOG+RTL-XGB", "NNLS-energy", "XGB@rtl", "XGB@base"]).to_csv(
        os.path.join(OUTD["tables"], "sog_paired.csv"), index=False)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(OUTD["predictions"], "cores_sog.csv"), index=False)
    pd.DataFrame([dict(model=m, **p27.metrics(g.groupby("key").y.first(), g.groupby("key").pred.mean())) for m, g in R.groupby("model")]).to_csv(
        os.path.join(OUTD["tables"], "cores_sog_metrics.csv"), index=False)
    fam_t = pd.DataFrame([dict(model=m, family=f, **p27.metrics(g.y, g.pred)) for (m, f), g in P.groupby(["model", "family"])])
    fam_t.to_csv(os.path.join(OUTD["tables"], "sog_by_family.csv"), index=False)


# ------------------------------------------------------------------ stage R13: held-out core analysis
@stage("R13")
def r13():
    """Why are some cores under-predicted? Register-file flip-flops, flip-flop share of label and prior, label/prior ratio."""
    import numpy as np, pandas as pd
    from scipy.stats import spearmanr
    v15c = pd.read_csv(os.path.join(V15, "tables", "heldout_cores_per_core.csv"))
    RF = re.compile(r"(cpuregs|registerfile|register_file|regs\b|regfile|rf_ram|\\mem\b|memory\\)", re.I)
    rows = []
    for lib in ["nangate45", "sky130hd"]:
        for kind, df in (("core", cores_of(lib)), ("bench", bench_of(lib))):
            for _, r in df.iterrows():
                mod = load_module(r["key"])
                cells, driver, fanout, pis = gate_graph(mod)
                nn = defaultdict(str)
                for nm, n in mod["netnames"].items():          # every name of a bit, hidden ones included
                    for b in n["bits"]:
                        if isinstance(b, int):
                            nn[b] += " " + nm
                ffs = [c for c in cells if c["ff"] and isinstance(c["out"], int)]
                rf = sum(1 for c in ffs if RF.search(nn.get(c["out"], "") + " " + c["name"]))
                ratio = None
                if kind == "core":
                    sel = v15c[(v15c.key == r["key"]) & (v15c.model == "PhysLibXGB@rtl+seq")]
                    ratio = float(sel.ratio.iloc[0]) if len(sel) else None
                rows.append(dict(lib=lib, kind=kind, key=r["key"], family=r["family"], n_gates=int(r["n_gates"]), n_ff=int(r["DFF"]), ff_frac=float(r["ff_frac"]),
                                 rf_ff=rf, rf_ff_frac=rf / max(1, int(r["DFF"])), ff_fanout_mean=float(np.mean([fanout.get(c["out"], 0) for c in ffs])) if ffs else 0.0,
                                 label_seq_share=float(r[f"P_seq_{A0}"] / r[f"P_total_{A0}"]), prior_ff_share_lib=float(r[f"pffs_lib_{A0}"]),
                                 prior_ff_share_char=float(r[f"P_phys_ff_{A0}"] / r[f"P_phys_{A0}"]),
                                 label_over_physprior=float(r[f"P_total_{A0}"] / r[f"P_phys_{A0}"]), label_over_libprior=float(r[f"P_total_{A0}"] / r[f"P_physlib_{A0}"]),
                                 seq_ratio_true_pred=ratio))
    T = pd.DataFrame(rows)
    T.to_csv(os.path.join(OUTD["tables"], "cores_analysis.csv"), index=False)
    cols = ["ff_frac", "rf_ff_frac", "ff_fanout_mean", "label_seq_share", "prior_ff_share_char", "label_over_physprior", "label_over_libprior"]
    T.groupby(["lib", "kind"])[cols].median().reset_index().to_csv(os.path.join(OUTD["tables"], "cores_vs_bench_summary.csv"), index=False)
    corr = []
    for lib, g in T[(T.kind == "core") & T.seq_ratio_true_pred.notna()].groupby("lib"):
        for col in cols + ["n_gates"]:
            corr.append(dict(lib=lib, feature=col, spearman_with_log_ratio=float(spearmanr(g[col], np.log10(g.seq_ratio_true_pred)).correlation), n=len(g)))
    pd.DataFrame(corr).to_csv(os.path.join(OUTD["tables"], "cores_ratio_correlations.csv"), index=False)
    log("\n" + T[T.kind == "core"][["lib", "key", "n_ff", "rf_ff", "label_seq_share", "label_over_physprior", "seq_ratio_true_pred"]].round(3).to_string(index=False))


# ------------------------------------------------------------------ stage R21: graph models
def struct_graph(mod, prior_types, act, pmean):
    """Node features: one-hot type, prior energy, log fan-in, log fan-out, logic level / max level, log(1 + distance to the
    nearest flip-flop, forward or backward, capped at 16)."""
    import numpy as np
    cells, driver, fanout, pis = gate_graph(mod)
    idx = {i: k for k, i in enumerate(range(len(cells)))}
    edges = []
    for i, c in enumerate(cells):
        for b in c["ins"].values():
            j = driver.get(b)
            if j is not None:
                edges.append((j, i))
    order = comb_order(cells, driver)
    level = [0] * len(cells)
    preds = defaultdict(list)
    for j, i in edges:
        preds[i].append(j)
    for i in order:
        level[i] = 1 + max([level[j] if not cells[j]["ff"] else 0 for j in preds[i]] or [0])
    succ = defaultdict(list)
    for j, i in edges:
        succ[j].append(i)
    INF = 16
    dist = [INF] * len(cells)
    q = deque()
    for i, c in enumerate(cells):
        if c["ff"]:
            dist[i] = 0
            q.append(i)
    while q:
        i = q.popleft()
        if dist[i] >= INF:
            continue
        for k in succ[i] + preds[i]:
            if dist[k] > dist[i] + 1:
                dist[k] = dist[i] + 1
                q.append(k)
    lmax = max(level) if level else 1
    nt = len(p27.TYPE_VOCAB)
    x = np.zeros((len(cells), nt + 5), dtype=np.float32)
    pv = np.zeros(len(cells), dtype=np.float32)
    for i, c in enumerate(cells):
        t = p27.node_type(c["type"])
        x[i, p27.TYPE_VOCAB.index(t)] = 1
        pv[i] = prior_types.get(t, {}).get(act, 0.0) / pmean
        x[i, nt] = pv[i]
        x[i, nt + 1] = math.log1p(len(c["ins"]))
        x[i, nt + 2] = math.log1p(fanout.get(c["out"], 0))
        x[i, nt + 3] = level[i] / max(1, lmax)
        x[i, nt + 4] = math.log1p(dist[i])
    return x, pv, edges


def gnn_struct(B, C, act, seeds, budget):
    import numpy as np, pandas as pd, torch
    from torch_geometric.data import Data
    from torch_geometric.loader import DataLoader
    from torch_geometric.nn import SAGEConv, GINConv, global_mean_pool, global_add_pool
    from torch_geometric.utils import scatter
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    prior_types = json.load(open(os.path.join(V14, "features", "prior_per_type_nangate45.json")))
    pmean = float(np.mean([v[act] for v in prior_types.values()]))
    cache = os.path.join(OUTD["features"], "gnn_graphs")
    os.makedirs(cache, exist_ok=True)

    def build(df, ycol=True):
        out = []
        for i, k in enumerate(df.key):
            fp = os.path.join(cache, k + ".pt")
            if os.path.exists(fp):
                x, pv, ei = torch.load(fp)
            else:
                xx, pvv, ed = struct_graph(load_module(k), prior_types, act, pmean)
                x, pv = torch.tensor(xx), torch.tensor(pvv)
                ei = torch.tensor(np.array(ed, dtype=np.int64).T if ed else np.zeros((2, 0), dtype=np.int64))
                torch.save((x, pv, ei), fp)
            out.append(Data(x=x, edge_index=ei, pv=pv, y=torch.tensor([np.log10(df[f"P_total_{act}"].iloc[i])], dtype=torch.float32), idx=torch.tensor([i])))
        return out
    DB, DC = build(B), build(C)
    nf = DB[0].x.shape[1]

    class Net(torch.nn.Module):
        def __init__(s, kind, h=64):
            super().__init__()
            s.kind = kind
            if kind == "SAGE":
                s.c = torch.nn.ModuleList([SAGEConv(nf, h), SAGEConv(h, h), SAGEConv(h, h)])
            else:
                mlp = lambda i: torch.nn.Sequential(torch.nn.Linear(i, h), torch.nn.ReLU(), torch.nn.Linear(h, h))
                s.c = torch.nn.ModuleList([GINConv(mlp(nf)), GINConv(mlp(h)), GINConv(mlp(h))])
                s.ro = torch.nn.Sequential(torch.nn.Linear(2 * h, h), torch.nn.ReLU(), torch.nn.Linear(h, 1))
                torch.nn.init.zeros_(s.ro[-1].weight); torch.nn.init.zeros_(s.ro[-1].bias)
            s.out = torch.nn.Linear(h, 1)
            torch.nn.init.zeros_(s.out.weight); torch.nn.init.zeros_(s.out.bias)

        def forward(s, b):
            z = b.x
            for conv in s.c:
                z = torch.relu(conv(z, b.edge_index))
            g = torch.clamp(s.out(z).view(-1), -3, 3)
            tot = scatter(b.pv * torch.exp(g), b.batch, dim=0, dim_size=b.num_graphs, reduce="sum")
            o = torch.log10(tot + 1e-12) + math.log10(pmean)
            if s.kind == "GIN":
                gr = torch.cat([global_mean_pool(z, b.batch), torch.log1p(global_add_pool(z, b.batch).clamp(min=0))], 1)
                o = o + s.ro(gr).view(-1)
            return o

    def train(kind, tr, va, lr, epochs, seed):
        torch.manual_seed(seed); np.random.seed(seed)
        net = Net(kind).to(dev)
        off = torch.nn.Parameter(torch.zeros(1, device=dev))
        opt = torch.optim.Adam(list(net.parameters()) + [off], lr=lr, weight_decay=1e-4)
        ld = DataLoader(tr, batch_size=8, shuffle=True)
        best, best_ep, wait = 1e9, epochs, 0
        for ep in range(epochs):
            net.train()
            for b in ld:
                b = b.to(dev)
                loss = torch.nn.functional.smooth_l1_loss(net(b) + off, b.y, beta=0.1)
                opt.zero_grad(); loss.backward(); opt.step()
            if va is not None and (ep % 5 == 4):
                net.eval()
                with torch.no_grad():
                    e = float(np.mean([abs(float((net(v.to(dev)) + off).cpu()) - float(v.y)) for v in DataLoader(va, batch_size=1)]))
                if e < best - 1e-4:
                    best, best_ep, wait = e, ep + 1, 0
                else:
                    wait += 5
                    if wait >= 30:
                        break
        return net, off, best, best_ep

    def predict(net, off, data):
        net.eval()
        with torch.no_grad():
            return [float((net(d.to(dev)) + off).cpu()) for d in DataLoader(data, batch_size=1)]
    fam = B.family.values
    rows, crow, tune = [], [], []
    for kind in ["SAGE", "GIN"]:
        for seed in seeds:
            for tf in sorted(set(fam)):
                ck = os.path.join(OUTD["predictions"], f"gnn_{kind}_{seed}_{tf}.json")
                if os.path.exists(ck):
                    rows += json.load(open(ck)); continue
                trf = sorted(set(fam) - {tf})
                vf = trf[seed % len(trf)]                          # inner validation family (training families only)
                tr_i = [d for d, f in zip(DB, fam) if f not in (tf, vf)]
                va_i = [d for d, f in zip(DB, fam) if f == vf]
                cand = []
                for lr in (1e-3, 3e-3):
                    _, _, e, ep = train(kind, tr_i, va_i, lr, budget, seed)
                    cand.append((e, lr, ep))
                    tune.append(dict(kind=kind, seed=seed, test_family=tf, val_family=vf, lr=lr, val_MALE=e, best_epoch=ep))
                e, lr, ep = min(cand)
                net, off, _, _ = train(kind, [d for d, f in zip(DB, fam) if f != tf], None, lr, max(ep, 10), seed)
                te = [d for d, f in zip(DB, fam) if f == tf]
                p = predict(net, off, te)
                rr = [dict(key=B.key.iloc[int(d.idx)], family=tf, model=f"GNN-{kind}-tuned", seed=seed, y=float(d.y), pred=pp) for d, pp in zip(te, p)]
                json.dump(rr, open(ck, "w"))
                rows += rr
            # held-out cores: tune on all benchmark families with the same inner rule, then predict
            ckc = os.path.join(OUTD["predictions"], f"gnn_{kind}_{seed}_cores.json")
            if os.path.exists(ckc):
                crow += json.load(open(ckc)); continue
            fams = sorted(set(fam)); vf = fams[seed % len(fams)]
            cand = []
            for lr in (1e-3, 3e-3):
                _, _, e, ep = train(kind, [d for d, f in zip(DB, fam) if f != vf], [d for d, f in zip(DB, fam) if f == vf], lr, budget, seed)
                cand.append((e, lr, ep))
            e, lr, ep = min(cand)
            net, off, _, _ = train(kind, DB, None, lr, max(ep, 10), seed)
            p = predict(net, off, DC)
            rr = [dict(model=f"GNN-{kind}-tuned", seed=seed, key=C.key.iloc[i], y=float(DC[i].y), pred=pp, ratio=10 ** (float(DC[i].y) - pp)) for i, pp in enumerate(p)]
            json.dump(rr, open(ckc, "w"))
            crow += rr
    return pd.DataFrame(rows), pd.DataFrame(crow), pd.DataFrame(tune)


@stage("R21")
def r21():
    import numpy as np, pandas as pd
    B, C = bench_of("nangate45"), cores_of("nangate45")
    P, R, T = gnn_struct(B, C, A0, SEEDS, int(os.environ.get("P27_GNN_EPOCHS2", "200")))
    P.to_csv(os.path.join(OUTD["predictions"], "lofo_gnn_struct.csv"), index=False)
    R.to_csv(os.path.join(OUTD["predictions"], "cores_gnn_struct.csv"), index=False)
    T.to_csv(os.path.join(OUTD["tables"], "gnn_tuning.csv"), index=False)
    v15 = pd.read_csv(os.path.join(V15, "predictions", "lofo_predictions_with_ensemble.csv"))
    ALL = pd.concat([v15, P], ignore_index=True)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in ALL.groupby(["model", "seed"])])
    per.to_csv(os.path.join(OUTD["tables"], "gnn_struct_per_seed.csv"), index=False)
    per.groupby("model").agg(MALE=("MALE", "mean"), MALE_sd=("MALE", "std"), MdAPE=("MdAPE", "mean"), MAPE=("MAPE", "mean")).reset_index().sort_values("MALE").to_csv(
        os.path.join(OUTD["tables"], "gnn_struct_summary.csv"), index=False)
    p27.paired_stats(ALL, "NNLS-energy", ["GNN-SAGE-tuned", "GNN-GIN-tuned", "PhysiPower-GNN@graph", "PhysLibXGB@rtl+seq"]).to_csv(
        os.path.join(OUTD["tables"], "gnn_struct_paired.csv"), index=False)
    if len(R):
        pd.DataFrame([dict(model=m, **p27.metrics(g.groupby("key").y.first(), g.groupby("key").pred.mean())) for m, g in R.groupby("model")]).to_csv(
            os.path.join(OUTD["tables"], "cores_gnn_struct_metrics.csv"), index=False)


# ------------------------------------------------------------------ stage R11: workload activity and placement
PNR_REPO = ("https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts", "58710a4b342a6f8b3e4b1a87b51def0e2121bcc6",
            ["flow/platforms/nangate45/lef", "flow/platforms/nangate45/setRC.tcl"])
WL_REPOS = {"picorv32_full": ("https://github.com/YosysHQ/picorv32", "ef203c2b0a3fb793280f5114941416c425c5b461", ["picorv32.v", "dhrystone"]),
            "serv_full": ("https://github.com/olofk/serv", "f200eb2ed7b69ac1c6b8eddd47654522aeee5ce8", ["rtl", "servant", "bench", "sw"])}
RT_C = r"""
unsigned int __udivsi3(unsigned int n, unsigned int d){unsigned int q=0,r=0;for(int i=31;i>=0;i--){r=(r<<1)|((n>>i)&1);if(r>=d){r-=d;q|=1u<<i;}}return q;}
unsigned int __umodsi3(unsigned int n, unsigned int d){unsigned int r=0;for(int i=31;i>=0;i--){r=(r<<1)|((n>>i)&1);if(r>=d)r-=d;}return r;}
int __divsi3(int a,int b){int s=(a<0)^(b<0);unsigned int q=__udivsi3(a<0?-a:a,b<0?-b:b);return s?-(int)q:(int)q;}
int __modsi3(int a,int b){unsigned int r=__umodsi3(a<0?-a:a,b<0?-b:b);return a<0?-(int)r:(int)r;}
unsigned int __mulsi3(unsigned int a,unsigned int b){unsigned int r=0;while(b){if(b&1)r+=a;a<<=1;b>>=1;}return r;}
"""
LINK_LD = "SECTIONS { .memory 0x0 : { start.o(.text); *(.text*); *(.rodata*); *(.srodata*); *(.data*); *(.sdata*); *(.sbss*); *(.bss*); *(COMMON); end = .; } /DISCARD/ : { *(.comment) *(.riscv.attributes) *(.eh_frame*) } }\n"

TB_PICO = r"""`timescale 1 ns / 1 ps
module tb;
  reg clk = 1; reg resetn = 0; wire trap;
  always #5 clk = ~clk;
  initial begin repeat (20) @(posedge clk); resetn <= 1; end
  wire mem_valid, mem_instr; reg mem_ready = 0; wire [31:0] mem_addr, mem_wdata; wire [3:0] mem_wstrb; reg [31:0] mem_rdata = 0;
  picorv32 uut (.clk(clk), .resetn(resetn), .trap(trap), .mem_valid(mem_valid), .mem_instr(mem_instr), .mem_ready(mem_ready),
    .mem_addr(mem_addr), .mem_wdata(mem_wdata), .mem_wstrb(mem_wstrb), .mem_rdata(mem_rdata), .pcpi_wr(1'b0), .pcpi_rd(32'd0),
    .pcpi_wait(1'b0), .pcpi_ready(1'b0), .irq(32'd0));
  reg [7:0] memory [0:128*1024-1];
  integer i; initial begin for (i=0;i<128*1024;i=i+1) memory[i]=0; $readmemh("prog.hex", memory); end
  integer cyc = 0;
  initial begin $dumpfile("act.vcd"); $dumpvars(0, DUMPLIST); end
  always @(posedge clk) begin
    cyc <= cyc + 1; mem_ready <= 0;
    if (mem_valid && !mem_ready) begin
      mem_ready <= 1;
      if (mem_wstrb == 0) mem_rdata <= {memory[mem_addr+3],memory[mem_addr+2],memory[mem_addr+1],memory[mem_addr]};
      else if (mem_addr == 32'h1000_0000) begin $write("%c", mem_wdata[7:0]); $fflush; end
      else begin
        if (mem_wstrb[0]) memory[mem_addr+0] <= mem_wdata[7:0];
        if (mem_wstrb[1]) memory[mem_addr+1] <= mem_wdata[15:8];
        if (mem_wstrb[2]) memory[mem_addr+2] <= mem_wdata[23:16];
        if (mem_wstrb[3]) memory[mem_addr+3] <= mem_wdata[31:24];
      end
    end
    if (trap || cyc > PICOCAP) begin $display("\nEND cycles %0d trap %b", cyc, trap); $finish; end
  end
endmodule
"""
TB_SERV = r"""`timescale 1ns/1ps
module tb;
  reg clk = 0; reg rst = 1;
  always #31 clk = !clk;
  initial #200 rst = 0;
  wire [31:0] iadr, dadr, ddat; wire icyc, dwe, dcyc; wire [3:0] dsel; wire timer_irq, q;
  wire cpu_cyc = icyc | dcyc; wire [31:0] cpu_adr = icyc ? iadr : dadr; wire cpu_we = dcyc & dwe;
  wire is_mem = (cpu_adr[31:30] == 2'b00);
  wire [31:0] mem_rdt, timer_rdt; wire mem_ack; reg io_ack = 0; wire gpio_rdt;
  servant_ram #(.depth(8192), .memfile("prog.hex"), .RESET_STRATEGY("MINI")) ram (.i_wb_clk(clk), .i_wb_rst(rst), .i_wb_adr(cpu_adr[12:2]),
     .i_wb_dat(ddat), .i_wb_sel(dsel), .i_wb_we(cpu_we), .i_wb_cyc(cpu_cyc & is_mem), .o_wb_rdt(mem_rdt), .o_wb_ack(mem_ack));
  always @(posedge clk) begin io_ack <= 0; if (cpu_cyc & !is_mem & !io_ack) io_ack <= 1; if (rst) io_ack <= 0; end
  servant_timer #(.RESET_STRATEGY("MINI"), .WIDTH(32)) timer (.i_clk(clk), .i_rst(rst), .o_irq(timer_irq), .i_wb_cyc(cpu_cyc & cpu_adr[31]),
     .i_wb_we(cpu_we), .i_wb_dat(ddat), .o_wb_dat(timer_rdt));
  servant_gpio gpio (.i_wb_clk(clk), .i_wb_dat(ddat[0]), .i_wb_we(cpu_we), .i_wb_cyc(cpu_cyc & !is_mem & !cpu_adr[31]), .o_wb_rdt(gpio_rdt), .o_gpio(q));
  wire [31:0] rdt = is_mem ? mem_rdt : (cpu_adr[31] ? timer_rdt : {31'd0, gpio_rdt});
  wire ack = is_mem ? mem_ack : io_ack;
  serv_rf_top uut (.clk(clk), .i_rst(rst), .i_timer_irq(timer_irq), .o_ibus_adr(iadr), .o_ibus_cyc(icyc), .i_ibus_rdt(rdt), .i_ibus_ack(ack & icyc),
     .o_dbus_adr(dadr), .o_dbus_dat(ddat), .o_dbus_sel(dsel), .o_dbus_we(dwe), .o_dbus_cyc(dcyc), .i_dbus_rdt(rdt), .i_dbus_ack(ack & dcyc & !icyc),
     .i_ext_rd(32'd0), .i_ext_ready(1'b0));
  uart_decoder #(57600) dec (q);
  integer cyc = 0;
  initial begin $dumpfile("act.vcd"); $dumpvars(0, DUMPLIST); end
  always @(posedge clk) begin cyc <= cyc + 1; if (cyc == NCYC) begin $display("\nEND cycles %0d", cyc); $finish; end end
endmodule
"""


EXTRA = os.environ.get("P27_EXTRA_SRC", "/content/p27_extra")   # v1.6b: workload/layout sources on local disk (not Drive)


def fetch_extra():
    os.makedirs(EXTRA, exist_ok=True)
    for name, (url, commit, paths) in list(WL_REPOS.items()) + [("orfs_pnr", PNR_REPO)]:
        dst = os.path.join(EXTRA, name)
        marker = os.path.join(dst, ".p27_done_" + commit[:12])
        if os.path.exists(marker):
            continue
        shutil.rmtree(dst, ignore_errors=True)
        steps = [f"git clone -q --filter=blob:none --no-checkout {url} {dst}",
                 f"git -C {dst} sparse-checkout init --no-cone",
                 f"git -C {dst} sparse-checkout set --no-cone {' '.join('/' + p for p in paths)}",
                 f"git -C {dst} checkout -q {commit}"]
        for cmd in steps:
            code, o, e = p27.run(cmd, EXTRA, 1800)
            if code != 0:
                raise RuntimeError(f"{name}: '{cmd}' failed: {(o + e)[-600:]}")
        open(marker, "w").write(commit)
        log(f"fetched {name} @ {commit[:12]} into {dst}")


def build_dhrystone(d):
    src = os.path.join(EXTRA, "picorv32_full", "dhrystone")
    for f in ["dhry_1.c", "dhry_2.c", "dhry.h", "stdlib.c", "start.S"]:
        shutil.copy(os.path.join(src, f), d)
    t = open(os.path.join(d, "dhry_1.c")).read().replace("Number_Of_Runs = 100;", "Number_Of_Runs = 10;")
    open(os.path.join(d, "dhry_1.c"), "w").write(t)
    open(os.path.join(d, "rt.c"), "w").write(RT_C)
    open(os.path.join(d, "link.ld"), "w").write(LINK_LD)
    Z = f"{sys.executable} -m ziglang cc -target riscv32-freestanding-none -mcpu=generic_rv32 -O2 -DTIME -DRISCV -DUSE_MYSTDLIB -ffreestanding -fno-builtin -w " \
        "-Wno-error=implicit-int -Wno-error=implicit-function-declaration -Wno-error=int-conversion"
    for f in ["dhry_1.c", "dhry_2.c", "stdlib.c", "rt.c", "start.S"]:
        code, o, e = p27.run(f"{Z} -c {f} -o {os.path.splitext(f)[0]}.o", d, 600)
        assert code == 0, e[-800:]
    code, o, e = p27.run(f"{Z} -nostdlib -Wl,-T,link.ld -Wl,-e,start -o prog.elf start.o dhry_1.o dhry_2.o stdlib.o rt.o", d, 600)
    assert code == 0, e[-800:]
    from elftools.elf.elffile import ELFFile
    data = ELFFile(open(os.path.join(d, "prog.elf"), "rb")).get_section_by_name(".memory").data()
    open(os.path.join(d, "prog.hex"), "w").write("\n".join(f"{b:02x}" for b in data) + "\n")


def parse_vcd(path, clk_period_ps):
    """Toggle count and high time per dumped scalar bit. Returns {name: (toggles, high_ps)} and total time."""
    ids, val, last_t, high, tog = {}, {}, {}, defaultdict(int), defaultdict(int)
    scope, t = [], 0
    with open(path) as f:
        for line in f:
            if line.startswith("$var"):
                p = line.split()
                width, code, name = int(p[2]), p[3], p[4]
                rng = p[5] if len(p) > 6 and p[5].startswith("[") else ""
                ids.setdefault(code, []).append((name + rng, width))
            elif line.startswith("$enddefinitions"):
                break
        for line in f:
            c = line[0]
            if c == "#":
                t = int(line[1:])
            elif c in "01xz" and len(line) > 1:
                code = line[1:].strip()
                for nm in ids.get(code, []):
                    _upd(nm[0], c, t, val, last_t, high, tog)
            elif c == "b":
                bits, code = line[1:].split()
                for nm, width in ids.get(code, []):
                    bits_p = bits.rjust(width, "0" if bits[0] in "01" else bits[0])
                    base, lo = _range(nm, width)
                    for k in range(width):
                        _upd(f"{base}[{lo + width - 1 - k}]", bits_p[k], t, val, last_t, high, tog)
    for k, v in val.items():
        if v == "1":
            high[k] += t - last_t[k]
    return {k: (tog[k], high[k]) for k in set(val)}, t


def _range(nm, width):
    m = re.match(r"(.*)\[(\d+):(\d+)\]$", nm)
    if m:
        return m.group(1), int(m.group(3))
    return nm, 0


def _upd(k, c, t, val, last_t, high, tog):
    old = val.get(k)
    if old == "1":
        high[k] += t - last_t[k]
    if old is not None and old != c and old in "01" and c in "01":
        tog[k] += 1
    val[k] = c
    last_t[k] = t


def norm(n):
    return re.sub(r"[\\\s]", "", n)


@stage("R11")
def r11():
    import numpy as np, pandas as pd
    fetch_extra()
    lib = "nangate45"
    libfile = os.path.join(CFG["SRC"], CFG["LIBS"][lib])
    plat = os.path.join(EXTRA, "orfs_pnr", "flow", "platforms", "nangate45")
    rows = []
    for core in ["picorv32", "serv"]:
        d = os.path.join(CFG["WORK"], f"wl_{core}")
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        S = os.path.join(EXTRA, "serv_full")
        c = dict(family="riscv_heldout", name=core, keep_names=True, top="picorv32" if core == "picorv32" else "serv_rf_top",
                 path=[os.path.join(EXTRA, "picorv32_full", "picorv32.v")] if core == "picorv32" else sorted(glob.glob(f"{S}/rtl/*.v")))
        assert p27.yosys_pre(c, d)[0] == 0
        assert p27.yosys_map(d, libfile)[0] == 0
        nv = os.path.join(d, "net.v")
        txt = open(nv).read()
        if "wire signed" in txt:
            open(nv, "w").write(re.sub(r"\bwire signed\b", "wire", txt))
        open(os.path.join(d, "gen.ys"), "w").write("read_rtlil pre.il\nwrite_verilog -noattr gen.v\n")
        assert p27.run(f"{CFG['YOSYS']} -q gen.ys", d)[0] == 0
        gen = open(os.path.join(d, "gen.v")).read()
        # map flip-flop outputs and input ports of the mapped netlist to the simulated bits
        tcl = f"read_liberty {libfile}\nread_verilog net.v\nlink_design {c['top']}\nset f [open regmap.txt w]\n" \
              "foreach c [all_registers -cells] { foreach p [get_pins -of_objects $c -filter \"direction==output\"] { set n [get_nets -of_objects $p]; " \
              "if {$n != \"\"} { puts $f \"[get_full_name $p] [get_full_name $n]\" } } }\nclose $f\nexit\n"
        open(os.path.join(d, "map.tcl"), "w").write(tcl)
        assert p27.run(f"{CFG['STA']} -no_splash -exit map.tcl", d)[0] == 0
        lines = [l.split(" ", 1) for l in open(os.path.join(d, "regmap.txt")).read().splitlines() if " " in l]
        wanted = {re.sub(r"\[\d+\]$", "", n).lstrip("\\") for p, n in lines}
        regs = re.findall(r"^\s*reg\s+(?:\[[^\]]+\]\s+)?(\\\S+\s|\w+)\s*;", gen, re.M)
        ins = re.findall(r"^\s*input\s+(?:\[[^\]]+\]\s+)?(\\\S+\s|\w+)\s*;", gen, re.M)
        outs = re.findall(r"^\s*output\s+(?:\[[^\]]+\]\s+)?(\\\S+\s|\w+)\s*;", gen, re.M)
        wires = [w for w in re.findall(r"^\s*wire\s+(?:\[[^\]]+\]\s+)?(\\\S+\s|\w+)\s*;", gen, re.M) if w.strip().lstrip("\\") in wanted]
        dl = ", ".join("uut." + r.strip() + (" " if r.startswith("\\") else "") for r in dict.fromkeys(regs + ins + outs + wires))
        if core == "picorv32":
            build_dhrystone(d)
            tb = TB_PICO.replace("DUMPLIST", dl).replace("PICOCAP", os.environ.get("P27_PICO_CYCLES", "2000000"))
            extra = ""
            period_ps = 10000
        else:
            shutil.copy(os.path.join(S, "sw", "zephyr_hello.hex"), os.path.join(d, "prog.hex"))
            tb = TB_SERV.replace("DUMPLIST", dl).replace("NCYC", os.environ.get("P27_SERV_CYCLES", "1600000"))
            extra = " ".join(os.path.join(S, x) for x in ["servant/servant_ram.v", "servant/servant_timer.v", "servant/servant_gpio.v", "bench/uart_decoder.v"])
            period_ps = 62000
        open(os.path.join(d, "tb.v"), "w").write(tb)
        assert p27.run(f"{EDA}/iverilog -o sim.vvp tb.v gen.v {extra}", d)[0] == 0
        t0 = time.time()
        code, o, e = p27.run(f"{EDA}/vvp -N sim.vvp > sim.log 2>&1", d, 6 * 3600)
        simlog = open(os.path.join(d, "sim.log")).read()
        log(f"{core}: simulation {(time.time() - t0) / 60:.1f} min; tail: {simlog[-300:]!r}")
        acts, T = parse_vcd(os.path.join(d, "act.vcd"), period_ps)
        os.remove(os.path.join(d, "act.vcd"))
        ncyc = T / period_ps
        A = {norm(k): (tg / ncyc, hi / T if T else 0.5) for k, (tg, hi) in acts.items()}
        lines = [l.split(" ", 1) for l in open(os.path.join(d, "regmap.txt")).read().splitlines() if " " in l]
        act_tcl, hit, regact, miss = [], 0, [], []
        lines = [l for l in lines if not l[0].endswith("/QN")]
        for pin, net in lines:
            k = norm(net)
            if k not in A and k.endswith("[0]") and k[:-3] in A:     # one-bit vectors are dumped without an index
                k = k[:-3]
            if k in A:
                a, du = A[k]
                hit += 1
                regact.append(a)
                # v1.7 fix: OpenSTA 2.3's set_power_activity -pins ignores output pins (it only applies to input pins), so the
                # flip-flop outputs are annotated with the underlying command, which accepts any pin
                act_tcl.append(f"sta::set_power_pin_activity [get_pins {{{pin}}}] {a:.6g} {min(max(du, 0.0), 1.0):.4f}")
            else:
                miss.append(net)
        inact = []
        for r in ins:
            nm = r.strip().lstrip("\\")
            if nm in ("clk", "wb_clk"):
                continue
            bits = [k for k in A if k == norm(nm) or k.startswith(norm(nm) + "[")]
            for k in bits:
                a, du = A[k]
                port = k
                inact.append(f"catch {{set_power_activity -input_ports [get_ports {{{port}}}] -activity {a:.6g} -duty {min(max(du, 0.0), 1.0):.4f}}}")
        open(os.path.join(d, "act.tcl"), "w").write("\n".join(inact + act_tcl) + "\n")
        open(os.path.join(OUTD["logs"], f"workload_unmatched_{core}.txt"), "w").write("\n".join(miss))
        log(f"{core}: unmatched register nets (first 8): {miss[:8]}")
        log(f"{core}: {ncyc:.0f} cycles, {hit}/{len(lines)} register outputs annotated, mean register activity {np.mean(regact):.4f}")
        clk = "clk"
        for layout in (False, True):
            for mode in ("vectorless", "workload"):
                act = "set_power_activity -input -activity 0.1 -duty 0.5\n" if mode == "vectorless" else \
                      "set_power_activity -input -activity 0.1 -duty 0.5\nsource act.tcl\n"
                body = (f"read_lef {plat}/lef/NangateOpenCellLibrary.tech.lef\nread_lef {plat}/lef/NangateOpenCellLibrary.macro.mod.lef\n" if layout else "") + \
                       f"read_liberty {libfile}\nread_verilog net.v\nlink_design {c['top']}\n" \
                       f"create_clock -name clk -period {CFG['CLOCK_NS']} [get_ports {clk}]\n" \
                       f"set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports {clk}]]\n"
                if layout:
                    body += f"source {plat}/setRC.tcl\ninitialize_floorplan -utilization 40 -aspect_ratio 1 -core_space 2 -site FreePDK45_38x28_10R_NP_162NW_34O\n" \
                            "make_tracks\nplace_pins -hor_layers metal5 -ver_layers metal6\nglobal_placement -density 0.6\nestimate_parasitics -placement\n" \
                            "repair_design\ndetailed_placement\nclock_tree_synthesis -root_buf CLKBUF_X3 -buf_list CLKBUF_X3\nset_propagated_clock [all_clocks]\n" \
                            "estimate_parasitics -placement\ndetailed_placement\nestimate_parasitics -placement\n"
                body += act + "report_power\nexit\n"
                fn = f"pw_{mode}_{int(layout)}.tcl"
                open(os.path.join(d, fn), "w").write(body)
                tool = f"{EDA}/openroad" if layout else CFG["STA"]
                code, o, e = p27.run(f"{tool} -no_splash -exit {fn}", d, 3 * 3600)
                tot = {}
                for grp in ["Sequential", "Combinational", "Clock", "Macro", "Pad"]:
                    m = re.search(r"^" + grp + r"\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)", o, re.M)
                    if m:
                        tot[grp] = float(m.group(4))
                total = sum(tot.values()) if tot else float("nan")
                rows.append(dict(core=core, layout=layout, activity=mode, P_total=total, P_seq=tot.get("Sequential"), P_comb=tot.get("Combinational"),
                                 P_clock=tot.get("Clock"), cycles=ncyc, reg_annotated=hit, reg_total=len(lines), mean_reg_activity=float(np.mean(regact)),
                                 ok=code == 0 and total == total))
                log(f"{core} layout={layout} {mode}: {total:.4g} W {tot}")
    L = pd.DataFrame(rows)
    F = pd.read_csv(os.path.join(V15, "features", f"features_heldout_{lib}.csv")).set_index("key")
    L["v15_label_W"] = [float(F.loc[f"{lib}__riscv_heldout__{c}", f"P_total_{A0}"]) for c in L.core]
    L["ratio_to_v15_label"] = L.P_total / L.v15_label_W           # vectorless pre-layout must reproduce v1.5 (ratio 1)
    L.to_csv(os.path.join(OUTD["tables"], "workload_labels.csv"), index=False)
    # compare model predictions (v1.5 held-out predictions at 10% activity, seed means) with each label setting
    H = pd.read_csv(os.path.join(V15, "predictions", "heldout_cores_predictions.csv"))
    H = H[(H.lib == lib) & (H.activity.astype(str) == A0) & H.key.isin([f"{lib}__riscv_heldout__{c}" for c in ["picorv32", "serv"]])]
    pm = H.groupby(["key", "model"]).pred.mean().reset_index()
    cmp_rows = []
    for r in L.itertuples():
        key = f"{lib}__riscv_heldout__{r.core}"
        for m in pm[pm.key == key].itertuples():
            cmp_rows.append(dict(core=r.core, layout=r.layout, activity=r.activity, model=m.model, label_W=r.P_total, pred_W=10 ** m.pred,
                                 ratio_true_pred=r.P_total / 10 ** m.pred, abs_log10_err=abs(math.log10(r.P_total) - m.pred)))
    Cm = pd.DataFrame(cmp_rows)
    Cm.to_csv(os.path.join(OUTD["tables"], "workload_model_comparison.csv"), index=False)
    if len(Cm):
        rk = Cm.groupby(["layout", "activity", "model"]).abs_log10_err.mean().reset_index()
        rk["rank"] = rk.groupby(["layout", "activity"]).abs_log10_err.rank()
        rk.to_csv(os.path.join(OUTD["tables"], "workload_model_ranking.csv"), index=False)


def main():
    t0 = time.time()
    log(f"P27 REVISION v1.6 stages={STAGES} account={CFG['RUN_ACCOUNT']}")
    import pandas as pd
    v14p = pd.read_csv(os.path.join(V14, "predictions", "predictions_nangate45_act0.1.csv"))
    assert set(v14p.key) == set(bench_of("nangate45").key), "benchmark set differs from v1.4"
    for fn in (r31, r12, r22, r13, r11, r21):
        fn()
    lines = [f"# P27 REVISION v1.6 - {datetime.datetime.now():%Y-%m-%d %H:%M}", "", "| Stage | Status |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in STATUS.items()]
    for t in ["guardband_summary_v16_traincuts.csv", "prior2_lofo_summary.csv", "prior2_paired.csv", "cores_prior2_metrics.csv", "sog_lofo_summary.csv",
              "sog_paired.csv", "cores_sog_metrics.csv", "cores_analysis.csv", "cores_ratio_correlations.csv", "gnn_struct_summary.csv", "gnn_struct_paired.csv",
              "cores_gnn_struct_metrics.csv", "workload_labels.csv", "workload_model_ranking.csv"]:
        p = os.path.join(OUTD["tables"], t)
        if os.path.exists(p):
            lines += ["", f"## {t}", pd.read_csv(p).round(4).to_string(index=False)]
    open(os.path.join(OUT, "RESULTS_AUDIT_v16.md"), "w").write("\n".join(lines))
    zp = os.path.join(OUT, "P27_REVISION_v16_results.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(OUT):
            for fn in files:
                if fn.endswith(".zip") or "_files" in root or fn.endswith(".pt"):
                    continue
                z.write(os.path.join(root, fn), os.path.relpath(os.path.join(root, fn), OUT))
    failed = [k for k, v in STATUS.items() if v.startswith("FAILED")]
    log(f"total time {(time.time() - t0) / 60:.1f} min")
    log("failed stages: " + (", ".join(failed) if failed else "none"))


if __name__ == "__main__":
    main()
