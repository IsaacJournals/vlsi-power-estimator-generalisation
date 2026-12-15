"""Further analyses (version 1.7). Builds on v1.4, v1.5 and v1.6 (functions imported from P27_revision_v1.6.py;
inputs read-only). Outputs go to P27_OUT.

  B31  size-grouped and constant bounds at nominal 0.80, 0.85 and 0.90 (training-only tertile cuts); per test family and
       tertile, the calibration size n and the order statistic k = ceil((n+1)(1-alpha)) used.
  S1   operator-graph densities weighted by liberty energies: node-level liberty v2 prior with the propagated transition
       density of each node instead of a uniform activity; prior-only, +XGB@rtl, +XGB@rtl+seq; LOFO and cores (Nangate45, 10%).
  C1   register files on the six cores (Nangate45, 10%): per-instance power of register-file flip-flops (OpenSTA), and labels
       under ideal clock gating (register-file flip-flops keep leakage only) and macro exclusion; model ratios against both.
  W1   PicoRV32 running Dhrystone on the mapped Nangate45 netlist (cell models generated from the liberty functions):
       a 30,000-cycle window with every cell output annotated, compared with vectorless, inputs-only, flip-flops-only and
       inputs+flip-flops annotation on the same window.
  X1   cross-node transfer in both directions (45 -> 130 nm and 130 -> 45 nm) by prior swapping, and coverage of constant
       and size-grouped 0.90 bounds calibrated on the source node.
  G2   tuned GNN-SAGE and GNN-GIN on the six cores at 45 nm (5%, 20%) and 130 nm (5%, 10%, 20%).
  G1   GNN ablation under LOFO (Nangate45, 10%): PhysiPower-GNN as in v1.4 (48 hidden, 250 epochs); the same with
       family-held-out early stopping; 64 hidden; structural features; GIN without the pooling correction. Peak GPU
       memory, time per epoch, and a single-graph pass on the largest circuits.
"""
import os, sys, json, re, math, time, shutil, zipfile, importlib.util, datetime, traceback, subprocess
from collections import defaultdict

OUT = os.environ["P27_OUT"]
os.makedirs(OUT, exist_ok=True)
os.environ.setdefault("P27_STAGES", "none")          # v1.6 module: import only
spec = importlib.util.spec_from_file_location("rev16", os.environ.get("P27_REV16", "/content/P27_revision_v1.6.py"))
rev = importlib.util.module_from_spec(spec)
sys.modules["rev16"] = rev
spec.loader.exec_module(rev)
p27 = rev.p27
CFG, OUTD, log = p27.CFG, p27.OUTD, p27.log
CFG["MODEL_VERSION"] = "1.7-revision2"
V14, V15, V16 = rev.V14, rev.V15, os.environ["P27_V16"]
A0 = "0.1"
SEEDS = [int(x) for x in os.environ.get("P27_SEEDS17", "11,22,33").split(",")]
STAGES = os.environ.get("P27_STAGES17", "B31,S1,C1,W1,R11b,X1,G2,G1").split(",")
EDA = rev.EDA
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
                return r
            except Exception as e:
                STATUS[name] = f"FAILED: {type(e).__name__}: {str(e)[:300]}"
                log(traceback.format_exc())
                return None
        return run
    return deco


def T(name):
    return os.path.join(OUTD["tables"], name)


def Pp(name):
    return os.path.join(OUTD["predictions"], name)


def a15():
    if "a15" in sys.modules:
        return sys.modules["a15"]
    s = importlib.util.spec_from_file_location("a15", os.environ.get("P27_ADDON", "/content/P27_addon_v1.5.py"))
    m = importlib.util.module_from_spec(s)
    sys.modules["a15"] = m
    s.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ B31
@stage("B31")
def b31():
    import numpy as np, pandas as pd
    m15 = a15()
    df = rev.bench_of("nangate45")
    fam = df.family.values
    lg = np.log10(df.n_gates.values + 1)
    y = np.log10(df[f"P_total_{A0}"].values)
    LV = [0.80, 0.85, 0.90]
    rows, krow = [], []
    for seed in SEEDS:
        for m in (os.environ["P27_GB_MODELS"].split(",") if os.environ.get("P27_GB_MODELS") else m15.GB_MODELS):
            for tf in sorted(set(fam)):
                tr, te = np.where(fam != tf)[0], np.where(fam == tf)[0]
                cuts = np.quantile(lg[tr], [1 / 3, 2 / 3])
                sbin = np.digitize(lg, cuts)
                r, ci = m15.oof_residuals(m, df, tr, A0, seed)
                cfam = fam[ci]
                w = np.array([1.0 / (cfam == f).sum() for f in cfam])
                p = m15.fit_predict(m, df.iloc[tr], df.iloc[te], A0, seed)
                for b in (0, 1, 2):
                    sel = sbin[ci] == b
                    n = int(sel.sum())
                    for lev in LV:
                        k = math.ceil((n + 1) * lev)
                        krow.append(dict(model=m, seed=seed, test_family=tf, size_bin=b, n_cal=n, n_cal_families=len(set(cfam[sel])),
                                         level=lev, k=k, k_over_n=k / max(n, 1), q=m15.qhi(r[sel], lev) if n >= 8 else float("nan")))
                for j, i in enumerate(te):
                    rr = y[i] - p[j]
                    sel = sbin[ci] == sbin[i]
                    row = dict(model=m, seed=seed, key=df.key.iloc[i], family=tf, size_bin=int(sbin[i]))
                    for lev in LV:
                        qc = m15.qhi(r, lev)
                        qm = m15.qhi(r[sel], lev) if sel.sum() >= 8 else qc
                        qmw = m15.qhi(r[sel], lev, w[sel]) if sel.sum() >= 8 else m15.qhi(r, lev, w)
                        for nm, q in ((f"const@{lev:.2f}", qc), (f"mondsize@{lev:.2f}", qm), (f"mondsize_famw@{lev:.2f}", qmw)):
                            row[f"{nm}_cov"], row[f"{nm}_factor"] = bool(rr <= q), 10 ** q
                    rows.append(row)
    G = pd.DataFrame(rows)
    G.to_csv(Pp("guardbands_v17_levels.csv"), index=False)
    S = m15.summarise_gb(G)
    med = []
    for m, g in G.groupby("model"):
        for c in [c[:-4] for c in G.columns if c.endswith("_cov")]:
            med.append(dict(model=m, rule=c, median_factor=float(g[f"{c}_factor"].median())))
    if "median_factor" not in S.columns:
        S = S.merge(pd.DataFrame(med), on=["model", "rule"], how="left")
    S.to_csv(T("guardband_levels_summary.csv"), index=False)
    K = pd.DataFrame(krow)
    K.to_csv(T("guardband_tertile_order_statistics.csv"), index=False)
    K.groupby(["size_bin", "level"]).agg(n_cal_median=("n_cal", "median"), n_cal_min=("n_cal", "min"), k_over_n_median=("k_over_n", "median"),
                                         families_median=("n_cal_families", "median")).reset_index().to_csv(T("guardband_tertile_order_summary.csv"), index=False)
    log("\n" + S[S.rule.str.startswith("mond") | S.rule.str.startswith("const")].round(3).to_string(index=False))


# ------------------------------------------------------------------ S1
def prior_dens(mod, LC, act):
    """Liberty v2 node energies with the propagated transition density of each node (Najm) instead of a uniform activity."""
    cells, driver, fanout, pis = rev.gate_graph(mod)
    P, D = rev.density_propagation(cells, driver, pis, act)
    f = 1e9 / CFG["CLOCK_NS"]
    cin = sum(v["cin"] for k, v in LC.items() if k != "FF") / (len(LC) - 1)
    tot, ff = 0.0, 0.0
    for c in cells:
        pt = p27.prior_type(c["type"])
        if pt is None or pt not in LC:
            continue
        L = LC[pt]
        d = D.get(c["out"], act) if isinstance(c["out"], int) else act
        e = d * f * (0.5 * fanout.get(c["out"], 0) * cin * L["vdd"] ** 2 + L["e_int"]) + L["leak"]
        if pt == "FF":
            e += f * (2 * L["e_clk"] + L["clkcap"] * L["vdd"] ** 2)
            ff += e
        tot += e
    return tot, ff


@stage("S1")
def s1():
    import numpy as np, pandas as pd
    LC = json.load(open(os.path.join(V16, "features", "liberty_cells_nangate45.json")))
    fr = {}
    for kind in ("bench", "cores"):
        df = pd.read_csv(os.path.join(V16, "features", f"features_prior2_{kind}_nangate45.csv"))
        sog = pd.read_csv(os.path.join(V16, "features", f"sog_{kind}_nangate45.csv"))
        df = df.merge(sog[["key"] + [c for c in sog.columns if c.startswith(("sog_", "dens_", "fo_", "n_pi"))]], on="key")
        v = [prior_dens(rev.load_module(k), LC, float(A0)) for k in df.key]
        df["P_dens"] = [x[0] for x in v]
        df["pffs_dens"] = [x[1] / x[0] if x[0] > 0 else 0 for x in v]
        fr[kind] = df
        df.to_csv(os.path.join(OUTD["features"], f"features_densprior_{kind}_nangate45.csv"), index=False)
    B, C = fr["bench"], fr["cores"]
    fam = B.family.values

    def fitpred(name, tr, te, seed):
        ytr = np.log10(tr[f"P_total_{A0}"].values)
        ptr, pte = np.log10(tr.P_dens.values), np.log10(te.P_dens.values)
        if name == "DensPriorOnly":
            return pte + float(np.median(ytr - ptr))
        X = (lambda d: p27.Xof(d, "rtl")) if name == "DensXGB@rtl" else (lambda d: np.c_[p27.Xof(d, "rtl"), d.ff_frac.values, d.pffs_dens.values])
        est, grid = p27.tabular_models(seed)["XGB"]
        return pte + p27.fit_tuned(est, grid, X(tr), ytr - ptr, tr.family.values).predict(X(te))
    MODELS = ["DensPriorOnly", "DensXGB@rtl", "DensXGB@rtl+seq"]
    preds, rows = [], []
    for seed in SEEDS:
        for name in MODELS:
            for tf in sorted(set(fam)):
                tr, te = B[fam != tf], B[fam == tf]
                preds.append(pd.DataFrame(dict(key=te.key.values, family=tf, model=name, seed=seed, y=np.log10(te[f"P_total_{A0}"].values),
                                               pred=fitpred(name, tr, te, seed))))
    for seed in [11, 22, 33, 44, 55]:
        for name in MODELS:
            for k, yy, pp in zip(C.key, np.log10(C[f"P_total_{A0}"].values), fitpred(name, B, C, seed)):
                rows.append(dict(model=name, seed=seed, key=k, y=yy, pred=pp))
    P = pd.concat(preds, ignore_index=True)
    P.to_csv(Pp("lofo_densprior.csv"), index=False)
    R = pd.DataFrame(rows)
    R.to_csv(Pp("cores_densprior.csv"), index=False)
    prev = pd.concat([pd.read_csv(os.path.join(V15, "predictions", "lofo_predictions_with_ensemble.csv"))] +
                     [pd.read_csv(os.path.join(V16, "predictions", f)) for f in ("lofo_prior2.csv", "lofo_sog.csv")], ignore_index=True)
    ALL = pd.concat([prev, P], ignore_index=True)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in ALL.groupby(["model", "seed"])])
    per.groupby("model").mean(numeric_only=True).reset_index().sort_values("MALE").to_csv(T("densprior_lofo_summary.csv"), index=False)
    p27.paired_stats(ALL, "DensXGB@rtl+seq", ["DensXGB@rtl", "DensPriorOnly", "LibPrior2Only", "PhysLib2XGB@rtl+seq", "PhysLibXGB@rtl+seq",
                                               "SOG-XGB"]).to_csv(T("densprior_paired.csv"), index=False)
    g = R.groupby(["model", "key"]).agg(y=("y", "first"), pred=("pred", "mean")).reset_index()
    pd.DataFrame([dict(model=m, **p27.metrics(d.y, d.pred)) for m, d in g.groupby("model")]).to_csv(T("cores_densprior_metrics.csv"), index=False)
    g.assign(ratio=10 ** (g.y - g.pred)).to_csv(T("cores_densprior_ratios.csv"), index=False)
    log("\n" + pd.read_csv(T("densprior_lofo_summary.csv")).head(15).round(3).to_string(index=False))


# ------------------------------------------------------------------ C1
RF_TCL = r"""
set rf_re {(?i)(cpuregs|registerfile|register_file|regs\y|regfile|rf_ram|\\mem\y|memory\\)}
set f [open rfcells.txt w]
foreach c [all_registers -cells] {
  set hit 0
  foreach p [get_pins -of_objects $c -filter "direction==output"] {
    set n [get_nets -of_objects $p]
    if {$n != "" && [regexp $rf_re [get_full_name $n]]} { set hit 1 }
  }
  puts $f "[get_full_name $c] $hit"
}
close $f
"""


@stage("C1")
def c1():
    import numpy as np, pandas as pd
    m15 = a15()
    lib = "nangate45"
    libfile = os.path.join(CFG["SRC"], CFG["LIBS"][lib])
    import glob
    p27.fetch_sources()
    m15.CORES[1]["path"] = sorted(glob.glob(f"{CFG['SRC']}/serv/rtl/*.v"))
    if not os.path.exists(f"{CFG['SRC']}/darkriscv_p27/darkriscv.v"):      # created by the v1.5 run; rebuilt only if missing
        os.makedirs(f"{CFG['SRC']}/darkriscv_p27", exist_ok=True)
        for fn in ["darkriscv.v", "config.vh"]:
            t = open(f"{CFG['SRC']}/darkriscv/rtl/{fn}", errors="ignore").read().replace('`include "../rtl/config.vh"', '`include "config.vh"')
            open(f"{CFG['SRC']}/darkriscv_p27/{fn}", "w").write(t)
    F15 = pd.read_csv(os.path.join(V15, "features", "features_heldout_nangate45.csv")).set_index("key")
    rows = []
    for c in m15.CORES:
        key = f"{lib}__riscv_heldout__{c['name']}"
        d = os.path.join(CFG["WORK"], "c1_" + c["name"])
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        assert p27.yosys_pre(c, d)[0] == 0, "yosys_pre"
        assert p27.yosys_map(d, libfile)[0] == 0, "yosys_map"
        nv = os.path.join(d, "net.v")
        t = open(nv).read()
        if "wire signed" in t:
            open(nv, "w").write(re.sub(r"\bwire signed\b", "wire", t))
        js = json.load(open(os.path.join(d, "pre_net.json")))
        mods = {k: v for k, v in js["modules"].items() if not v.get("attributes", {}).get("blackbox")}
        clk = p27.clock_port(mods.get(c["top"], list(mods.values())[0])) or "clk"     # DarkRISCV's clock port is CLK
        tcl = (f"read_liberty {libfile}\nread_verilog net.v\nlink_design {c['top']}\n"
               f"create_clock -name clk -period {CFG['CLOCK_NS']} [get_ports {clk}]\n"
               f"set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports {clk}]]\n"
               f"set_power_activity -input -activity {A0} -duty 0.5\n" + RF_TCL +
               "report_power\nset rf {}\nset fh [open rfcells.txt r]\nwhile {[gets $fh line] >= 0} { if {[lindex $line 1]} { lappend rf [lindex $line 0] } }\nclose $fh\n"
               "if {[llength $rf] > 0} { report_power -instances [get_cells $rf] -digits 9 > rfpower.txt }\nexit\n")
        open(os.path.join(d, "c1.tcl"), "w").write(tcl)
        code, o, e = p27.run(f"{CFG['STA']} -no_splash -exit c1.tcl", d, 3600)
        tot = {}
        for grp in ["Sequential", "Combinational", "Clock", "Macro", "Pad"]:
            m = re.search(r"^" + grp + r"\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)", o, re.M)
            if m:
                tot[grp] = float(m.group(4))
        P = sum(tot.values())
        lines = open(os.path.join(d, "rfcells.txt")).read().split("\n")
        n_ff = sum(1 for l in lines if l.strip())
        n_rf = sum(1 for l in lines if l.strip().endswith(" 1"))
        internal = switching = leakage = 0.0
        fp = os.path.join(d, "rfpower.txt")
        if os.path.exists(fp):
            for l in open(fp):
                f_ = l.split()
                if len(f_) >= 5 and re.match(r"^[\d.eE+-]+$", f_[0]) and re.match(r"^[\d.eE+-]+$", f_[3]):
                    internal += float(f_[0]); switching += float(f_[1]); leakage += float(f_[2])
        rf_tot = internal + switching + leakage
        rows.append(dict(key=key, core=c["name"], P_label=P, P_seq=tot.get("Sequential"), n_ff=n_ff, n_rf_ff=n_rf, rf_internal=internal,
                         rf_switching=switching, rf_leakage=leakage, rf_total=rf_tot, rf_share=rf_tot / P if P else float("nan"),
                         P_clockgated=P - internal - switching, P_macro_excluded=P - rf_tot,
                         v15_label=float(F15.loc[key, f"P_total_{A0}"]), ratio_to_v15=P / float(F15.loc[key, f"P_total_{A0}"])))
        log(f"C1 {c['name']}: P {P:.4g} W, register-file flip-flops {n_rf}/{n_ff}, their power {rf_tot:.4g} W ({rf_tot / P:.1%})")
    Rr = pd.DataFrame(rows)
    Rr.to_csv(T("cores_regfile_power.csv"), index=False)
    # model ratios against the adjusted labels (seed-averaged predictions)
    H = pd.read_csv(os.path.join(V15, "predictions", "heldout_cores_predictions.csv"))
    H = H[(H.lib == lib) & (H.activity.astype(str) == A0)][["model", "seed", "key", "pred"]]
    G = pd.read_csv(os.path.join(V16, "predictions", "cores_gnn_struct.csv"))[["model", "seed", "key", "pred"]]
    L2 = pd.read_csv(os.path.join(V16, "predictions", "cores_prior2.csv"))[["model", "seed", "key", "pred"]]
    pm = pd.concat([H, G, L2]).groupby(["model", "key"]).pred.mean().reset_index().merge(Rr, on="key")
    pm["L_label"] = pm.v15_label                                    # labels scaled to the v1.5 label of each core
    pm["L_clockgated"] = pm.v15_label * pm.P_clockgated / pm.P_label
    pm["L_macro_excluded"] = pm.v15_label * pm.P_macro_excluded / pm.P_label
    out = []
    for lab in ("L_label", "L_clockgated", "L_macro_excluded"):
        for m, g in pm.groupby("model"):
            e = np.abs(np.log10(g[lab]) - g.pred)
            out.append(dict(model=m, label=lab, MALE=float(e.mean()), ratio_min=float((g[lab] / 10 ** g.pred).min()),
                            ratio_max=float((g[lab] / 10 ** g.pred).max())))
    pd.DataFrame(out).to_csv(T("cores_regfile_model_errors.csv"), index=False)
    log("\n" + Rr[["core", "n_rf_ff", "n_ff", "P_label", "rf_total", "rf_share", "P_clockgated", "P_macro_excluded"]].to_string(index=False))


# ------------------------------------------------------------------ W1
def _blk(s, start):
    depth, i = 1, start
    while depth:
        depth += {"{": 1, "}": -1}.get(s[i], 0)
        i += 1
    return s[start:i]


def lib_to_verilog(libfile, used):
    """Behavioural Verilog for the library cells used in a netlist, from the liberty 'function' and 'ff' groups."""
    txt = open(libfile, errors="ignore").read()
    mods = []
    for cell in sorted(used):
        m = re.search(r'cell\s*\(\s*"?' + re.escape(cell) + r'"?\s*\)\s*\{', txt)
        if not m:
            raise RuntimeError(f"cell {cell} not in library")
        body = _blk(txt, m.end())
        pins = []
        for pm in re.finditer(r'\bpin\s*\(\s*"?(\w+)"?\s*\)\s*\{', body):
            pb = _blk(body, pm.end())
            d = re.search(r'direction\s*:\s*"?(\w+)', pb)
            fn = re.search(r'function\s*:\s*"([^"]*)"', pb)
            pins.append((pm.group(1), d.group(1) if d else "", fn.group(1) if fn else None))
        ins = [p for p, d, f in pins if d == "input"]
        outs = [(p, f) for p, d, f in pins if d == "output"]
        ff = re.search(r'\bff\s*\(\s*"?(\w+)"?\s*,\s*"?(\w+)"?\s*\)\s*\{', body)
        conv = lambda f: re.sub(r"\s+", " ", f.replace("!", "~").replace("+", "|").replace("*", "&"))
        lines = [f"module {cell}({', '.join(ins + [o for o, _ in outs])});"]
        lines += [f"  input {p};" for p in ins] + [f"  output {o};" for o, _ in outs]
        if ff:
            iq, iqn = ff.group(1), ff.group(2)
            fb = _blk(body, ff.end())
            g = lambda k: (re.search(k + r'\s*:\s*"([^"]*)"', fb) or [None, None])[1]
            nxt, clk, clr, pre = g("next_state"), g("clocked_on"), g("clear"), g("preset")
            lines += [f"  reg {iq}; wire {iqn} = ~{iq};", f"  wire _ck = {conv(clk)};"]
            sens = ["posedge _ck"]
            if clr:
                lines.append(f"  wire _clr = {conv(clr)};"); sens.append("posedge _clr")
            if pre:
                lines.append(f"  wire _pre = {conv(pre)};"); sens.append("posedge _pre")
            st = f"  always @({' or '.join(sens)}) "
            if clr and pre:
                st += f"if (_clr) {iq} <= 1'b0; else if (_pre) {iq} <= 1'b1; else {iq} <= {conv(nxt)};"
            elif clr:
                st += f"if (_clr) {iq} <= 1'b0; else {iq} <= {conv(nxt)};"
            elif pre:
                st += f"if (_pre) {iq} <= 1'b1; else {iq} <= {conv(nxt)};"
            else:
                st += f"{iq} <= {conv(nxt)};"
            lines += [f"  initial {iq} = 1'b0;", st]
        for o, f in outs:
            if f is None:
                raise RuntimeError(f"no function for {cell}.{o}")
            lines.append(f"  assign {o} = {conv(f)};")
        lines.append("endmodule")
        mods.append("\n".join(lines))
    return "\n\n".join(mods) + "\n"


TB_W = r"""`timescale 1 ns / 1 ps
module tb;
  reg clk = 1; reg resetn = 0; wire trap;
  always #5 clk = ~clk;
  initial begin repeat (20) @(posedge clk); resetn <= 1; end
  wire mem_valid, mem_instr; reg mem_ready = 0; wire [31:0] mem_addr, mem_wdata; wire [3:0] mem_wstrb; reg [31:0] mem_rdata = 0;
  wire [31:0] pcpi_insn, pcpi_rs1, pcpi_rs2, eoi; wire pcpi_valid, mem_la_read, mem_la_write, trace_valid; wire [31:0] mem_la_addr, mem_la_wdata;
  wire [3:0] mem_la_wstrb; wire [35:0] trace_data;
  picorv32 uut (.clk(clk), .resetn(resetn), .trap(trap), .mem_valid(mem_valid), .mem_instr(mem_instr), .mem_ready(mem_ready),
    .mem_addr(mem_addr), .mem_wdata(mem_wdata), .mem_wstrb(mem_wstrb), .mem_rdata(mem_rdata), .pcpi_wr(1'b0), .pcpi_rd(32'd0),
    .pcpi_wait(1'b0), .pcpi_ready(1'b0), .irq(32'd0) PORTS_EXTRA);
  reg [7:0] memory [0:128*1024-1];
  integer i; initial begin for (i=0;i<128*1024;i=i+1) memory[i]=0; $readmemh("prog.hex", memory); end
  integer cyc = 0;
  initial begin wait (cyc == W0); $dumpfile("win.vcd"); $dumpvars(0, uut); end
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
    if (trap || cyc >= W1) begin $display("\nEND cycles %0d trap %b", cyc, trap); $finish; end
  end
endmodule
"""


def parse_vcd_window(path, period_ps):
    """Toggles per cycle and duty for every dumped scalar bit, from the first timestamp to the last."""
    ids = {}
    val, last_t, high, tog = {}, {}, defaultdict(int), defaultdict(int)
    t, t0 = 0, None
    scope = []
    with open(path) as f:
        for line in f:
            if line.startswith("$scope"):
                scope.append(line.split()[2])
            elif line.startswith("$upscope"):
                scope.pop()
            elif line.startswith("$var"):
                p = line.split()
                width, code, name = int(p[2]), p[3], p[4]
                rng = p[5] if len(p) > 6 and p[5].startswith("[") else ""
                full = ".".join(scope[2:] + [name + rng]) if len(scope) > 2 else name + rng   # path below the top instance
                ids.setdefault(code, []).append((full, width))
            elif line.startswith("$enddefinitions"):
                break
        for line in f:
            c = line[0]
            if c == "#":
                t = int(line[1:])
                if t0 is None:
                    t0 = t
            elif c in "01xz" and len(line) > 1:
                for nm, _w in ids.get(line[1:].strip(), []):
                    rev._upd(nm, c, t, val, last_t, high, tog)
            elif c == "b":
                bits, code = line[1:].split()
                for nm, width in ids.get(code, []):
                    bp = bits.rjust(width, "0" if bits[0] in "01" else bits[0])
                    base, lo = rev._range(nm, width)
                    for k in range(width):
                        rev._upd(f"{base}[{lo + width - 1 - k}]", bp[k], t, val, last_t, high, tog)
    for k, v in val.items():
        if v == "1":
            high[k] += t - last_t[k]
    span = max(1, t - (t0 or 0))
    ncyc = span / period_ps
    return {rev.norm(k): (tog[k] / ncyc, high[k] / span) for k in val}, ncyc


@stage("W1")
def w1():
    import pandas as pd
    rev.fetch_extra()
    lib = "nangate45"
    libfile = os.path.join(CFG["SRC"], CFG["LIBS"][lib])
    d = os.path.join(CFG["WORK"], "w1_picorv32")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    c = dict(family="riscv_heldout", name="picorv32", keep_names=True, top="picorv32", path=[os.path.join(rev.EXTRA, "picorv32_full", "picorv32.v")])
    assert p27.yosys_pre(c, d)[0] == 0
    assert p27.yosys_map(d, libfile)[0] == 0
    nv = os.path.join(d, "net.v")
    net = open(nv).read()
    if "wire signed" in net:
        net = re.sub(r"\bwire signed\b", "wire", net)
        open(nv, "w").write(net)
    used = set(re.findall(r"^\s*([A-Z][A-Za-z0-9_]*)\s+\S+\s*\(", net, re.M))
    open(os.path.join(d, "cells_sim.v"), "w").write(lib_to_verilog(libfile, used))
    rev.build_dhrystone(d)
    W0, W1 = int(os.environ.get("P27_W1_START", "40000")), int(os.environ.get("P27_W1_END", "70000"))
    outs = re.search(r"module picorv32\s*\((.*?)\);", net, re.S).group(1)
    ports = [x.strip().lstrip("\\") for x in outs.split(",")]
    connected = {"clk", "resetn", "trap", "mem_valid", "mem_instr", "mem_ready", "mem_addr", "mem_wdata", "mem_wstrb", "mem_rdata", "pcpi_wr",
                 "pcpi_rd", "pcpi_wait", "pcpi_ready", "irq"}
    extra = "".join(f", .{p}()" for p in ports if p and p not in connected)
    open(os.path.join(d, "tb.v"), "w").write(TB_W.replace("PORTS_EXTRA", extra).replace("W0", str(W0)).replace("W1", str(W1)))
    code, o, e = p27.run(f"{EDA}/iverilog -o sim.vvp tb.v net.v cells_sim.v", d, 3600)
    assert code == 0, (o + e)[-2000:]
    t0 = time.time()
    p27.run(f"{EDA}/vvp -N sim.vvp > sim.log 2>&1", d, 4 * 3600)
    simlog = open(os.path.join(d, "sim.log")).read()
    log(f"W1: mapped-netlist simulation {(time.time() - t0) / 60:.1f} min; output: {simlog[-400:]!r}")
    A, ncyc = parse_vcd_window(os.path.join(d, "win.vcd"), 10000)
    os.remove(os.path.join(d, "win.vcd"))
    log(f"W1: window {ncyc:.0f} cycles, {len(A)} bits")
    # pins: every cell output pin with its net; flip-flop outputs; inputs
    tcl = (f"read_liberty {libfile}\nread_verilog net.v\nlink_design picorv32\nset f [open pins.txt w]\n"
           "foreach c [get_cells *] {\n"
           "  foreach p [get_pins -of_objects $c -filter \"direction==output\"] { set n [get_nets -of_objects $p]; if {$n != \"\"} { puts $f \"[get_full_name $p] [get_full_name $n]\" } } }\n"
           "close $f\nset g [open regs.txt w]\nforeach c [all_registers -cells] { puts $g [get_full_name $c] }\nclose $g\nexit\n")
    open(os.path.join(d, "pins.tcl"), "w").write(tcl)
    assert p27.run(f"{CFG['STA']} -no_splash -exit pins.tcl", d, 3600)[0] == 0
    regs = set(open(os.path.join(d, "regs.txt")).read().split())
    pins = [l.split(" ", 1) for l in open(os.path.join(d, "pins.txt")).read().splitlines() if " " in l]
    allp, ffp, miss = [], [], 0
    for pin, nn in pins:
        k = rev.norm(nn)
        if k not in A and k.endswith("[0]") and k[:-3] in A:
            k = k[:-3]
        if k not in A:
            miss += 1
            continue
        a, du = A[k]
        line = f"sta::set_power_pin_activity [get_pins {{{pin}}}] {a:.6g} {min(max(du, 0.0), 1.0):.4f}"   # -pins ignores output pins
        allp.append(line)
        if pin.rsplit("/", 1)[0] in regs:
            ffp.append(line)
    inp = []
    for k, (a, du) in A.items():
        base = re.sub(r"\[\d+\]$", "", k)
        if base in ("mem_rdata", "mem_ready", "resetn", "pcpi_wr", "pcpi_rd", "pcpi_wait", "pcpi_ready", "irq"):
            inp.append(f"catch {{set_power_activity -input_ports [get_ports {{{k}}}] -activity {a:.6g} -duty {min(max(du, 0.0), 1.0):.4f}}}")
    for nm, L in (("inputs", inp), ("ffs", ffp), ("all", allp)):
        open(os.path.join(d, f"act_{nm}.tcl"), "w").write("\n".join(L) + "\n")
    log(f"W1: annotated output pins all {len(allp)}/{len(pins)} (unmatched {miss}), flip-flops {len(ffp)}, inputs {len(inp)}")
    settings = {"vectorless": [], "inputs_only": ["act_inputs.tcl"], "ffs_only": ["act_ffs.tcl"], "inputs_ffs": ["act_inputs.tcl", "act_ffs.tcl"],
                "all_nets": ["act_inputs.tcl", "act_all.tcl"]}
    rows = []
    for nm, files in settings.items():
        body = (f"read_liberty {libfile}\nread_verilog net.v\nlink_design picorv32\ncreate_clock -name clk -period {CFG['CLOCK_NS']} [get_ports clk]\n"
                "set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]\nset_power_activity -input -activity 0.1 -duty 0.5\n" +
                "".join(f"source {x}\n" for x in files) + "report_power\nexit\n")
        open(os.path.join(d, f"pw_{nm}.tcl"), "w").write(body)
        code, o, e = p27.run(f"{CFG['STA']} -no_splash -exit pw_{nm}.tcl", d, 3600)
        tot = {}
        for grp in ["Sequential", "Combinational", "Clock", "Macro", "Pad"]:
            m = re.search(r"^" + grp + r"\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)", o, re.M)
            if m:
                tot[grp] = float(m.group(4))
        rows.append(dict(setting=nm, P_total=sum(tot.values()), P_seq=tot.get("Sequential"), P_comb=tot.get("Combinational"), cycles=ncyc,
                         pins_annotated=len(allp) if nm == "all_nets" else (len(ffp) if "ffs" in nm else 0), ok=code == 0))
        log(f"W1 {nm}: {sum(tot.values()):.4g} W {tot}")
    R = pd.DataFrame(rows)
    base = R.set_index("setting").P_total
    R["ratio_to_vectorless"] = R.P_total / base["vectorless"]
    R["ratio_to_all_nets"] = R.P_total / base["all_nets"]
    R.to_csv(T("w1_netlevel_power.csv"), index=False)
    # activity summaries
    act = pd.DataFrame([dict(bit=k, act=v[0], duty=v[1]) for k, v in A.items()])
    act["group"] = ["input" if re.sub(r"\[\d+\]$", "", b) in ("mem_rdata", "mem_ready", "resetn") else "other" for b in act.bit]
    ffn = {rev.norm(nn) for pin, nn in pins if pin.rsplit("/", 1)[0] in regs}
    act.loc[act.bit.isin(ffn), "group"] = "flip-flop output"
    act.groupby("group").act.describe().reset_index().to_csv(T("w1_activity_by_group.csv"), index=False)
    log("\n" + R.round(5).to_string(index=False))


# ------------------------------------------------------------------ X1
@stage("X1")
def x1():
    import numpy as np, pandas as pd
    m15 = a15()
    D = {lib: rev.bench_of(lib) for lib in ("nangate45", "sky130hd")}
    common = sorted(set(D["nangate45"].name + "|" + D["nangate45"].family) & set(D["sky130hd"].name + "|" + D["sky130hd"].family))
    for lib in D:
        D[lib] = D[lib][(D[lib].name + "|" + D[lib].family).isin(common)].reset_index(drop=True)
    rows, cov = [], []
    for src, tgt in (("nangate45", "sky130hd"), ("sky130hd", "nangate45")):
        S, Tt = D[src], D[tgt]
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            for pcol in ("P_phys", "P_physlib"):
                for tf in sorted(set(Tt.family)):
                    te, pool = Tt[Tt.family == tf], Tt[Tt.family != tf]
                    for k in CFG["FEWSHOT"] + ["in-node"]:
                        if k == "in-node":
                            train, pick = pool, pool.iloc[:0]
                        else:
                            pick = pool.sample(frac=k, random_state=int(rng.integers(1e6))) if k > 0 else pool.iloc[:0]
                            train = pd.concat([S[S.family != tf], pick], ignore_index=True)
                        ytr = np.log10(train[f"P_total_{A0}"].values) - np.log10(train[f"{pcol}_{A0}"].values)
                        est, grid = p27.tabular_models(seed)["XGB"]
                        m = p27.fit_tuned(est, grid, p27.Xof(train, "rtl"), ytr, train.family.values)
                        p = np.log10(te[f"{pcol}_{A0}"].values) + m.predict(p27.Xof(te, "rtl"))
                        off = 0.0
                        if len(pick) >= CFG["MIN_RECAL_N"]:
                            off = float(np.median(np.log10(pick[f"P_total_{A0}"].values) - np.log10(pick[f"{pcol}_{A0}"].values) - m.predict(p27.Xof(pick, "rtl"))))
                        yt = np.log10(te[f"P_total_{A0}"].values)
                        for key, yy, pp in zip(te.key, yt, p):
                            rows.append(dict(direction=f"{src}->{tgt}", prior=pcol, seed=seed, family=tf, setting=str(k), variant="swap", key=key, y=yy, pred=pp))
                            if len(pick) >= CFG["MIN_RECAL_N"]:
                                rows.append(dict(direction=f"{src}->{tgt}", prior=pcol, seed=seed, family=tf, setting=str(k), variant="swap+recal", key=key, y=yy, pred=pp + off))
                        if k == 0.0:
                            # bounds calibrated on the source node: inner leave-one-family-out residuals of the same residual model
                            Ss = S[S.family != tf].reset_index(drop=True)
                            res, rlg = [], []
                            for g in sorted(set(Ss.family)):
                                a_, b_ = Ss[Ss.family != g], Ss[Ss.family == g]
                                ya = np.log10(a_[f"P_total_{A0}"].values) - np.log10(a_[f"{pcol}_{A0}"].values)
                                est2, grid2 = p27.tabular_models(seed)["XGB"]
                                m2 = p27.fit_tuned(est2, grid2, p27.Xof(a_, "rtl"), ya, a_.family.values)
                                pb = np.log10(b_[f"{pcol}_{A0}"].values) + m2.predict(p27.Xof(b_, "rtl"))
                                res += list(np.log10(b_[f"P_total_{A0}"].values) - pb)
                                rlg += list(np.log10(b_.n_gates.values + 1))
                            res, rlg = np.array(res), np.array(rlg)
                            cuts = np.quantile(np.log10(Ss.n_gates.values + 1), [1 / 3, 2 / 3])
                            qc = m15.qhi(res, 0.90)
                            for key, yy, pp, ng in zip(te.key, yt, p, te.n_gates.values):
                                b = int(np.digitize(np.log10(ng + 1), cuts))
                                sel = np.digitize(rlg, cuts) == b
                                qm = m15.qhi(res[sel], 0.90) if sel.sum() >= 8 else qc
                                cov.append(dict(direction=f"{src}->{tgt}", prior=pcol, seed=seed, family=tf, key=key, size_bin=b,
                                                const_cov=bool(yy - pp <= qc), const_factor=10 ** qc, mondsize_cov=bool(yy - pp <= qm), mondsize_factor=10 ** qm))
    X = pd.DataFrame(rows)
    X.to_csv(Pp("cross_node_both_directions.csv"), index=False)
    S_ = []
    for (dr, pr, st, va), g in X.groupby(["direction", "prior", "setting", "variant"]):
        e = g.groupby(["key", "seed"]).apply(lambda h: abs(h.y - h.pred).mean())
        S_.append(dict(direction=dr, prior=pr, setting=st, variant=va, MALE=float(e.mean()), n=len(e)))
    pd.DataFrame(S_).to_csv(T("cross_node_both_directions_summary.csv"), index=False)
    Cv = pd.DataFrame(cov)
    Cv.to_csv(Pp("cross_node_bounds.csv"), index=False)
    CS = []
    for (dr, pr), g in Cv.groupby(["direction", "prior"]):
        for r_ in ("const", "mondsize"):
            fc = g.groupby("family")[f"{r_}_cov"].mean()
            CS.append(dict(direction=dr, prior=pr, rule=f"{r_}@0.90", coverage=float(g[f"{r_}_cov"].mean()), mean_factor=float(g[f"{r_}_factor"].mean()),
                           median_factor=float(g[f"{r_}_factor"].median()), min_family_coverage=float(fc.min()), worst_family=fc.idxmin()))
    pd.DataFrame(CS).to_csv(T("cross_node_bounds_summary.csv"), index=False)
    log("\n" + pd.DataFrame(S_).round(3).to_string(index=False) + "\n" + pd.DataFrame(CS).round(3).to_string(index=False))


# ------------------------------------------------------------------ GNN (configurable)
def gnn_run(B, C, lib, act, seeds, cfg, lofo=True, cores=True, tag=""):
    """cfg: kind SAGE|GIN, hidden, feats base|struct, pool (GIN), tune True (lr {1e-3,3e-3} + epochs on a held-out training family)
    or False (fixed lr 2e-3, fixed epochs)."""
    import numpy as np, pandas as pd, torch
    from torch_geometric.data import Data
    from torch_geometric.loader import DataLoader
    from torch_geometric.nn import SAGEConv, GINConv, global_mean_pool, global_add_pool
    from torch_geometric.utils import scatter
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    prior_types = json.load(open(os.path.join(V14, "features", f"prior_per_type_{lib}.json")))
    pmean = float(np.mean([v[act] for v in prior_types.values()]))
    cache = os.path.join(OUTD["features"], f"gnn_graphs_{lib}_{act}")
    os.makedirs(cache, exist_ok=True)
    nt = len(p27.TYPE_VOCAB)

    def build(df):
        out = []
        for i, k in enumerate(df.key):
            fp = os.path.join(cache, k + ".pt")
            if os.path.exists(fp):
                x, pv, ei = torch.load(fp)
            else:
                xx, pvv, ed = rev.struct_graph(rev.load_module(k), prior_types, act, pmean)
                x, pv = torch.tensor(xx), torch.tensor(pvv)
                ei = torch.tensor(np.array(ed, dtype=np.int64).T if ed else np.zeros((2, 0), dtype=np.int64))
                torch.save((x, pv, ei), fp)
            if cfg["feats"] == "base":
                x = x[:, :nt + 1]
            out.append(Data(x=x, edge_index=ei, pv=pv, y=torch.tensor([np.log10(df[f"P_total_{act}"].iloc[i])], dtype=torch.float32),
                            idx=torch.tensor([i]), nn=torch.tensor([x.shape[0]])))
        return out
    DB = build(B)
    DC = build(C) if cores else []
    nf = DB[0].x.shape[1]
    h = cfg["hidden"]

    class Net(torch.nn.Module):
        def __init__(s):
            super().__init__()
            if cfg["kind"] == "SAGE":
                s.c = torch.nn.ModuleList([SAGEConv(nf, h), SAGEConv(h, h), SAGEConv(h, h)])
            else:
                mlp = lambda i: torch.nn.Sequential(torch.nn.Linear(i, h), torch.nn.ReLU(), torch.nn.Linear(h, h))
                s.c = torch.nn.ModuleList([GINConv(mlp(nf)), GINConv(mlp(h)), GINConv(mlp(h))])
            if cfg.get("pool"):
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
            if cfg.get("pool"):
                o = o + s.ro(torch.cat([global_mean_pool(z, b.batch), torch.log1p(global_add_pool(z, b.batch).clamp(min=0))], 1)).view(-1)
            return o
    prof = []

    def train(tr, va, lr, epochs, seed, profile=False):
        torch.manual_seed(seed); np.random.seed(seed)
        net = Net().to(dev)
        off = torch.nn.Parameter(torch.zeros(1, device=dev))
        opt = torch.optim.Adam(list(net.parameters()) + [off], lr=lr, weight_decay=1e-4)
        ld = DataLoader(tr, batch_size=8, shuffle=True)
        best, best_ep, wait = 1e9, epochs, 0
        if dev == "cuda":
            torch.cuda.reset_peak_memory_stats()
        t_ep = []
        for ep in range(epochs):
            t0 = time.time()
            net.train()
            for b in ld:
                b = b.to(dev)
                loss = torch.nn.functional.smooth_l1_loss(net(b) + off, b.y, beta=0.1)
                opt.zero_grad(); loss.backward(); opt.step()
            if dev == "cuda":
                torch.cuda.synchronize()
            t_ep.append(time.time() - t0)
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
        if profile:
            prof.append(dict(tag=tag, lib=lib, act=act, n_train=len(tr), epochs_run=len(t_ep), sec_per_epoch_median=float(np.median(t_ep)),
                             peak_gpu_mb=(torch.cuda.max_memory_allocated() / 2 ** 20) if dev == "cuda" else float("nan"), device=dev))
        return net, off, best, best_ep

    def predict(net, off, data):
        net.eval()
        with torch.no_grad():
            return [float((net(d.to(dev)) + off).cpu()) for d in DataLoader(data, batch_size=1)]

    def fit_select(trf_data, trf_fam, seed):
        if not cfg["tune"]:
            return train(trf_data, None, 2e-3, cfg["epochs"], seed, profile=True)[:2]
        fams = sorted(set(trf_fam))
        vf = fams[seed % len(fams)]
        tr_i = [d for d, f in zip(trf_data, trf_fam) if f != vf]
        va_i = [d for d, f in zip(trf_data, trf_fam) if f == vf]
        cand = []
        for lr in (1e-3, 3e-3):
            _, _, e, ep = train(tr_i, va_i, lr, cfg["epochs"], seed)
            cand.append((e, lr, ep))
        e, lr, ep = min(cand)
        return train(trf_data, None, lr, max(ep, 10), seed, profile=True)[:2]
    fam = B.family.values
    rows, crow = [], []
    for seed in seeds:
        if lofo:
            for tf in sorted(set(fam)):
                ck = Pp(f"gnn17_{tag}_{seed}_{tf}.json")
                if os.path.exists(ck):
                    rows += json.load(open(ck)); continue
                trd = [d for d, f in zip(DB, fam) if f != tf]
                net, off = fit_select(trd, [f for f in fam if f != tf], seed)
                te = [d for d, f in zip(DB, fam) if f == tf]
                rr = [dict(key=B.key.iloc[int(d.idx)], family=tf, model=tag, seed=seed, y=float(d.y), pred=pp) for d, pp in zip(te, predict(net, off, te))]
                json.dump(rr, open(ck, "w")); rows += rr
        if cores:
            ck = Pp(f"gnn17_{tag}_{seed}_cores.json")
            if os.path.exists(ck):
                crow += json.load(open(ck)); continue
            net, off = fit_select(DB, list(fam), seed)
            rr = [dict(model=tag, seed=seed, key=C.key.iloc[i], lib=lib, activity=act, y=float(DC[i].y), pred=pp) for i, pp in enumerate(predict(net, off, DC))]
            json.dump(rr, open(ck, "w")); crow += rr
    import pandas as pd
    if prof:
        pd.DataFrame(prof).to_csv(T(f"gnn17_profile_{tag}.csv"), index=False)
    return pd.DataFrame(rows), pd.DataFrame(crow), DB


EP17 = int(os.environ.get("P27_GNN_EPOCHS17", "200"))
CFG_SAGE_T = dict(kind="SAGE", hidden=64, feats="struct", pool=False, tune=True, epochs=EP17)
CFG_GIN_T = dict(kind="GIN", hidden=64, feats="struct", pool=True, tune=True, epochs=EP17)


@stage("G2")
def g2():
    import pandas as pd
    out = []
    for lib, act in (("nangate45", "0.05"), ("nangate45", "0.2"), ("sky130hd", "0.05"), ("sky130hd", "0.1"), ("sky130hd", "0.2")):
        B, C = rev.bench_of(lib), rev.cores_of(lib)
        for tag, cfg in (("GNN-SAGE-tuned", CFG_SAGE_T), ("GNN-GIN-tuned", CFG_GIN_T)):
            _, R, _ = gnn_run(B, C, lib, act, SEEDS, cfg, lofo=False, cores=True, tag=f"{tag}__{lib}__{act}")
            R["model"] = tag
            out.append(R)
    R = pd.concat(out, ignore_index=True)
    R.to_csv(Pp("cores_gnn_all_settings.csv"), index=False)
    g = R.groupby(["model", "lib", "activity", "key"]).agg(y=("y", "first"), pred=("pred", "mean")).reset_index()
    M = pd.DataFrame([dict(model=m, lib=l, activity=a, **p27.metrics(d.y, d.pred)) for (m, l, a), d in g.groupby(["model", "lib", "activity"])])
    M.to_csv(T("cores_gnn_all_settings_metrics.csv"), index=False)
    g.assign(ratio=10 ** (g.y - g.pred)).to_csv(T("cores_gnn_all_settings_ratios.csv"), index=False)
    log("\n" + M.round(3).to_string(index=False))


@stage("G1")
def g1():
    import numpy as np, pandas as pd, torch
    B, C = rev.bench_of("nangate45"), rev.cores_of("nangate45")
    ABL = [("A1 PhysiPower-GNN rerun (SAGE48, base, 250 epochs)", dict(kind="SAGE", hidden=48, feats="base", pool=False, tune=False,
                                                                            epochs=int(os.environ.get("P27_A1_EPOCHS", "250")))),
           ("A2 + early stopping (SAGE48, base)", dict(kind="SAGE", hidden=48, feats="base", pool=False, tune=True, epochs=EP17)),
           ("A3 + 64 hidden (SAGE64, base)", dict(kind="SAGE", hidden=64, feats="base", pool=False, tune=True, epochs=EP17)),
           ("A5 GIN64, structural, no pooling correction", dict(kind="GIN", hidden=64, feats="struct", pool=False, tune=True, epochs=EP17))]
    allp, DB = [], None
    for i, (name, cfg) in enumerate(ABL):
        P, _, DB = gnn_run(B, C, "nangate45", A0, SEEDS, cfg, lofo=True, cores=False, tag=f"abl{i}")
        P["model"] = name
        allp.append(P)
    P = pd.concat(allp, ignore_index=True)
    v16 = pd.read_csv(os.path.join(V16, "predictions", "lofo_gnn_struct.csv"))
    v16["model"] = v16.model.map({"GNN-SAGE-tuned": "A4 + structural features (SAGE64) = GNN-SAGE (tuned)",
                                  "GNN-GIN-tuned": "A6 GIN64, structural, pooling correction = GNN-GIN (tuned)"})
    old = pd.read_csv(os.path.join(V15, "predictions", "lofo_predictions_with_ensemble.csv"))
    old = old[old.model == "PhysiPower-GNN@graph"].assign(model="A0 PhysiPower-GNN as reported (v1.4 run)")
    ALL = pd.concat([old, P, v16], ignore_index=True)
    ALL.to_csv(Pp("gnn_ablation_lofo.csv"), index=False)
    per = pd.DataFrame([dict(model=m, seed=s, **p27.metrics(g.y, g.pred)) for (m, s), g in ALL.groupby(["model", "seed"])])
    S = per.groupby("model").agg(MALE=("MALE", "mean"), MALE_sd=("MALE", "std"), MdAPE=("MdAPE", "mean"), Spearman=("Spearman", "mean")).reset_index().sort_values("model")
    S.to_csv(T("gnn_ablation_summary.csv"), index=False)
    pairs = [("A1 PhysiPower-GNN rerun (SAGE48, base, 250 epochs)", "A2 + early stopping (SAGE48, base)"),
             ("A2 + early stopping (SAGE48, base)", "A3 + 64 hidden (SAGE64, base)"),
             ("A3 + 64 hidden (SAGE64, base)", "A4 + structural features (SAGE64) = GNN-SAGE (tuned)"),
             ("A5 GIN64, structural, no pooling correction", "A6 GIN64, structural, pooling correction = GNN-GIN (tuned)"),
             ("A4 + structural features (SAGE64) = GNN-SAGE (tuned)", "A5 GIN64, structural, no pooling correction")]
    st = []
    for a, b in pairs:
        s_ = p27.paired_stats(ALL, b, [a])
        s_["step"] = f"{a} -> {b}"
        st.append(s_)
    pd.concat(st).to_csv(T("gnn_ablation_steps.csv"), index=False)
    # scalability: largest circuits, single-graph training step and inference
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    big = B.assign(n=B.n_gates).sort_values("n", ascending=False).head(5)
    sc = []
    prior_types = json.load(open(os.path.join(V14, "features", "prior_per_type_nangate45.json")))
    from torch_geometric.data import Data
    from torch_geometric.nn import GINConv, global_mean_pool, global_add_pool
    from torch_geometric.utils import scatter
    cache = os.path.join(OUTD["features"], f"gnn_graphs_nangate45_{A0}")
    for _, r in big.iterrows():
        x, pv, ei = torch.load(os.path.join(cache, r.key + ".pt"))
        h, nf = 64, x.shape[1]
        mlp = lambda i: torch.nn.Sequential(torch.nn.Linear(i, h), torch.nn.ReLU(), torch.nn.Linear(h, h))
        convs = torch.nn.ModuleList([GINConv(mlp(nf)), GINConv(mlp(h)), GINConv(mlp(h))]).to(dev)
        head = torch.nn.Linear(h, 1).to(dev)
        opt = torch.optim.Adam(list(convs.parameters()) + list(head.parameters()), lr=1e-3)
        x, pv, ei = x.to(dev), pv.to(dev), ei.to(dev)
        if dev == "cuda":
            torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize()
        t0 = time.time()
        for _ in range(5):
            z = x
            for cv in convs:
                z = torch.relu(cv(z, ei))
            out = torch.log10((pv * torch.exp(torch.clamp(head(z).view(-1), -3, 3))).sum() + 1e-12)
            loss = (out - 0.0) ** 2
            opt.zero_grad(); loss.backward(); opt.step()
        if dev == "cuda":
            torch.cuda.synchronize()
        sc.append(dict(key=r.key, family=r.family, n_gates=int(r.n_gates), nodes=int(x.shape[0]), edges=int(ei.shape[1]),
                       sec_per_step=(time.time() - t0) / 5, peak_gpu_mb=(torch.cuda.max_memory_allocated() / 2 ** 20) if dev == "cuda" else float("nan"),
                       device=dev, gpu=torch.cuda.get_device_name(0) if dev == "cuda" else ""))
    pd.DataFrame(sc).to_csv(T("gnn_scalability_largest.csv"), index=False)
    prof = [pd.read_csv(os.path.join(OUTD["tables"], f)) for f in sorted(os.listdir(OUTD["tables"])) if f.startswith("gnn17_profile_")]
    if prof:
        pd.concat(prof).to_csv(T("gnn_training_profile_all.csv"), index=False)
    log("\n" + S.round(3).to_string(index=False) + "\n" + pd.DataFrame(sc).round(3).to_string(index=False))


@stage("R11b")
def r11b():
    """Re-run of the v1.6 workload/layout stage with flip-flop outputs annotated through sta::set_power_pin_activity."""
    rev.STAGES = ["R11"]
    rev.r11()
    if not rev.STATUS.get("R11", "").startswith("ok"):
        raise RuntimeError(rev.STATUS.get("R11"))


def main():
    t0 = time.time()
    log(f"P27 REVISION v1.7 stages={STAGES} account={CFG['RUN_ACCOUNT']}")
    for fn in (b31, s1, c1, w1, r11b, x1, g2, g1):
        fn()
    import pandas as pd
    lines = [f"# P27 REVISION v1.7 - {datetime.datetime.now():%Y-%m-%d %H:%M}", "", "| Stage | Status |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in STATUS.items()]
    for t in sorted(os.listdir(OUTD["tables"])):
        if t.endswith(".csv"):
            try:
                lines += ["", f"## {t}", pd.read_csv(os.path.join(OUTD["tables"], t)).round(4).head(60).to_string(index=False)]
            except Exception:
                pass
    open(os.path.join(OUT, "RESULTS_AUDIT_v17.md"), "w").write("\n".join(lines))
    zp = os.path.join(OUT, "P27_REVISION_v17_results.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(OUT):
            for fn in files:
                if fn.endswith((".zip", ".pt")) or "_files" in root:
                    continue
                z.write(os.path.join(root, fn), os.path.relpath(os.path.join(root, fn), OUT))
    failed = [k for k, v in STATUS.items() if v.startswith("FAILED")]
    log(f"total time {(time.time() - t0) / 60:.1f} min")
    log("failed stages: " + (", ".join(failed) if failed else "none"))


if __name__ == "__main__":
    main()
