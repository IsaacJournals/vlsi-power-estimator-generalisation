"""Held-out processor cores and guard bands (version 1.5). Runs on top of the STANDARD v1.4 outputs.

  A. Real held-out processor cores, never used for training, model selection or calibration: PicoRV32, SERV, DarkRISCV,
     FemtoRV32 (quark, electron, gracilis), labelled with the same open flow in both libraries.
  B. Finite-sample split-conformal one-sided upper bounds at several levels: constant, Mondrian by size and
     family-balanced calibration.
  C. Two models chosen after the v1.4 results and therefore exploratory (the held-out cores are their test):
     PhysLibXGB@rtl+seq and Ensemble-E (equal-weight log10 mean of NNLS-energy and PhysLibXGB@rtl+seq; no tuned weight).
Not covered: Ibex (SystemVerilog), commercial-tool labels, layout parasitics.

Inputs (read-only, from STANDARD v1.4): features/features_{lib}.csv, features/prior_per_type_{lib}.json,
features/prior_liberty_{lib}.json, predictions/predictions_nangate45_act0.1.csv. The benchmark set is rebuilt from the
v1.4 features with the v1.4 rules (no structural duplicates, label QC) and checked against the v1.4 predictions file.
"""
import os, sys, json, glob, shutil, time, zipfile, importlib.util, datetime, math

V14 = os.environ["P27_V14"]
OUT = os.environ["P27_OUT"]
PIPE = os.environ.get("P27_PIPE", "/content/P27_pipeline_v1.4.py")
os.makedirs(OUT, exist_ok=True)

# the v1.4 pipeline is imported unchanged (labelling flow, priors, features, models, statistics)
spec = importlib.util.spec_from_file_location("p27", PIPE)
p27 = importlib.util.module_from_spec(spec)
sys.modules["p27"] = p27          # worker processes resolve p27._label_job by name
spec.loader.exec_module(p27)
CFG, OUTD, log = p27.CFG, p27.OUTD, p27.log
CFG["MODEL_VERSION"] = "1.5-addon"
SEEDS = [11, 22, 33, 44, 55]                 # held-out cores: 5 seeds (cheap: one fit per seed)
LEVELS = [0.80, 0.85, 0.90, 0.95]
A0 = "0.1"
LIBS = ["nangate45", "sky130hd"]

p27.REPOS.update({
    "darkriscv": ("https://github.com/darklife/darkriscv", "09cd936333fddd2183ee006b6874e297033dc25d", ["rtl"]),
    "learnfpga": ("https://github.com/BrunoLevy/learn-fpga", "f5ada24ae6cca67d99889daec2c4ee44a6e59417", ["FemtoRV/RTL/PROCESSOR"]),
})
FEMTO = f"{CFG['SRC']}/learnfpga/FemtoRV/RTL/PROCESSOR"
CORES = [
    dict(family="riscv_heldout", name="picorv32", path=[f"{CFG['SRC']}/picorv32/picorv32.v"], top="picorv32", keep_names=True),
    dict(family="riscv_heldout", name="serv", path=None, top="serv_rf_top", keep_names=True),
    dict(family="riscv_heldout", name="darkriscv", path=[f"{CFG['SRC']}/darkriscv_p27/darkriscv.v", f"{CFG['SRC']}/darkriscv_p27/config.vh"],
         top="darkriscv", keep_names=True),
    dict(family="riscv_heldout", name="femtorv32_quark", path=[f"{FEMTO}/femtorv32_quark.v"], top="FemtoRV32", keep_names=True),
    dict(family="riscv_heldout", name="femtorv32_electron", path=[f"{FEMTO}/femtorv32_electron.v"], top="FemtoRV32", keep_names=True),
    dict(family="riscv_heldout", name="femtorv32_gracilis", path=[f"{FEMTO}/femtorv32_gracilis.v"], top="FemtoRV32", keep_names=True),
]
CAND = ["PhysLibXGB@rtl+seq", "Ensemble-E"]


def bench_of(lib):
    import pandas as pd
    df = pd.read_csv(os.path.join(V14, "features", f"features_{lib}.csv"))
    df["dup_of"] = df.dup_of.fillna("")
    return df[(df.dup_of == "") & ~df.qc_excluded & (df.family != "riscv")].reset_index(drop=True)


def label_cores():
    import pandas as pd
    p27.fetch_sources()
    CORES[1]["path"] = sorted(glob.glob(f"{CFG['SRC']}/serv/rtl/*.v"))
    dk = f"{CFG['SRC']}/darkriscv/rtl"          # darkriscv includes "../rtl/config.vh": point it at the copied file
    os.makedirs(f"{CFG['SRC']}/darkriscv_p27", exist_ok=True)
    for fn in ["darkriscv.v", "config.vh"]:
        t = open(f"{dk}/{fn}", errors="ignore").read().replace('`include "../rtl/config.vh"', '`include "config.vh"')
        open(f"{CFG['SRC']}/darkriscv_p27/{fn}", "w").write(t)
    for lib in LIBS:   # identical priors to v1.4 (characterise() reuses these files)
        for fn in [f"prior_per_type_{lib}.json", f"prior_liberty_{lib}.json"]:
            src = os.path.join(V14, "features", fn)
            if os.path.exists(src):
                shutil.copy(src, OUTD["features"])
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor
    nw = int(os.environ.get("P27_JOBS", str(max(1, min(4, os.cpu_count() or 1)))))
    recs = []
    with ProcessPoolExecutor(max_workers=nw, mp_context=mp.get_context("fork")) as ex:
        for r in ex.map(p27._label_job, [(c, LIBS) for c in CORES]):
            recs.extend(r)
    audit = pd.DataFrame([{k: r.get(k) for k in ["key", "lib", "family", "name", "status", "n_pre_cells", "n_ff", "t_pre", "t_map", "t_sta", "seconds", "msg"]} for r in recs])
    audit.to_csv(os.path.join(OUTD["data_audit"], "heldout_label_audit.csv"), index=False)
    log("\n" + audit[["key", "status", "n_pre_cells", "n_ff", "seconds"]].to_string(index=False))
    feats = {}
    for lib in LIBS:
        prior = p27.characterise(lib)
        plib = p27.liberty_analytic_prior(lib)
        if not any(r["status"] == "ok" and r["lib"] == lib for r in recs):
            continue
        df, _ = p27.build_features(recs, lib, prior, plib)
        ratio = pd.concat([df[f"P_total_{a}"] / df[f"P_phys_{a}"] for a in [str(x) for x in CFG["ACTIVITIES"]]], axis=1).max(axis=1)
        df["qc_ratio_max"], df["qc_excluded"] = ratio, ratio > CFG["QC_MAX_RATIO"]     # same pre-declared QC rule as v1.4
        df.to_csv(os.path.join(OUTD["features"], f"features_heldout_{lib}.csv"), index=False)
        feats[lib] = df
    return audit, feats


# ---------------------------------------------------------------- model zoo used for the held-out test and the guard bands
def fit_predict(name, tr, te, a, seed):
    """Train on data frame tr, predict log10 power for te. Every model as in v1.4 (same features, tuning and priors)."""
    import numpy as np
    y = np.log10(tr[f"P_total_{a}"].values)
    fam = tr.family.values
    if name == "Ensemble-E":
        return 0.5 * (fit_predict("NNLS-energy", tr, te, a, seed) + fit_predict("PhysLibXGB@rtl+seq", tr, te, a, seed))
    if name == "NNLS-energy":
        c = p27.nnls_energy(tr[p27.COUNT_COLS].values.astype(float), 10 ** y)
        return np.log10(np.maximum(np.c_[te[p27.COUNT_COLS].values.astype(float), np.ones(len(te))] @ c, 1e-15))
    if name in ("LibPriorOnly", "PriorOnly"):
        col = "P_physlib" if name == "LibPriorOnly" else "P_phys"
        return np.log10(te[f"{col}_{a}"].values) + float(np.median(y - np.log10(tr[f"{col}_{a}"].values)))
    if name == "Naive@gates":
        from sklearn.linear_model import LinearRegression
        return LinearRegression().fit(np.log1p(tr[["n_gates"]].values), y).predict(np.log1p(te[["n_gates"]].values))
    if name == "PhysLibXGB@rtl+seq":
        pr_tr, pr_te = np.log10(tr[f"P_physlib_{a}"].values), np.log10(te[f"P_physlib_{a}"].values)
        est, grid = p27.tabular_models(seed)["XGB"]
        return pr_te + p27.fit_tuned(est, grid, p27.Xseq(tr, a), y - pr_tr, fam).predict(p27.Xseq(te, a))
    if name in ("PhysLibXGB@rtl", "PhysXGB@rtl"):
        col = "P_physlib" if name == "PhysLibXGB@rtl" else "P_phys"
        pr_tr, pr_te = np.log10(tr[f"{col}_{a}"].values), np.log10(te[f"{col}_{a}"].values)
        est, grid = p27.tabular_models(seed)["XGB"]
        return pr_te + p27.fit_tuned(est, grid, p27.Xof(tr, "rtl"), y - pr_tr, fam).predict(p27.Xof(te, "rtl"))
    mname, fs = name.split("@")          # base-paper style and plain learners: LR/KNN/SVM/RF/XGB @ base|rtl|post
    est, grid = p27.tabular_models(seed)[mname]
    return p27.fit_tuned(est, grid, p27.Xof(tr, fs), y, fam).predict(p27.Xof(te, fs))


HELDOUT_MODELS = ["LR@base", "KNN@base", "SVM@base", "RF@base", "XGB@base", "XGB@rtl", "Naive@gates", "LibPriorOnly",
                  "NNLS-energy", "PhysLibXGB@rtl", "PhysLibXGB@rtl+seq", "Ensemble-E"]
GB_MODELS = ["PhysLibXGB@rtl", "PhysLibXGB@rtl+seq", "Ensemble-E", "NNLS-energy"]


def qhi(r, lev, w=None):
    """Finite-sample split-conformal quantile (ceil((n+1)lev)/n); with weights: weighted quantile, same correction."""
    import numpy as np
    r = np.asarray(r, float)
    if len(r) == 0:
        return float("inf")
    if w is None:
        return float(np.quantile(r, min(1.0, math.ceil((len(r) + 1) * lev) / len(r)), method="higher"))
    w = np.asarray(w, float) / np.sum(w)
    o = np.argsort(r)
    cw = np.cumsum(w[o])
    target = min(1.0, lev * (1 + 1 / len(r)))
    k = int(np.searchsorted(cw, target - 1e-12))
    return float(r[o][min(k, len(r) - 1)])


def oof_residuals(model, df, idx, a, seed):
    """Signed calibration residuals y - pred for rows idx: inner leave-one-family-out over the families in idx only."""
    import numpy as np
    fam = df.family.values
    res, rows = [], []
    for cf in sorted(set(fam[idx])):
        fi, ci = idx[fam[idx] != cf], idx[fam[idx] == cf]
        if len(fi) < 5:
            continue
        p = fit_predict(model, df.iloc[fi], df.iloc[ci], a, seed)
        res += list(np.log10(df[f"P_total_{a}"].values[ci]) - p)
        rows += list(ci)
    return np.array(res), np.array(rows, dtype=int)


def guard_bands(df, a, seed, models):
    """Outer leave-one-family-out. For each test family: calibration residuals from the training families only; upper
    bound rules: constant at LEVELS; Mondrian by size tertile (0.90); family-balanced weights (0.90; every calibration
    family gets equal total weight); Mondrian-size + family-balanced (0.90). Fixed +30/+50/+100% margins on the same circuits."""
    import numpy as np, pandas as pd
    fam = df.family.values
    lg = np.log10(df.n_gates.values + 1)
    cuts = np.quantile(lg, [1 / 3, 2 / 3])          # size tertiles from RTL gate counts (no labels used)
    sbin = np.digitize(lg, cuts)
    y = np.log10(df[f"P_total_{a}"].values)
    out = []
    for m in models:
        for tf in sorted(set(fam)):
            tr, te = np.where(fam != tf)[0], np.where(fam == tf)[0]
            r, ci = oof_residuals(m, df, tr, a, seed)
            cfam = fam[ci]
            w = np.array([1.0 / (cfam == f).sum() for f in cfam])
            p = fit_predict(m, df.iloc[tr], df.iloc[te], a, seed)
            q = {f"const@{lev:.2f}": qhi(r, lev) for lev in LEVELS}
            q["famw@0.90"] = qhi(r, 0.90, w)
            for j, i in enumerate(te):
                b = sbin[i]
                sel = sbin[ci] == b
                qm = qhi(r[sel], 0.90) if sel.sum() >= 8 else q["const@0.90"]
                qmw = qhi(r[sel], 0.90, w[sel]) if sel.sum() >= 8 else q["famw@0.90"]
                rr = y[i] - p[j]
                row = dict(model=m, seed=seed, key=df.key.iloc[i], family=tf, size_bin=int(b), y=y[i], pred=p[j], ratio=10 ** rr, n_cal=len(r))
                for k_, qq in list(q.items()) + [("mondsize@0.90", qm), ("mondsize_famw@0.90", qmw)]:
                    row[f"{k_}_cov"], row[f"{k_}_factor"] = bool(rr <= qq), 10 ** qq
                for mg in (0.30, 0.50, 1.00):
                    row[f"fixed+{int(mg * 100)}%_cov"], row[f"fixed+{int(mg * 100)}%_factor"] = bool(10 ** rr <= 1 + mg), 1 + mg
                out.append(row)
    return pd.DataFrame(out)


def heldout_test(bench, cores, a, lib):
    """Train on ALL benchmark families of this library; predict the held-out cores. Upper bounds for the cores are
    calibrated on leave-one-family-out residuals of the benchmark only (cores never used)."""
    import numpy as np, pandas as pd
    rows, gbr = [], []
    y = np.log10(cores[f"P_total_{a}"].values)
    allidx = np.arange(len(bench))
    for s in SEEDS:
        for m in HELDOUT_MODELS:
            p = fit_predict(m, bench, cores, a, s)
            for k, yy, pp in zip(cores.key, y, p):
                rows.append(dict(lib=lib, activity=a, model=m, seed=s, key=k, y=yy, pred=pp, ratio=10 ** (yy - pp), APE=float(abs(10 ** pp - 10 ** yy) / 10 ** yy)))
        if a == A0:
            for m in GB_MODELS:
                r, ci = oof_residuals(m, bench, allidx, a, s)
                cfam = bench.family.values[ci]
                w = np.array([1.0 / (cfam == f).sum() for f in cfam])
                p = fit_predict(m, bench, cores, a, s)
                q = {f"const@{lev:.2f}": qhi(r, lev) for lev in LEVELS}
                q["famw@0.90"] = qhi(r, 0.90, w)
                lb = np.log10(bench.n_gates.values + 1)
                cuts = np.quantile(lb, [1 / 3, 2 / 3])          # size tertiles of the benchmark (RTL gate counts only)
                bb = np.digitize(lb, cuts)[ci]
                for j, (k, yy, pp) in enumerate(zip(cores.key, y, p)):
                    cb = int(np.digitize(np.log10(cores.n_gates.values[j] + 1), cuts))
                    sel = bb == cb
                    qj = dict(q)
                    qj["mondsize@0.90"] = qhi(r[sel], 0.90) if sel.sum() >= 8 else q["const@0.90"]
                    qj["mondsize_famw@0.90"] = qhi(r[sel], 0.90, w[sel]) if sel.sum() >= 8 else q["famw@0.90"]
                    gbr.append(dict(lib=lib, model=m, seed=s, key=k, ratio=10 ** (yy - pp), size_bin=cb,
                                    **{f"{kk}_cov": bool(yy - pp <= qq) for kk, qq in qj.items()},
                                    **{f"{kk}_factor": 10 ** qq for kk, qq in qj.items()},
                                    **{f"fixed+{int(mg * 100)}%_cov": bool(10 ** (yy - pp) <= 1 + mg) for mg in (0.30, 0.50, 1.00)}))
    return pd.DataFrame(rows), pd.DataFrame(gbr)


def summarise_gb(G):
    import pandas as pd
    rules = sorted({c[:-4] for c in G.columns if c.endswith("_cov")})
    rows = []
    for (m, rule) in [(m, r) for m in G.model.unique() for r in rules]:
        g = G[G.model == m]
        fam_cov = g.groupby("family")[f"{rule}_cov"].mean()
        nfam = g.groupby("family").key.nunique()
        big = fam_cov[nfam[nfam >= 8].index]
        rows.append(dict(model=m, rule=rule, coverage=float(g[f"{rule}_cov"].mean()), mean_factor=float(g[f"{rule}_factor"].mean()),
                         median_factor=float(g[f"{rule}_factor"].median()), min_family_coverage_n8=float(big.min()),
                         worst_family=str(big.idxmin()), n_rows=len(g), n_circuits=g.key.nunique()))
    return pd.DataFrame(rows)


def main():
    import numpy as np, pandas as pd
    t0 = time.time()
    log(f"P27 ADD-ON v1.5 (on STANDARD v1.4 outputs {V14}) account={CFG['RUN_ACCOUNT']}")
    p27.micro_checkpoint("addon_start", "ON_OBJECTIVE", [V14], "v1.5 add-on: held-out cores, guard bands, post-hoc candidates")
    # 0. reproducibility check: the rebuilt benchmark set is exactly the v1.4 one
    benches = {l: bench_of(l) for l in LIBS}
    v14p = pd.read_csv(os.path.join(V14, "predictions", "predictions_nangate45_act0.1.csv"))
    assert set(v14p.key) == set(benches["nangate45"].key), "benchmark set differs from v1.4 predictions"
    log(f"benchmark rebuilt from v1.4 features: nangate45 {len(benches['nangate45'])}, sky130hd {len(benches['sky130hd'])} circuits (matches v1.4)")

    # C. post-hoc candidates on the v1.4 leave-one-family-out predictions (no refit; same seeds as v1.4)
    lofo = v14p[~v14p.model.str.contains(r"\[")]
    lofo = lofo[lofo.seed.isin([11, 22, 33])]
    en = lofo[lofo.model == "NNLS-energy"].merge(lofo[lofo.model == "PhysLibXGB@rtl+seq"][["key", "seed", "pred"]], on=["key", "seed"], suffixes=("", "_s"))
    en = en.assign(model="Ensemble-E", pred=(en.pred + en.pred_s) / 2).drop(columns="pred_s")
    lofo = pd.concat([lofo, en], ignore_index=True)
    lofo.to_csv(os.path.join(OUTD["predictions"], "lofo_predictions_with_ensemble.csv"), index=False)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in lofo.groupby(["model", "seed"])])
    summ = per.groupby("model").agg(MALE=("MALE", "mean"), MdAPE=("MdAPE", "mean"), MAPE=("MAPE", "mean"), R2_log=("R2_log", "mean"),
                                    Spearman=("Spearman", "mean"), n=("n", "first")).reset_index().sort_values("MALE")
    summ.to_csv(os.path.join(OUTD["tables"], "lofo_summary_v15.csv"), index=False)
    comps = ["NNLS-energy", "PhysLibXGB@rtl", "PhysLibXGB@rtl+seq", "PhysiPower-Hybrid", "PhysiPower-GNN@graph", "XGB@post", "XGB@rtl",
             "XGB@base", "RF@base", "LR@base", "SVM@base", "KNN@base"]
    pt = pd.concat([p27.paired_stats(lofo, "Ensemble-E", comps), p27.paired_stats(lofo, "PhysLibXGB@rtl+seq", [c for c in comps if c != "PhysLibXGB@rtl+seq"])],
                   ignore_index=True)
    pt.to_csv(os.path.join(OUTD["tables"], "paired_tests_v15.csv"), index=False)
    log("\n" + summ.head(12).to_string(index=False))

    # A. held-out real cores
    audit, cores = label_cores()
    p27.micro_checkpoint("heldout_labels", "ON_OBJECTIVE", [OUTD["data_audit"]], repr(audit.groupby(["lib", "status"]).size().to_dict()))
    H, HG = [], []
    for lib, C in cores.items():
        C = C[~C.qc_excluded].reset_index(drop=True)
        if C.empty:
            continue
        b = benches[lib]
        for a in [str(x) for x in CFG["ACTIVITIES"]]:
            h, hg = heldout_test(b, C, a, lib)
            H.append(h); HG.append(hg)
    H = pd.concat(H, ignore_index=True) if H else pd.DataFrame()
    HG = pd.concat(HG, ignore_index=True) if HG else pd.DataFrame()
    H.to_csv(os.path.join(OUTD["predictions"], "heldout_cores_predictions.csv"), index=False)
    HG.to_csv(os.path.join(OUTD["predictions"], "heldout_cores_guardbands.csv"), index=False)
    if len(H):
        hm = pd.DataFrame([dict(lib=l, activity=a, model=m, **p27.metrics(g.groupby("key").y.first(), g.groupby("key").pred.mean()),
                                worst_ratio=float(g.groupby("key").ratio.mean().max()), best_ratio=float(g.groupby("key").ratio.mean().min()))
                           for (l, a, m), g in H.groupby(["lib", "activity", "model"])]).sort_values(["lib", "activity", "MALE"])
        hm.to_csv(os.path.join(OUTD["tables"], "heldout_cores_metrics.csv"), index=False)
        hpc = H[H.activity == A0].groupby(["lib", "key", "model"]).agg(y=("y", "first"), pred=("pred", "mean"), ratio=("ratio", "mean")).reset_index()
        hpc.to_csv(os.path.join(OUTD["tables"], "heldout_cores_per_core.csv"), index=False)
        hp = pd.concat([p27.paired_stats(H[(H.lib == l) & (H.activity == A0)], "Ensemble-E", [m for m in HELDOUT_MODELS if m != "Ensemble-E"]).assign(lib=l)
                        for l in H.lib.unique()], ignore_index=True)
        hp.to_csv(os.path.join(OUTD["tables"], "heldout_cores_paired.csv"), index=False)
        log("\n" + hm[hm.activity == A0].to_string(index=False))
    if len(HG):
        rules = sorted({c[:-4] for c in HG.columns if c.endswith("_cov")})
        hgs = pd.DataFrame([dict(lib=l, model=m, rule=r_, coverage=float(g[f"{r_}_cov"].mean()),
                                 mean_factor=float(g[f"{r_}_factor"].mean()) if f"{r_}_factor" in g else float("nan"), n_rows=len(g))
                            for (l, m), g in HG.groupby(["lib", "model"]) for r_ in rules])
        hgs.to_csv(os.path.join(OUTD["tables"], "heldout_cores_guardband_summary.csv"), index=False)
    p27.micro_checkpoint("heldout_test", "ON_OBJECTIVE", [OUTD["tables"]])

    # B. guard bands on the benchmark (leave-one-family-out), nangate45, activity 0.1, seeds as v1.4
    G = pd.concat([guard_bands(benches["nangate45"], A0, s, GB_MODELS) for s in [11, 22, 33]], ignore_index=True)
    G.to_csv(os.path.join(OUTD["predictions"], "guardbands_v15.csv"), index=False)
    gs = summarise_gb(G)
    gs.to_csv(os.path.join(OUTD["tables"], "guardband_summary_v15.csv"), index=False)
    gf = pd.concat([G.groupby(["model", "family"])[[c for c in G.columns if c.endswith("_cov")]].mean().reset_index()], ignore_index=True)
    gf.to_csv(os.path.join(OUTD["tables"], "guardband_by_family_v15.csv"), index=False)
    p27.micro_checkpoint("guardbands", "ON_OBJECTIVE", [OUTD["tables"]])

    # ---------------- audit
    L = lambda ok, amber=False: "🟢" if ok else ("🟡" if amber else "🔴")
    def row(m, rule):
        r = gs[(gs.model == m) & (gs.rule == rule)]
        return r.iloc[0] if len(r) else None
    best = gs[(gs.rule.str.contains("@0.90")) & (gs.coverage >= 0.90)].sort_values("mean_factor")
    best_ok = best[best.min_family_coverage_n8 >= 0.80]
    b0 = best_ok.iloc[0] if len(best_ok) else (best.iloc[0] if len(best) else gs[gs.rule.str.contains("@0.90")].sort_values("coverage").iloc[-1])
    f30, f50 = row(b0.model, "fixed+30%"), row(b0.model, "fixed+50%")
    sE = summ.set_index("model")
    ptE = pt[(pt.reference == "Ensemble-E")].set_index("comparator")
    lines = [f"# P27 RESULTS_AUDIT - ADD-ON v1.5 (on STANDARD v1.4) - {datetime.datetime.now():%Y-%m-%d %H:%M}", "",
             "Post hoc (stated): candidates PhysLibXGB@rtl+seq and Ensemble-E were chosen after the v1.4 results; the held-out real cores are their first test. "
             "Benchmark = the 95 v1.4 circuits (nangate45, activity 0.1, leave-one-family-out). Primary error MALE = mean |log10 error|.", "",
             "| Item | Light | Why (one line) |", "|---|---|---|"]
    if "Ensemble-E" in sE.index:
        e, nn = sE.loc["Ensemble-E"], sE.loc["NNLS-energy"]
        pE = ptE.loc["NNLS-energy", "p_holm"] if "NNLS-energy" in ptE.index else float("nan")
        lines.append(f"| C1 Ensemble-E on benchmark (LOFO) | {L(e.MALE < nn.MALE and pE < 0.05, e.MALE <= nn.MALE)} | MALE {e.MALE:.3f} vs NNLS-energy {nn.MALE:.3f} (Holm p {pE:.3f}); vs XGB@base {sE.loc['XGB@base'].MALE:.3f} |")
    if len(H):
        hh = hm[(hm.activity == A0)]
        for l in hh.lib.unique():
            x = hh[hh.lib == l].set_index("model")
            bestm = x.MALE.idxmin()
            lines.append(f"| A1 Held-out cores {l} (n = {int(x.n.max())}) | {L(x.loc['Ensemble-E'].MALE <= x.loc['XGB@base'].MALE, True)} | "
                         f"best {bestm} MALE {x.MALE.min():.3f}; Ensemble-E {x.loc['Ensemble-E'].MALE:.3f}; +seq {x.loc['PhysLibXGB@rtl+seq'].MALE:.3f}; "
                         f"NNLS-energy {x.loc['NNLS-energy'].MALE:.3f}; XGB@base {x.loc['XGB@base'].MALE:.3f} |")
    lines.append(f"| B1 Guard band reaches >= 0.90 on unseen families with every family (n >= 8) >= 0.80 | {L(len(best_ok) > 0, len(best) > 0)} | "
                 f"{b0.model} / {b0.rule}: coverage {b0.coverage:.2f}, mean factor {b0.mean_factor:.2f}x, worst family {b0.worst_family} {b0.min_family_coverage_n8:.2f}; "
                 f"fixed +30% {f30.coverage:.2f}, +50% {f50.coverage:.2f} |")
    if len(HG):
        hx = hgs[(hgs.model == b0.model) & (hgs.rule == b0.rule)]
        lines.append(f"| B2 Same rule on held-out cores | {L(len(hx) and hx.coverage.min() >= 0.80, True)} | " +
                     "; ".join(f"{r.lib} coverage {r.coverage:.2f} (mean factor {r.mean_factor:.2f}x)" for r in hx.itertuples()) + " |")
    lines += ["", "## Benchmark LOFO summary (v1.4 predictions + Ensemble-E)", summ.to_string(index=False), "",
              "## Paired tests (Wilcoxon on |log10 error|, Holm)", pt[["reference", "comparator", "n_circuits", "MALE_ref", "MALE_comp", "ref_better_share", "p_wilcoxon", "p_holm"]].to_string(index=False), "",
              "## Guard bands (benchmark, LOFO)", gs.to_string(index=False), ""]
    if len(H):
        lines += ["## Held-out cores - label audit", audit.to_string(index=False), "",
                  "## Held-out cores - metrics (mean over 5 seeds)", hm.to_string(index=False), "",
                  "## Held-out cores - per core (activity 0.1)", hpc.pivot_table(index=["lib", "key"], columns="model", values="ratio").round(2).to_string(), ""]
    if len(HG):
        lines += ["## Held-out cores - guard bands (calibrated on benchmark only)", hgs.to_string(index=False), ""]
    lines += ["## GATE_CHANGELOG (v1.5 add-on, 12 Dec 2026)",
              "- Post hoc after v1.4: candidates PhysLibXGB@rtl+seq and Ensemble-E (equal weights, no tuning); guard-band rules family-balanced and Mondrian-size added; levels 0.80-0.95 reported as a curve. The held-out cores are the confirmatory test.",
              "- v1.4 gates N2/N3/N4 and their results are unchanged and remain reported.", "",
              "Fidelity notes: as v1.4 (open-tool labels, vectorless activity, no wire-load model or clock tree). Cores: memories (register files) mapped to flip-flops; asynchronous resets converted (async2sync)."]
    open(os.path.join(OUT, "RESULTS_AUDIT_v15.md"), "w").write("\n".join(lines))
    req = ["RESULTS_AUDIT_v15.md", "tables/lofo_summary_v15.csv", "tables/paired_tests_v15.csv", "tables/guardband_summary_v15.csv",
           "tables/guardband_by_family_v15.csv", "tables/heldout_cores_metrics.csv", "tables/heldout_cores_per_core.csv",
           "tables/heldout_cores_guardband_summary.csv", "data_audit/heldout_label_audit.csv"]
    missing = [r for r in req if not os.path.exists(os.path.join(OUT, r))]
    zp = os.path.join(OUT, "P27_ADDON_v15_results.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(OUT):
            for fn in files:
                if fn.endswith(".zip") or "_files" in root:
                    continue
                z.write(os.path.join(root, fn), os.path.relpath(os.path.join(root, fn), OUT))
    log(f"total time {(time.time() - t0) / 60:.1f} min")
    log("missing outputs: " + (", ".join(missing) if missing else "none"))


if __name__ == "__main__":
    main()
