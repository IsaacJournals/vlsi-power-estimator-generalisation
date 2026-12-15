"""Labelling, feature extraction, training and leave-one-family-out evaluation pipeline (version 1.4).

Modes: SMOKE | STANDARD | FULL (environment variable P27_MODE). The published results use STANDARD.

Benchmark families: ISCAS'85, ISCAS'89, ITC'99 (gate-level .bench converted to Verilog), EPFL arithmetic and control
(including the large circuits), and the 23 Verilog OpenCores designs of the IWLS 2005 set. Sources are pinned to the
commits listed in the paper's Data availability statement.

Labelling: Yosys + ABC technology mapping to Nangate45 and sky130_fd_sc_hd, OpenSTA vectorless power at three input
activities (5%, 10%, 20%). Asynchronous resets are converted to synchronous form (async2sync) before mapping. Every input
port that drives a flip-flop clock pin gets a 10 ns clock. Yosys $scopeinfo cells are not counted. Circuits above 300000
pre-mapping gates are not labelled. A label is excluded when it exceeds QC_MAX_RATIO times the characterised gate-sum prior
at any activity (listed in tables/label_qc.csv; a sensitivity analysis keeps them). ISCAS'89 sources that instantiate an
undefined dff get a behavioural D flip-flop, and the flip-flop count must match the benchmark header.

Models: per-gate energy priors (characterised and liberty-analytic), NNLS per-gate energies, log-linear ridge, XGBoost,
PhysLibXGB@rtl (+seq) = liberty prior plus a learned residual, the node-level PhysiPower-GNN and the PhysiPower-Hybrid
mean. Evaluation: leave-one-family-out, three seeds, MALE (mean |log10 error|), MdAPE, Wilcoxon signed-rank tests with
Holm correction, split-conformal and Mondrian one-sided upper bounds, activity shift, cross-node transfer by prior swap,
TreeSHAP attribution of the residual model, and runtime.

Activity: vectorless only (the OpenSTA/OpenROAD builds used have no VCD/SAIF reader); workload activity is handled in the
later analyses script.
"""
import os, sys, json, re, time, glob, shutil, subprocess, hashlib, math, random, zipfile, datetime
from collections import Counter

# ------------------------------------------------------------------ CONFIG
MODE = os.environ.get("P27_MODE", "STANDARD")      # SMOKE | STANDARD | FULL
CFG = dict(
    MODE=MODE,
    RUN_ACCOUNT=os.environ.get("P27_RUN_ACCOUNT", ""),
    DATASETS="ISCAS'85, ISCAS'89, ITC'99, EPFL (incl. large circuits), IWLS 2005 OpenCores; Nangate45, sky130_fd_sc_hd",
    MODEL_VERSION="1.4",
    LEAD="PhysLibXGB@rtl",
    DESIGN="v3.1",
    HYBRID="PhysiPower-Hybrid",
    QC_MAX_RATIO=10.0,
    MIN_RECAL_N=5,
    SRC=os.environ.get("P27_SRC", "/content/p27_src"),
    WORK=os.environ.get("P27_WORK", "/content/p27_work"),
    OUT=os.environ.get("P27_OUT", "/content/drive/MyDrive/P27/project_outputs_" + MODE.lower() + "_v14"),
    YOSYS=os.environ.get("P27_YOSYS", "yowasp-yosys"),
    STA=os.environ.get("P27_STA", "/content/eda/bin/sta"),
    LIBS={"nangate45": "orfs/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib",
          "sky130hd": "orfs/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib"},
    PRIMARY_LIB="nangate45",
    ACTIVITIES=[0.05, 0.10, 0.20],
    PRIMARY_ACTIVITY=0.10,
    CLOCK_NS=10.0,
    SIZE_CAP_GATES=int(os.environ.get("P27_CAP", "300000")),
    STEP_TIMEOUT_S=3600,
    SEEDS={"SMOKE": [11, 22], "STANDARD": [11, 22, 33], "FULL": [11, 22, 33, 44, 55]}[MODE],
    MIN_GAIN=0.10,
    CONF_ALPHA=0.10,
    MARGINS=[0.30, 0.50],
    FEWSHOT=[0.0, 0.05, 0.20],
    GNN_EPOCHS=int(os.environ.get("P27_GNN_EPOCHS", "250")),
    MIN_N_SUBGROUP=4,
)
REPOS = {   # pinned commits (verified 2-3 Dec 2026)
    "hdlb": ("https://github.com/ispras/hdl-benchmarks", "10c3fb51d0810ce862659211862660dcc270a6af", ["iscas85/verilog", "iscas89/verilog"]),
    "iwls": ("https://github.com/ispras/hdl-benchmarks", "10c3fb51d0810ce862659211862660dcc270a6af", ["iwls05/opencores/rtl"]),
    "epfl": ("https://github.com/lsils/benchmarks", "82d8cc6910419298e713a46644ed59fd3df53038", ["arithmetic", "random_control"]),
    "i99t": ("https://github.com/cad-polito-it/I99T", "8a2c3b500ee7ff20e7031de92592b737bedc6d8c", ["i99t"]),
    "orfs": ("https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts", "58710a4b342a6f8b3e4b1a87b51def0e2121bcc6",
             ["flow/platforms/nangate45/lib", "flow/platforms/sky130hd/lib"]),
    "picorv32": ("https://github.com/YosysHQ/picorv32", "ef203c2b0a3fb793280f5114941416c425c5b461", ["picorv32.v", "README.md"]),
    "serv": ("https://github.com/olofk/serv", "f200eb2ed7b69ac1c6b8eddd47654522aeee5ce8", ["rtl", "LICENSE"]),
}
SMOKE_SET = {"iscas85": ["c17", "c432", "c880"], "iscas89": ["s27", "s298", "s420"], "itc99": ["b01", "b02", "b06"],
             "epfl_ctrl": ["router", "ctrl", "int2float"], "epfl_arith": ["adder"], "opencores": ["ss_pcm", "usb_phy", "sasc"]}
FAMILIES = ["iscas85", "iscas89", "itc99", "epfl_arith", "epfl_ctrl", "opencores"]
# v1.4: IWLS 2005 OpenCores designs - name: (top module, source folders under iwls05/opencores/rtl)
OPENCORES = {"ac97_ctrl": ("ac97_top", ["ac97_ctrl"]), "aes_cipher": ("aes_cipher_top", ["aes_core"]),
             "aes_inv_cipher": ("aes_inv_cipher_top", ["aes_core"]), "des_area": ("des", ["des/area_opt", "des/common"]),
             "des_perf": ("des", ["des/perf_opt", "des/common"]), "des3_area": ("des3", ["des/area_opt", "des/common"]),
             "ethernet": ("eth_top", ["ethernet"]), "fpu": ("fpu", ["fpu"]), "i2c": ("i2c_master_top", ["i2c"]),
             "mem_ctrl": ("mc_top", ["mem_ctrl"]), "pci": ("pci_bridge32", ["pci"]), "sasc": ("sasc_top", ["sasc"]),
             "simple_spi": ("simple_spi_top", ["simple_spi"]), "spi": ("spi_top", ["spi"]), "ss_pcm": ("pcm_slv_top", ["ss_pcm"]),
             "systemcaes": ("aes", ["systemcaes"]), "systemcdes": ("des", ["systemcdes"]), "tv80": ("tv80s", ["tv80"]),
             "usb_funct": ("usbf_top", ["usb_funct"]), "usb_phy": ("usb_phy", ["usb_phy"]), "vga_lcd": ("vga_enh_top", ["vga_lcd"]),
             "wb_conmax": ("wb_conmax_top", ["wb_conmax"]), "wb_dma": ("wb_dma_top", ["wb_dma"])}
REF_CELLS = {  # liberty-analytic prior: reference cell per generic gate type
    "nangate45": {"$_AND_": "AND2_X1", "$_OR_": "OR2_X1", "$_XOR_": "XOR2_X1", "$_NAND_": "NAND2_X1", "$_NOR_": "NOR2_X1",
                  "$_XNOR_": "XNOR2_X1", "$_ANDNOT_": "AND2_X1", "$_ORNOT_": "OR2_X1", "$_NOT_": "INV_X1", "$_MUX_": "MUX2_X1",
                  "FF": "DFF_X1"},
    "sky130hd": {"$_AND_": "sky130_fd_sc_hd__and2_1", "$_OR_": "sky130_fd_sc_hd__or2_1", "$_XOR_": "sky130_fd_sc_hd__xor2_1",
                 "$_NAND_": "sky130_fd_sc_hd__nand2_1", "$_NOR_": "sky130_fd_sc_hd__nor2_1", "$_XNOR_": "sky130_fd_sc_hd__xnor2_1",
                 "$_ANDNOT_": "sky130_fd_sc_hd__and2_1", "$_ORNOT_": "sky130_fd_sc_hd__or2_1", "$_NOT_": "sky130_fd_sc_hd__inv_1",
                 "$_MUX_": "sky130_fd_sc_hd__mux2_1", "FF": "sky130_fd_sc_hd__dfxtp_1"},
}

OUTD = {k: os.path.join(CFG["OUT"], k) for k in ["config", "data_audit", "labels", "features", "predictions", "tables", "logs", "models", "figures"]}
for d in list(OUTD.values()) + [CFG["WORK"], CFG["SRC"]]:
    os.makedirs(d, exist_ok=True)
LOG_MC = os.path.join(OUTD["logs"], "micro_checkpoint_logs.txt")
TRACE = os.path.join(OUTD["logs"], "traceability_graph.json")
OBJECTIVE = ("STANDARD/FULL v1.4: test whether a liberty-derived per-gate energy prior plus a learned residual gives pre-mapping power "
             "estimates on unseen circuit families, whether the prior matters, and whether conformal guard bands beat fixed margins")


def log(msg):
    line = f"[{datetime.datetime.now():%H:%M:%S}] {msg}"
    print(line, flush=True)
    with open(os.path.join(OUTD["logs"], "run_log.txt"), "a") as f:
        f.write(line + "\n")


def micro_checkpoint(stage, status, outputs, notes=""):
    with open(LOG_MC, "a") as f:
        f.write(json.dumps(dict(time=str(datetime.datetime.now()), stage=stage, objective=OBJECTIVE, status=status,
                                outputs=outputs, notes=notes)) + "\n")
    if status == "DRIFT":
        raise SystemExit(f"DRIFT at {stage}: {notes}")


def _hash(path):
    if not os.path.exists(path):
        return "missing"
    if os.path.isdir(path):
        return hashlib.sha256("|".join(sorted(os.listdir(path))).encode()).hexdigest()[:12]
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


def log_traceability_edge(src, dst, rel):
    g = json.load(open(TRACE)) if os.path.exists(TRACE) else {"edges": []}
    g["edges"].append(dict(source=src, source_hash=_hash(src) if os.path.sep in src else "", target=dst,
                           target_hash=_hash(dst) if os.path.sep in dst else "", relation=rel))
    json.dump(g, open(TRACE, "w"), indent=1)


def run(cmd, cwd, timeout=None):
    r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=timeout or CFG["STEP_TIMEOUT_S"])
    return r.returncode, r.stdout, r.stderr


# ------------------------------------------------------------------ A. sources
def fetch_sources():
    for name, (url, commit, paths) in REPOS.items():
        dst = os.path.join(CFG["SRC"], name)
        marker = os.path.join(dst, ".p27_done_" + commit[:12])
        if os.path.exists(marker):
            continue
        shutil.rmtree(dst, ignore_errors=True)
        code, o, e = run(f"git clone -q --filter=blob:none --sparse {url} {dst}", CFG["SRC"], 1800)
        assert code == 0, e
        code, o, e = run(f"git sparse-checkout set --no-cone {' '.join('/' + p for p in paths)} && git checkout -q {commit}", dst, 1800)
        assert code == 0, e
        open(marker, "w").write(commit)
        log(f"fetched {name} @ {commit[:12]}")


GATE = {"AND": "and", "NAND": "nand", "OR": "or", "NOR": "nor", "XOR": "xor", "XNOR": "xnor", "NOT": "not", "BUFF": "buf", "BUF": "buf"}


def bench_to_verilog(bench_path, out_path, top):
    """ITC'99 gate-level .bench -> structural Verilog with an explicit clock CK for the D flip-flops."""
    ins, outs, lines, wires = [], [], [], set()
    for raw in open(bench_path, errors="ignore"):
        s = raw.split("#")[0].strip()
        if not s:
            continue
        m = re.match(r"INPUT\((\S+)\)", s)
        if m:
            ins.append(m.group(1)); continue
        m = re.match(r"OUTPUT\((\S+)\)", s)
        if m:
            outs.append(m.group(1)); continue
        m = re.match(r"(\S+)\s*=\s*(\w+)\((.*)\)", s)
        if not m:
            raise ValueError(f"unparsed bench line: {s}")
        o, g, args = m.group(1), m.group(2).upper(), [a.strip() for a in m.group(3).split(",") if a.strip()]
        wires.add(o)
        if g == "DFF":
            lines.append(f"  dff U_{len(lines)} (CK, {o}, {args[0]});")
        else:
            lines.append(f"  {GATE[g]} U_{len(lines)} ({o}, {', '.join(args)});")
    esc = lambda n: n if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", n) else "\\" + n + " "
    allnames = set(ins) | set(outs) | wires
    bad = [n for n in allnames if esc(n) != n]
    assert not bad or all(" " not in n for n in bad), "unexpected bench names"
    body = "\n".join(lines)
    for n in sorted(bad, key=len, reverse=True):
        body = re.sub(r"(?<![\w\\])" + re.escape(n) + r"(?![\w])", esc(n).replace("\\", "\\\\"), body)
    ports = ["CK"] + ins + [o for o in outs if o not in ins]
    v = ["module dff (CK, Q, D);", "input CK, D;", "output reg Q;", "always @(posedge CK) Q <= D;", "endmodule", "",
         f"module {top} ({', '.join(esc(p) for p in ports)});", "  input CK;"]
    v += [f"  input {esc(i)};" for i in ins] + [f"  output {esc(o)};" for o in outs if o not in ins]
    v += [f"  wire {esc(w)};" for w in sorted(wires - set(ins) - set(outs))]
    v += [body, "endmodule", ""]
    open(out_path, "w").write("\n".join(v))


def list_circuits():
    S = CFG["SRC"]
    fams = {
        "iscas85": [dict(path=[p]) for p in sorted(glob.glob(f"{S}/hdlb/iscas85/verilog/*.v"))],
        "epfl_arith": [dict(path=[p]) for p in sorted(glob.glob(f"{S}/epfl/arithmetic/*.v"))],
        "epfl_ctrl": [dict(path=[p]) for p in sorted(glob.glob(f"{S}/epfl/random_control/*.v"))],
    }
    canon = {}
    for f in sorted(glob.glob(f"{S}/hdlb/iscas89/verilog/*.v")):
        stem = re.match(r"(s\d+)", os.path.basename(f)).group(1)
        if stem not in canon or os.path.basename(f) == stem + ".v":
            canon[stem] = f
    fams["iscas89"] = [dict(path=[canon[k]]) for k in sorted(canon)]
    conv = os.path.join(CFG["SRC"], "itc99_verilog")
    os.makedirs(conv, exist_ok=True)
    fams["itc99"] = []
    for b in sorted(glob.glob(f"{S}/i99t/i99t/b*/")):
        n = os.path.basename(os.path.normpath(b))
        bench = os.path.join(b, n + ".bench")
        if not os.path.exists(bench):
            continue
        out = os.path.join(conv, n + ".v")
        if not os.path.exists(out):
            bench_to_verilog(bench, out, n)
        fams["itc99"].append(dict(path=[out], top=n))
    fams["opencores"] = []
    for n, (top, dirs) in OPENCORES.items():
        files = []
        for dd in dirs:
            files += sorted(glob.glob(f"{S}/iwls/iwls05/opencores/rtl/{dd}/*.v")) + sorted(glob.glob(f"{S}/iwls/iwls05/opencores/rtl/{dd}/*.vh"))
        assert files, f"opencores {n}: no sources"
        fams["opencores"].append(dict(path=files, top=top, name=n, keep_names=True))
    out = []
    for fam, items in fams.items():
        for it in items:
            name = it.get("name") or it.get("top") or os.path.splitext(os.path.basename(it["path"][0]))[0]
            if MODE == "SMOKE" and name not in SMOKE_SET.get(fam, []):
                continue
            out.append(dict(family=fam, name=name, path=it["path"], top=it.get("top"), keep_names=it.get("keep_names", False)))
    if MODE == "FULL":   # held-out real designs: labelled and evaluated only in FULL
        out.append(dict(family="riscv", name="picorv32", path=[f"{S}/picorv32/picorv32.v"], top="picorv32"))
        out.append(dict(family="riscv", name="serv", path=sorted(glob.glob(f"{S}/serv/rtl/*.v")), top="serv_top"))
    return out


# ------------------------------------------------------------------ B. synthesis (two stages) + power
def prep_sources(c, d):
    if c.get("keep_names"):   # v1.4 multi-file RTL (OpenCores): keep file names so `include resolves; read only files that define modules
        inc, names = set(), []
        for p in c["path"]:
            inc |= set(re.findall(r'`include\s*"([^"]+)"', open(p, errors="ignore").read()))
        for p in c["path"]:
            b = os.path.basename(p)
            shutil.copy(p, os.path.join(d, b))
            if b not in inc and b not in names and re.search(r"^\s*module\b", open(p, errors="ignore").read(), re.M):
                names.append(b)
        return names
    names = []
    for i, p in enumerate(c["path"]):
        text = open(p, errors="ignore").read()
        if "trireg" in text:   # ISCAS'89 switch-level flip-flop model -> behavioural D flip-flop (same function)
            text = re.sub(r"module\s+dff\s*\(CK,Q,D\);.*?endmodule",
                          "module dff (CK,Q,D);\ninput CK,D;\noutput Q;\nreg Q;\nalways @(posedge CK) Q <= D;\nendmodule",
                          text, count=1, flags=re.S)
        if re.search(r"^\s*dff\s+\w+\s*\(", text, re.M) and not re.search(r"module\s+dff\b", text):
            # v1.3 LABEL FIX 1: ISCAS'89 files that instantiate dff without defining it lost every flip-flop before v1.3
            text += "\nmodule dff (CK,Q,D);\ninput CK,D;\noutput Q;\nreg Q;\nalways @(posedge CK) Q <= D;\nendmodule\n"
        fn = f"src{i}.v"
        open(os.path.join(d, fn), "w").write(text)
        names.append(fn)
    return names


def yosys_pre(c, d):
    """Stage A: technology-independent gate graph (no liberty). Saved as JSON + RTLIL."""
    names = prep_sources(c, d)
    top = f"-top {c['top']}" if c.get("top") else "-auto-top"
    ys = "\n".join([f"read_verilog -defer {n}" for n in names] +
                   [f"hierarchy {top}", "proc; flatten; async2sync; opt; memory; opt; techmap; opt" if c.get("keep_names") else "proc; flatten; opt; memory; opt; techmap; opt",
                    "tee -q -o pre.json stat -json", "write_json pre_net.json", "write_rtlil pre.il", ""])
    open(os.path.join(d, "pre.ys"), "w").write(ys)
    return run(f"{CFG['YOSYS']} -q pre.ys > yosys_pre.log 2>&1", d)


def yosys_map(d, lib):
    if not os.path.exists(os.path.join(d, "cells.lib")):
        shutil.copy(lib, os.path.join(d, "cells.lib"))
    ys = "\n".join(["read_rtlil pre.il", "dfflegalize -cell $_DFF_P_ 01 -cell $_DFF_N_ 01", "dfflibmap -liberty cells.lib",
                    "abc -liberty cells.lib", "opt_clean", "tee -q -o post.json stat -json -liberty cells.lib",
                    "write_verilog -noattr net.v", ""])
    open(os.path.join(d, "map.ys"), "w").write(ys)
    return run(f"{CFG['YOSYS']} -q map.ys > yosys_map.log 2>&1", d)


def top_of(js):
    mods = {k: v for k, v in js["modules"].items() if not v.get("attributes", {}).get("blackbox")}
    tops = [k for k, v in mods.items() if str(v.get("attributes", {}).get("top", "0")).strip("0") != ""]
    return (tops or list(mods))[0]


def clock_ports(mod):
    """v1.4: all input ports that drive a flip-flop clock pin, in first-seen order (single-clock circuits: same as clock_port)."""
    bits_to_port, found = {}, []
    for pn, p in mod["ports"].items():
        if p["direction"] == "input":
            for b in p["bits"]:
                bits_to_port[b] = pn
    for cell in mod["cells"].values():
        if is_ff(cell["type"]):
            for b in cell["connections"].get("C", []):
                if b in bits_to_port and bits_to_port[b] not in found:
                    found.append(bits_to_port[b])
    return found


def clock_port(mod):
    bits_to_port = {}
    for pn, p in mod["ports"].items():
        if p["direction"] == "input":
            for b in p["bits"]:
                bits_to_port[b] = pn
    for cell in mod["cells"].values():
        if is_ff(cell["type"]):
            for b in cell["connections"].get("C", []):
                if b in bits_to_port:
                    return bits_to_port[b]
    return None


def is_ff(t):
    return bool(re.match(r"\$_(S?DFF|DFFE|SDFFE|SDFFCE|DFFSR|DFFSRE|ALDFF|ALDFFE)", t))


def sta_power(top, d, clk, act, extra_clks=()):
    tcl = f"read_liberty cells.lib\nread_verilog net.v\nlink_design {top}\n"
    if clk and extra_clks:   # v1.4 multi-clock designs: one clock per clock port, same period
        allc = [clk] + [x for x in extra_clks if x != clk]
        for i, ck in enumerate(allc):
            tcl += f"create_clock -name clk{i} -period {CFG['CLOCK_NS']} [get_ports {{{ck}}}]\n"
        tcl += f"set_input_delay 0 -clock clk0 [delete_from_list [all_inputs] [get_ports {{{' '.join(allc)}}}]]\n"
    elif clk:
        tcl += f"create_clock -name clk -period {CFG['CLOCK_NS']} [get_ports {{{clk}}}]\n"
        tcl += f"set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports {{{clk}}}]]\n"
    else:
        tcl += f"create_clock -name vclk -period {CFG['CLOCK_NS']}\nset_input_delay 0 -clock vclk [all_inputs]\n"
    tcl += f"set_power_activity -input -activity {act} -duty 0.5\nreport_power\nexit\n"
    fn = f"p_{act}.tcl"
    open(os.path.join(d, fn), "w").write(tcl)
    code, o, e = run(f"{CFG['STA']} -no_splash -exit {fn}", d)
    num = r"\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)"
    out = {}
    for grp in ["Sequential", "Combinational", "Total"]:
        m = re.search(r"^" + grp + num, o, re.M)
        if m:
            i, s, l, t = map(float, m.groups())
            out[grp] = dict(internal=i, switching=s, leakage=l, total=t)
    if code != 0 or "Total" not in out:
        return None, (o + e)[-2000:]
    return out, ""


def label_circuit(c, libkey):
    lib = os.path.join(CFG["SRC"], CFG["LIBS"][libkey])
    key = f"{libkey}__{c['family']}__{c['name']}"
    rec_path = os.path.join(OUTD["labels"], key + ".json")
    if os.path.exists(rec_path):
        old = json.load(open(rec_path))
        lost_ff = c["family"] == "iscas89" and old.get("status") == "ok" and not old.get("clock_port") and "ff_expected" not in old
        if not lost_ff and not (old.get("status") == "deferred_size" and old.get("n_pre_cells", 10 ** 9) <= CFG["SIZE_CAP_GATES"]):
            return old
        log(f"{key}: re-labelling ({'v1.3 flip-flop fix' if lost_ff else str(old.get('n_pre_cells')) + ' gates now under cap'})")
        shutil.rmtree(os.path.join(CFG["WORK"], f"pre__{c['family']}__{c['name']}"), ignore_errors=True)
        shutil.rmtree(os.path.join(CFG["WORK"], key), ignore_errors=True)
    pre_dir = os.path.join(CFG["WORK"], f"pre__{c['family']}__{c['name']}")
    d = os.path.join(CFG["WORK"], key)
    os.makedirs(pre_dir, exist_ok=True)
    os.makedirs(d, exist_ok=True)
    rec = dict(key=key, lib=libkey, family=c["family"], name=c["name"], status="ok", msg="")
    t0 = time.time()
    try:
        if not os.path.exists(os.path.join(pre_dir, "pre.il")):
            code, _, _ = yosys_pre(c, pre_dir)
            if code != 0 or not os.path.exists(os.path.join(pre_dir, "pre.il")):
                rec.update(status="yosys_pre_fail", msg=open(os.path.join(pre_dir, "yosys_pre.log")).read()[-1500:])
        if rec["status"] == "ok":
            js = json.load(open(os.path.join(pre_dir, "pre_net.json")))
            top = top_of(js)
            ngates = sum(1 for cl in js["modules"][top]["cells"].values() if cl["type"] != "$scopeinfo")
            rec.update(top=top, n_pre_cells=ngates, t_pre=round(time.time() - t0, 1))
            n_ff = sum(1 for cl in js["modules"][top]["cells"].values() if is_ff(cl["type"]))
            hdr = re.search(r"#\s*(\d+)\s+D-type flip-?flops", open(c["path"][0], errors="ignore").read(), re.I)
            rec.update(n_ff=n_ff, ff_expected=int(hdr.group(1)) if hdr else None)
            if hdr and int(hdr.group(1)) != n_ff:
                rec.update(status="ff_mismatch", msg=f"{n_ff} flip-flops after pre-synthesis, header says {hdr.group(1)}")
            elif ngates > CFG["SIZE_CAP_GATES"]:
                rec.update(status="deferred_size", msg=f"{ngates} gates > cap {CFG['SIZE_CAP_GATES']}")
            else:
                for fn in ["pre.json", "pre_net.json", "pre.il"]:
                    shutil.copy(os.path.join(pre_dir, fn), d)
                t1 = time.time()
                code, _, _ = yosys_map(d, lib)
                rec["t_map"] = round(time.time() - t1, 1)
                if code != 0 or not os.path.exists(os.path.join(d, "net.v")):
                    rec.update(status="yosys_map_fail", msg=open(os.path.join(d, "yosys_map.log")).read()[-1500:])
                else:
                    nv = os.path.join(d, "net.v")   # v1.4: OpenSTA's Verilog reader rejects "wire signed" (function variables in RTL)
                    txt = open(nv).read()
                    if "wire signed" in txt:
                        open(nv, "w").write(re.sub(r"\bwire signed\b", "wire", txt))
                    clk = clock_port(js["modules"][top])
                    rec["clock_port"] = clk
                    allck = clock_ports(js["modules"][top])
                    rec["clock_ports"] = allck
                    rec["power"] = {}
                    t2 = time.time()
                    for a in CFG["ACTIVITIES"]:
                        p, err = sta_power(top, d, clk, a, allck[1:] if len(allck) > 1 else ())
                        if p is None:
                            rec.update(status="sta_fail", msg=err)
                            break
                        rec["power"][str(a)] = p
                    rec["t_sta"] = round(time.time() - t2, 1)
                    if rec["status"] == "ok":
                        keep = os.path.join(OUTD["labels"], key + "_files")
                        os.makedirs(keep, exist_ok=True)
                        for fn in ["pre.json", "pre_net.json", "post.json"]:
                            shutil.copy(os.path.join(d, fn), keep)
    except subprocess.TimeoutExpired:
        rec.update(status="timeout")
    rec["seconds"] = round(time.time() - t0, 1)
    json.dump(rec, open(rec_path, "w"), indent=1)
    log(f"{key}: {rec['status']} ({rec['seconds']} s, {rec.get('n_pre_cells', '?')} gates)")
    return rec


# ------------------------------------------------------------------ C. priors
CHAR_EXPR = {"$_AND_": "a & b", "$_OR_": "a | b", "$_XOR_": "a ^ b", "$_NAND_": "~(a & b)", "$_NOR_": "~(a | b)",
             "$_XNOR_": "~(a ^ b)", "$_ANDNOT_": "a & ~b", "$_ORNOT_": "a | ~b", "$_NOT_": "~a", "$_MUX_": "s ? b : a",
             "FF": "posedge"}


def prior_type(t):
    """Map a technology-independent cell type to its characterised prior class."""
    if is_ff(t):
        return "FF"
    return t if t in CHAR_EXPR else None


def characterise(libkey, n=64):
    """Per-instance power of each gate class: n independent copies mapped with the same flow, analysed with OpenSTA."""
    path = os.path.join(OUTD["features"], f"prior_per_type_{libkey}.json")
    have = json.load(open(path)) if os.path.exists(path) else {}
    lib = os.path.join(CFG["SRC"], CFG["LIBS"][libkey])
    for t, e in CHAR_EXPR.items():
        if t in have:
            continue
        d = os.path.join(CFG["WORK"], "char_" + libkey + "_" + re.sub(r"\W", "", t))
        os.makedirs(d, exist_ok=True)
        seq = e == "posedge"
        ins = [f"d{i}" for i in range(n)] if seq else [f"{v}{i}" for i in range(n) for v in ("abs" if "s ?" in e else ("ab" if "b" in e else "a"))]
        lines = [f"module chr({', '.join((['clk'] if seq else []) + ins + [f'o{i}' for i in range(n)])});"]
        lines += (["  input clk;"] if seq else []) + [f"  input {x};" for x in ins]
        for i in range(n):
            if seq:
                lines += [f"  output reg o{i};", f"  always @(posedge clk) o{i} <= d{i};"]
            else:
                ex = re.sub(r"\b([abs])\b", lambda m: m.group(1) + str(i), e)
                lines += [f"  output o{i};", f"  assign o{i} = {ex};"]
        open(os.path.join(d, "chr.v"), "w").write("\n".join(lines + ["endmodule", ""]))
        code, _, _ = yosys_pre(dict(path=[os.path.join(d, "chr.v")], top="chr"), d)
        if code == 0:
            code, _, _ = yosys_map(d, lib)
        vals = {}
        if code == 0:
            for a in CFG["ACTIVITIES"]:
                p, _ = sta_power("chr", d, "clk" if seq else None, a)
                if p:
                    vals[str(a)] = p["Total"]["total"] / n
        assert vals and all(v > 0 for v in vals.values()), f"characterisation of {t} on {libkey} failed: {vals}"
        have[t] = vals
        log(f"characterised {t} on {libkey}: { {k: f'{v:.3e}' for k, v in vals.items()} }")
    json.dump(have, open(path, "w"), indent=1)
    return have


def liberty_analytic_prior(libkey):
    """Ablation prior from the liberty file only (no OpenSTA run): P = a*f*C*V^2 + leakage, with C = 2 x the reference
    cell's total input capacitance (fan-out proxy); flip-flops add the clock pin switching every cycle."""
    lib = os.path.join(CFG["SRC"], CFG["LIBS"][libkey])
    txt = open(lib, errors="ignore").read()
    cap_unit = 1e-15 if re.search(r"capacitive_load_unit\s*\(\s*1(\.0+)?\s*,\s*\"?ff", txt, re.I) else 1e-12
    leak_unit = {"1nW": 1e-9, "1uW": 1e-6, "1pW": 1e-12, "1mW": 1e-3}[re.search(r'leakage_power_unit\s*:\s*"?(\w+)"?', txt).group(1)]
    vdd = float(re.search(r"nom_voltage\s*:\s*([\d.]+)", txt).group(1))
    f = 1e9 / CFG["CLOCK_NS"]
    out = {}
    for t, cell in REF_CELLS[libkey].items():
        m = re.search(r'cell\s*\(\s*"?' + re.escape(cell) + r'"?\s*\)\s*\{', txt)
        assert m, f"reference cell {cell} not found in {libkey}"
        depth, i = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(txt[i], 0); i += 1
        body = txt[m.end():i]
        leak = float(re.search(r"cell_leakage_power\s*:\s*([\d.eE+-]+)", body).group(1)) * leak_unit
        caps, clkcap = 0.0, 0.0
        for pm in re.finditer(r'pin\s*\(\s*"?(\w+)"?\s*\)\s*\{(.*?)\n\s{0,8}\}', body, re.S):
            pb = pm.group(2)
            if re.search(r"direction\s*:\s*\"?input", pb):
                c = re.search(r"\bcapacitance\s*:\s*([\d.eE+-]+)", pb)
                if c:
                    if re.search(r"clock\s*:\s*\"?true", pb):
                        clkcap += float(c.group(1)) * cap_unit
                    else:
                        caps += float(c.group(1)) * cap_unit
        out[t] = {str(a): a * f * 2 * caps * vdd ** 2 + (f * clkcap * vdd ** 2 if t == "FF" else 0.0) + leak for a in CFG["ACTIVITIES"]}
    json.dump(out, open(os.path.join(OUTD["features"], f"prior_liberty_{libkey}.json"), "w"), indent=1)
    return out


# ------------------------------------------------------------------ D. features
BASE_FEATS = ["IN", "OUT", "DFF", "INV", "AND", "NAND", "OR", "NOR"]          # base paper Table 1 set
TYPE_VOCAB = ["$_AND_", "$_OR_", "$_XOR_", "$_NAND_", "$_NOR_", "$_XNOR_", "$_ANDNOT_", "$_ORNOT_", "$_NOT_", "$_MUX_", "FF", "OTHER", "PI"]
COUNT_COLS = ["DFF", "INV", "AND", "OR", "XOR", "MUX", "NAND", "NOR", "OTHER"]


def node_type(t):
    if is_ff(t):
        return "FF"
    return t if t in TYPE_VOCAB else "OTHER"


def parse_liberty_caps(lib):
    caps, cell, pin, direction = {}, None, None, None
    for line in open(lib, errors="ignore"):
        m = re.match(r'\s*cell\s*\(\s*"?([\w]+)"?\s*\)', line)
        if m:
            cell, pin = m.group(1), None
            caps[cell] = 0.0
            continue
        m = re.match(r'\s*pin\s*\(\s*"?([\w]+)"?\s*\)', line)
        if m:
            pin, direction = m.group(1), None
            continue
        m = re.match(r'\s*direction\s*:\s*"?(\w+)', line)
        if m:
            direction = m.group(1)
            continue
        m = re.match(r"\s*capacitance\s*:\s*([\d.eE+-]+)", line)
        if m and cell and pin and direction == "input":
            caps[cell] += float(m.group(1))
            pin = None
    return caps


def graph_from_prenet(js, top):
    mod = js["modules"][top]
    driver, nodes, edges = {}, [], []
    for pn, p in mod["ports"].items():
        if p["direction"] == "input":
            for b in p["bits"]:
                if isinstance(b, int):
                    driver[b] = len(nodes)
                    nodes.append("PI")
    cells = [cl for cl in mod["cells"].values() if cl["type"] != "$scopeinfo"]   # v1.4: bookkeeping cells are not gates
    cell_idx = []
    for cl in cells:
        cell_idx.append(len(nodes))
        nodes.append(node_type(cl["type"]))
        for port, bits in cl["connections"].items():
            if cl.get("port_directions", {}).get(port) == "output":
                for b in bits:
                    if isinstance(b, int):
                        driver[b] = len(nodes) - 1
    for ci, cl in zip(cell_idx, cells):
        for port, bits in cl["connections"].items():
            if cl.get("port_directions", {}).get(port) == "input":
                for b in bits:
                    if isinstance(b, int) and b in driver:
                        edges.append((driver[b], ci))
    return nodes, edges


def build_features(recs, libkey, prior, prior_lib):
    import numpy as np, pandas as pd, networkx as nx
    caps = parse_liberty_caps(os.path.join(CFG["SRC"], CFG["LIBS"][libkey]))
    rows, graphs = [], {}
    for r in recs:
        if r["status"] != "ok" or r["lib"] != libkey:
            continue
        fd = os.path.join(OUTD["labels"], r["key"] + "_files")
        js = json.load(open(os.path.join(fd, "pre_net.json")))
        top = r["top"]
        mod = js["modules"][top]
        tc = Counter(node_type(cl["type"]) for cl in mod["cells"].values() if cl["type"] != "$scopeinfo")
        raw = Counter(cl["type"] for cl in mod["cells"].values() if cl["type"] != "$scopeinfo")
        nin = sum(len(p["bits"]) for p in mod["ports"].values() if p["direction"] == "input")
        nout = sum(len(p["bits"]) for p in mod["ports"].values() if p["direction"] == "output")
        nodes, edges = graph_from_prenet(js, top)
        G = nx.DiGraph(); G.add_nodes_from(range(len(nodes))); G.add_edges_from(edges)
        outdeg = np.array([d for _, d in G.out_degree()]) if len(nodes) else np.zeros(1)
        dag = G.copy(); dag.remove_edges_from([(u, v) for u, v in G.edges() if nodes[u] == "FF"])
        try:
            depth = nx.dag_longest_path_length(dag) if nx.is_directed_acyclic_graph(dag) else -1
        except Exception:
            depth = -1
        post = list(json.load(open(os.path.join(fd, "post.json")))["modules"].values())[0]
        pc = post.get("num_cells_by_type", {})
        ff_names = ("DFF", "SDFF", "sky130_fd_sc_hd__df", "sky130_fd_sc_hd__sdf", "sky130_fd_sc_hd__edf")
        row = dict(key=r["key"], lib=libkey, family=r["family"], name=r["name"],
                   IN=nin, OUT=nout, DFF=tc["FF"], INV=tc["$_NOT_"], AND=tc["$_AND_"] + tc["$_ANDNOT_"], NAND=tc["$_NAND_"],
                   OR=tc["$_OR_"] + tc["$_ORNOT_"], NOR=tc["$_NOR_"], XOR=tc["$_XOR_"] + tc["$_XNOR_"], MUX=tc["$_MUX_"],
                   OTHER=tc["OTHER"], n_gates=sum(tc.values()), n_edges=len(edges),
                   fanout_mean=float(outdeg.mean()), fanout_max=int(outdeg.max()), logic_depth=depth,
                   post_cells=post.get("num_cells", 0), post_area=post.get("area", float("nan")),
                   post_pin_cap=sum(caps.get(k, 0.0) * v for k, v in pc.items()),
                   post_ff=sum(v for k, v in pc.items() if k.startswith(ff_names)),
                   unknown_prior_types=",".join(sorted(t for t in raw if prior_type(t) is None)),
                   t_label_s=r.get("seconds", float("nan")), sequential=int(tc["FF"] > 0),
                   ff_frac=tc["FF"] / max(1, sum(tc.values())),
                   arith_frac=(tc["$_XOR_"] + tc["$_XNOR_"] + tc["$_MUX_"]) / max(1, sum(tc.values())))
        for a, p in r["power"].items():
            row[f"P_total_{a}"] = p["Total"]["total"]
            row[f"P_comb_{a}"] = p.get("Combinational", {}).get("total", float("nan"))
            row[f"P_seq_{a}"] = p.get("Sequential", {}).get("total", float("nan"))
            row[f"P_leak_{a}"] = p["Total"]["leakage"]
            row[f"P_phys_{a}"] = sum(n * prior[pt][a] for t, n in raw.items() if (pt := prior_type(t)) and a in prior[pt])
            row[f"P_physlib_{a}"] = sum(n * prior_lib[pt][a] for t, n in raw.items() if (pt := prior_type(t)) and a in prior_lib[pt])
            row[f"P_phys_ff_{a}"] = raw_ff = sum(n * prior["FF"][a] for t, n in raw.items() if prior_type(t) == "FF")
            row[f"P_physlib_ff_{a}"] = sum(n * prior_lib["FF"][a] for t, n in raw.items() if prior_type(t) == "FF")
            row[f"pffs_lib_{a}"] = row[f"P_physlib_ff_{a}"] / row[f"P_physlib_{a}"] if row[f"P_physlib_{a}"] > 0 else 0.0
        rows.append(row)
        graphs[r["key"]] = (nodes, edges)
    df = pd.DataFrame(rows)
    if df.empty:
        raise SystemExit(f"no circuit labelled successfully on {libkey} - see data_audit/label_audit.csv")
    sig = df[["IN", "OUT", "n_gates", "n_edges", "DFF", "INV", "AND", "OR", "XOR", "MUX", "post_cells"]].astype(str).agg("|".join, axis=1)
    df["dup_of"] = ""
    seen = {}
    for i, s in sig.items():
        if s in seen:
            df.at[i, "dup_of"] = df.at[seen[s], "key"]
        else:
            seen[s] = i
    return df, graphs


# ------------------------------------------------------------------ E. models
def ape(y_log, p_log):
    import numpy as np
    return np.abs(10 ** np.asarray(p_log) - 10 ** np.asarray(y_log)) / 10 ** np.asarray(y_log)


def metrics(y_log, p_log):
    import numpy as np
    from scipy.stats import spearmanr
    y, p = np.asarray(y_log), np.asarray(p_log)
    ss = ((y - y.mean()) ** 2).sum()
    e = ape(y, p)
    return dict(MAPE=float(e.mean()), MdAPE=float(np.median(e)), MALE=float(np.abs(y - p).mean()), R2_log=float(1 - ((y - p) ** 2).sum() / ss) if ss > 0 else float("nan"),
                Spearman=float(spearmanr(y, p).correlation) if len(y) > 2 else float("nan"), n=int(len(y)))


def tabular_models(seed):
    from sklearn.linear_model import LinearRegression, RidgeCV
    from sklearn.neighbors import KNeighborsRegressor
    from sklearn.svm import SVR
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from xgboost import XGBRegressor
    return {
        "LR": (make_pipeline(StandardScaler(), LinearRegression()), {}),
        "KNN": (make_pipeline(StandardScaler(), KNeighborsRegressor()), {"kneighborsregressor__n_neighbors": [2, 3, 5]}),
        "SVM": (make_pipeline(StandardScaler(), SVR()), {"svr__C": [1, 10, 100], "svr__epsilon": [0.01, 0.05]}),
        "RF": (RandomForestRegressor(n_estimators=300, random_state=seed), {"min_samples_leaf": [1, 3]}),
        "XGB": (XGBRegressor(n_estimators=300, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, random_state=seed, verbosity=0),
                {"max_depth": [2, 4]}),
        "Ridge": (make_pipeline(StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100])), {}),
    }


def fit_tuned(est, grid, X, y, groups):
    from sklearn.model_selection import GridSearchCV, GroupKFold
    ng = len(set(groups))
    if "kneighborsregressor__n_neighbors" in est.get_params():
        kmax = max(1, int(len(y) * (1 - 1 / max(ng, 2))) - 1)
        est.set_params(kneighborsregressor__n_neighbors=min(3, kmax))
        if grid:
            grid = {k: [v for v in vs if v <= kmax] or [1] for k, vs in grid.items()}
    if not grid or ng < 2:
        return est.fit(X, y)
    gs = GridSearchCV(est, grid, cv=GroupKFold(n_splits=min(ng, 3)), scoring="neg_mean_absolute_error")
    gs.fit(X, y, groups=groups)
    return gs.best_estimator_


FEATSETS = {
    "base": BASE_FEATS,
    "rtl": BASE_FEATS + ["XOR", "MUX", "OTHER", "n_gates", "n_edges", "fanout_mean", "fanout_max", "logic_depth"],
    "post": ["IN", "OUT", "post_cells", "post_area", "post_pin_cap", "post_ff"],
}


def Xof(df, fs):
    import numpy as np
    return np.log1p(df[FEATSETS[fs]].clip(lower=0).astype(float).values)


def Xseq(df, a):
    """N5: rtl features + sequential descriptors (flip-flop fraction, prior flip-flop share at activity a)."""
    import numpy as np
    return np.c_[Xof(df, "rtl"), df["ff_frac"].values.astype(float), df[f"pffs_lib_{a}"].values.astype(float)]


SEQ_FEATS = FEATSETS["rtl"] + ["ff_frac", "prior_ff_share"]


def nnls_energy(Xc_tr, y_tr):
    """Learned per-gate energy (non-negative, relative-error weighted) - the 'additive structure without a library' baseline."""
    import numpy as np
    from scipy.optimize import nnls
    A = np.c_[Xc_tr, np.ones(len(Xc_tr))]
    w = 1 / y_tr
    c, _ = nnls(A * w[:, None], y_tr * w)
    return c


def lofo_models(df, a, seed, target="total"):
    """Leave-one-family-out predictions (log10 W) for every model. target: total | comb (logic-only)."""
    import numpy as np, pandas as pd
    ycol = f"P_{target}_{a}"
    ok = df[ycol] > 0
    df = df[ok].reset_index(drop=True)
    y = np.log10(df[ycol].values)
    prior = np.log10(df[f"P_phys_{a}"].values)
    priorlib = np.log10(df[f"P_physlib_{a}"].values)
    fam = df.family.values
    Xc = df[COUNT_COLS].values.astype(float)
    preds = []
    tag = "" if target == "total" else "[logic]"

    def add(te, name, p):
        preds.append(pd.DataFrame(dict(key=df.key[te].values, family=df.family[te].values, model=name + tag, seed=seed, y=y[te], pred=p)))

    for test_fam in sorted(set(fam)):
        tr, te = fam != test_fam, fam == test_fam
        if tr.sum() < 5:
            continue
        T = tabular_models(seed)
        for fs in ["base", "rtl", "post"]:
            X = Xof(df, fs)
            for mname in (["LR", "KNN", "SVM", "RF", "XGB"] if fs == "base" else ["RF", "XGB"]):
                est, grid = tabular_models(seed)[mname]
                add(te, f"{mname}@{fs}", fit_tuned(est, grid, X[tr], y[tr], fam[tr]).predict(X[te]))
        Xr = Xof(df, "rtl")
        for pname, pr in (("PhysXGB@rtl", prior), ("PhysLibXGB@rtl", priorlib)):
            est, grid = tabular_models(seed)["XGB"]
            add(te, pname, pr[te] + fit_tuned(est, grid, Xr[tr], (y - pr)[tr], fam[tr]).predict(Xr[te]))
        Xs = Xseq(df, a)
        est, grid = tabular_models(seed)["XGB"]
        add(te, "PhysLibXGB@rtl+seq", priorlib[te] + fit_tuned(est, grid, Xs[tr], (y - priorlib)[tr], fam[tr]).predict(Xs[te]))
        for pname, pr in (("PriorOnly", prior), ("LibPriorOnly", priorlib)):
            add(te, pname, pr[te] + float(np.median((y - pr)[tr])))
        c = nnls_energy(Xc[tr], 10 ** y[tr])
        lp = np.log10(np.maximum(np.c_[Xc, np.ones(len(df))] @ c, 1e-15))
        add(te, "NNLS-energy", lp[te])
        # v1.3: cross-fitted residual targets (out-of-family NNLS predictions on the training families), as for the
        # liberty prior, which is never fitted to the training labels
        lp_oof = lp.copy()
        trf = np.where(tr)[0]
        for inner in sorted(set(fam[tr])):
            fi, ci_ = trf[fam[trf] != inner], trf[fam[trf] == inner]
            ci_c = nnls_energy(Xc[fi], 10 ** y[fi])
            lp_oof[ci_] = np.log10(np.maximum(np.c_[Xc[ci_], np.ones(len(ci_))] @ ci_c, 1e-15))
        est, grid = tabular_models(seed)["XGB"]
        add(te, "NNLS+XGB@rtl", lp[te] + fit_tuned(est, grid, Xr[tr], (y - lp_oof)[tr], fam[tr]).predict(Xr[te]))
        est, grid = tabular_models(seed)["Ridge"]
        add(te, "LogLinear@counts", est.fit(np.log1p(Xc[tr]), y[tr]).predict(np.log1p(Xc[te])))
        from sklearn.linear_model import LinearRegression
        Xn = np.log1p(df[["n_gates"]].values)
        add(te, "Naive@gates", LinearRegression().fit(Xn[tr], y[tr]).predict(Xn[te]))
    return pd.concat(preds, ignore_index=True)


def random_split_base(df, a):
    """Base-paper protocol: random 80/20 split, base features, per seed (for H4)."""
    import numpy as np, pandas as pd
    from sklearn.model_selection import train_test_split
    y = np.log10(df[f"P_total_{a}"].values)
    X = Xof(df, "base")
    out = []
    for s in [11, 22, 33, 44, 55]:
        tr, te = train_test_split(np.arange(len(df)), test_size=0.2, random_state=s)
        for mname in ["LR", "KNN", "SVM", "RF"]:
            est, grid = tabular_models(s)[mname]
            m = fit_tuned(est, grid, X[tr], y[tr], np.array(["g"] * len(tr)))
            out.append(pd.DataFrame(dict(key=df.key.values[te], family=df.family.values[te], model=f"{mname}@base[random]", seed=s, y=y[te], pred=m.predict(X[te]))))
    return pd.concat(out, ignore_index=True)


GNN_TIMES = []


def gnn_lofo(df, graphs, a, prior_types, seeds, curve_rows):
    """Node-level energy decomposition: graph power = sum_v prior_v * exp(g_v) (+ a fitted offset); g_v from GraphSAGE."""
    import numpy as np, pandas as pd, torch
    from torch_geometric.data import Data
    from torch_geometric.loader import DataLoader
    from torch_geometric.nn import SAGEConv
    from torch_geometric.utils import scatter
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    y_all = np.log10(df[f"P_total_{a}"].values)
    pmean = float(np.mean([v[a] for v in prior_types.values()]))
    data = []
    for i, k in enumerate(df.key):
        nodes, edges = graphs[k]
        x = np.zeros((len(nodes), len(TYPE_VOCAB) + 1), dtype=np.float32)
        pv = np.zeros(len(nodes), dtype=np.float32)
        for j, t in enumerate(nodes):
            x[j, TYPE_VOCAB.index(t)] = 1
            pv[j] = prior_types.get(t, {}).get(a, 0.0) / pmean
            x[j, -1] = pv[j]
        ei = torch.tensor(np.array(edges, dtype=np.int64).T if edges else np.zeros((2, 0), dtype=np.int64))
        data.append(Data(x=torch.tensor(x), edge_index=ei, pv=torch.tensor(pv), y=torch.tensor([y_all[i]], dtype=torch.float32),
                         idx=torch.tensor([i])))

    class Net(torch.nn.Module):
        def __init__(s, h=48):
            super().__init__()
            s.c1, s.c2, s.c3 = SAGEConv(len(TYPE_VOCAB) + 1, h), SAGEConv(h, h), SAGEConv(h, h)
            s.out = torch.nn.Linear(h, 1)
            torch.nn.init.zeros_(s.out.weight); torch.nn.init.zeros_(s.out.bias)   # starts at the prior

        def forward(s, b):
            z = torch.relu(s.c1(b.x, b.edge_index))
            z = torch.relu(s.c2(z, b.edge_index))
            z = torch.relu(s.c3(z, b.edge_index))
            g = torch.clamp(s.out(z).view(-1), -3, 3)
            e = b.pv * torch.exp(g)
            tot = scatter(e, b.batch, dim=0, dim_size=b.num_graphs, reduce="sum")
            return torch.log10(tot + 1e-12) + math.log10(pmean)

    fam = df.family.values
    out = []
    for seed in seeds:
        for test_fam in sorted(set(fam)):
            torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
            tr = [d for d, f in zip(data, fam) if f != test_fam]
            te = [d for d, f in zip(data, fam) if f == test_fam]
            net = Net().to(dev)
            offset = torch.nn.Parameter(torch.zeros(1, device=dev))
            opt = torch.optim.Adam(list(net.parameters()) + [offset], lr=2e-3, weight_decay=1e-4)
            ld = DataLoader(tr, batch_size=8, shuffle=True)
            for ep in range(CFG["GNN_EPOCHS"]):
                net.train(); tot = 0.0
                for b in ld:
                    b = b.to(dev)
                    loss = torch.nn.functional.smooth_l1_loss(net(b) + offset, b.y, beta=0.1)
                    opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item() * b.num_graphs
                if ep % 25 == 0 or ep == CFG["GNN_EPOCHS"] - 1:
                    curve_rows.append(dict(model="PhysiPower-GNN", seed=seed, test_family=test_fam, epoch=ep, train_loss=tot / len(tr)))
            net.eval()
            with torch.no_grad():
                t_inf = time.time()
                for b in DataLoader(te, batch_size=1):
                    net(b.to(dev))
                if dev == "cuda":
                    torch.cuda.synchronize()
                GNN_TIMES.append((time.time() - t_inf) / max(1, len(te)))
                for b in DataLoader(te, batch_size=8):
                    b = b.to(dev)
                    p = (net(b) + offset).cpu().numpy()
                    for j, i in enumerate(b.idx.cpu().numpy()):
                        out.append(dict(key=df.key.iloc[i], family=test_fam, model="PhysiPower-GNN@graph", seed=seed, y=y_all[i], pred=float(p[j])))
    return pd.DataFrame(out)


def conformal_lofo(df, a, seed):
    """Intervals on log10 power for the lead model (liberty prior + XGBoost residual). Calibration residuals come from an
    inner leave-one-family-out loop over the TRAINING families only (the test family is never used for calibration).
    Variants: absolute split-conformal; Mondrian by size tertile; Mondrian by sequential/combinational; CQR (XGBoost
    quantile); N4 difficulty-normalised (score |r| / sigma(x), sigma from a small log-linear model of |r| fitted on the
    calibration residuals); one-sided 90% upper bounds (constant and normalised)."""
    import numpy as np, pandas as pd
    from xgboost import XGBRegressor
    from sklearn.linear_model import RidgeCV
    y = np.log10(df[f"P_total_{a}"].values)
    prior = np.log10(df[f"P_physlib_{a}"].values)
    X = Xof(df, "rtl")
    D = np.c_[np.log10(df.n_gates.values + 1), df.ff_frac.values, df.arith_frac.values, np.log1p(np.maximum(df.logic_depth.values, 0)),
              np.log1p(df.fanout_mean.values)]                                     # difficulty descriptors for sigma(x)
    fam = df.family.values
    seq = df.sequential.values.astype(int)
    size_bin = np.digitize(np.log10(df.n_gates.values + 1), np.quantile(np.log10(df.n_gates.values + 1), [1 / 3, 2 / 3]))
    alpha = CFG["CONF_ALPHA"]
    qfun = lambda r, lev: float(np.quantile(r, min(1.0, math.ceil((len(r) + 1) * lev) / len(r)), method="higher")) if len(r) else float("inf")

    def fit_pt(idx):
        est, grid = tabular_models(seed)["XGB"]
        return fit_tuned(est, grid, X[idx], (y - prior)[idx], fam[idx])

    def fit_q(idx, q):
        return XGBRegressor(objective="reg:quantileerror", quantile_alpha=q, n_estimators=300, learning_rate=0.05, max_depth=2,
                            subsample=0.8, random_state=seed, verbosity=0).fit(X[idx], (y - prior)[idx])
    rows = []
    for test_fam in sorted(set(fam)):
        tr = np.where(fam != test_fam)[0]
        res, sres, bins, sq, cqr, cidx = [], [], [], [], [], []
        for cal_fam in sorted(set(fam[tr])):
            fi = tr[fam[tr] != cal_fam]; ci = tr[fam[tr] == cal_fam]
            if len(fi) < 5:
                continue
            pc = prior[ci] + fit_pt(fi).predict(X[ci])
            res += list(np.abs(y[ci] - pc)); sres += list(y[ci] - pc); bins += list(size_bin[ci]); sq += list(seq[ci]); cidx += list(ci)
            lo_m, hi_m = fit_q(fi, alpha / 2), fit_q(fi, 1 - alpha / 2)
            lo, hi = prior[ci] + lo_m.predict(X[ci]), prior[ci] + hi_m.predict(X[ci])
            cqr += list(np.maximum(lo - y[ci], y[ci] - hi))
        res, sres, bins, sq, cqr, cidx = map(np.array, (res, sres, bins, sq, cqr, cidx))
        sig_m = RidgeCV(alphas=[0.1, 1, 10, 100]).fit(D[cidx], np.log(res + 1e-3))
        sig = lambda idx: np.exp(sig_m.predict(D[idx]))
        s_cal = sig(cidx)
        q_abs, q_up, q_cqr = qfun(res, 1 - alpha), qfun(sres, 1 - alpha), qfun(cqr, 1 - alpha)
        q_norm, q_upn = qfun(res / s_cal, 1 - alpha), qfun(sres / s_cal, 1 - alpha)
        q_bin = {b: (qfun(res[bins == b], 1 - alpha) if (bins == b).sum() >= 5 else q_abs) for b in range(3)}
        q_seq = {b: (qfun(res[sq == b], 1 - alpha) if (sq == b).sum() >= 8 else q_abs) for b in (0, 1)}
        m = fit_pt(tr)
        lo_m, hi_m = fit_q(tr, alpha / 2), fit_q(tr, 1 - alpha / 2)
        te = np.where(fam == test_fam)[0]
        p = prior[te] + m.predict(X[te])
        s_te = sig(te)
        lo_c, hi_c = prior[te] + lo_m.predict(X[te]) - q_cqr, prior[te] + hi_m.predict(X[te]) + q_cqr
        for j, i in enumerate(te):
            qb, qs = q_bin[size_bin[i]], q_seq[seq[i]]
            r = y[i] - p[j]
            rows.append(dict(key=df.key.iloc[i], family=test_fam, seed=seed, y=y[i], pred=p[j], n_cal=len(res), sequential=int(seq[i]),
                             abs_cov=bool(abs(r) <= q_abs), abs_width=10 ** (2 * q_abs),
                             mond_cov=bool(abs(r) <= qb), mond_width=10 ** (2 * qb),
                             mondseq_cov=bool(abs(r) <= qs), mondseq_width=10 ** (2 * qs),
                             cqr_cov=bool(lo_c[j] <= y[i] <= hi_c[j]), cqr_width=10 ** (hi_c[j] - lo_c[j]),
                             norm_cov=bool(abs(r) <= q_norm * s_te[j]), norm_width=10 ** (2 * q_norm * s_te[j]),
                             up_cov=bool(r <= q_up), up_factor=10 ** q_up,
                             upn_cov=bool(r <= q_upn * s_te[j]), upn_factor=10 ** (q_upn * s_te[j]),
                             ratio=10 ** r,
                             **{f"margin{int(mg * 100)}_cov": bool(10 ** y[i] <= 10 ** p[j] * (1 + mg)) for mg in CFG["MARGINS"]}))
    return pd.DataFrame(rows)


def guardband_comparison(conf):
    """N3 equal-margin test. For each guard-band rule: coverage and mean multiplicative margin on the SAME test circuits.
    Fixed-margin rows: (i) the same margin as the median conformal factor; (ii) the fixed margin that would be needed to
    reach the conformal coverage (chosen AFTER seeing the test circuits - an optimistic, oracle choice for fixed margins)."""
    import numpy as np, pandas as pd
    rows = []
    for name, cov, fac in (("conformal upper (constant)", conf.up_cov, conf.up_factor), ("conformal upper (normalised, N4)", conf.upn_cov, conf.upn_factor)):
        f_med = float(np.median(fac))
        rows.append(dict(rule=name, coverage=float(cov.mean()), mean_factor=float(np.mean(fac)), median_factor=f_med))
        rows.append(dict(rule=f"fixed margin = {name} median ({f_med:.2f}x)", coverage=float((conf.ratio <= f_med).mean()),
                         mean_factor=f_med, median_factor=f_med))
        need = float(np.quantile(conf.ratio, min(1.0, float(cov.mean())), method="higher"))
        rows.append(dict(rule=f"fixed margin needed for equal coverage to {name} (oracle)", coverage=float((conf.ratio <= need).mean()),
                         mean_factor=need, median_factor=need))
    for mg in CFG["MARGINS"]:
        rows.append(dict(rule=f"fixed +{int(mg * 100)}%", coverage=float(conf[f"margin{int(mg * 100)}_cov"].mean()), mean_factor=1 + mg, median_factor=1 + mg))
    return pd.DataFrame(rows)


def activity_shift(df, a_train, seed):
    """N6: residual models trained at activity a_train; tested on every other activity with the prior evaluated at the
    test activity (leave-one-family-out). Base-feature models carry no activity information and are reported as-is."""
    import numpy as np, pandas as pd
    fam = df.family.values
    Xr, Xb = Xof(df, "rtl"), Xof(df, "base")
    out = []
    ytr = np.log10(df[f"P_total_{a_train}"].values)
    pl_tr = np.log10(df[f"P_physlib_{a_train}"].values)
    for a_te in [str(x) for x in CFG["ACTIVITIES"]]:
        yte = np.log10(df[f"P_total_{a_te}"].values)
        pl_te = np.log10(df[f"P_physlib_{a_te}"].values)
        for test_fam in sorted(set(fam)):
            tr, te = fam != test_fam, fam == test_fam
            est, grid = tabular_models(seed)["XGB"]
            p = pl_te[te] + fit_tuned(est, grid, Xr[tr], (ytr - pl_tr)[tr], fam[tr]).predict(Xr[te])
            est2, grid2 = tabular_models(seed)["XGB"]
            pb = fit_tuned(est2, grid2, Xb[tr], ytr[tr], fam[tr]).predict(Xb[te])
            for k, yy, pp, bb in zip(df.key[te], yte[te], p, pb):
                out.append(dict(key=k, family=test_fam, seed=seed, a_train=a_train, a_test=a_te, y=yy, lead=pp, xgb_base=bb))
    return pd.DataFrame(out)


def cross_node(dfs, a, seed):
    """N7 / H3: source Nangate45 -> target sky130 (held-out family on the target node). No library-indicator feature
    (v1.1's few-shot runs overfit it). Prior swap = target-library prior + residual model trained on source (+ k% target
    circuits of other families). 'recal' adds the median residual of the k% target circuits as an offset. In-node
    reference = target-only leave-one-family-out."""
    import numpy as np, pandas as pd
    if "sky130hd" not in dfs:
        return pd.DataFrame()
    S, T = dfs["nangate45"], dfs["sky130hd"]
    common = sorted(set(S.name + "|" + S.family) & set(T.name + "|" + T.family))
    S = S[(S.name + "|" + S.family).isin(common)].reset_index(drop=True)
    T = T[(T.name + "|" + T.family).isin(common)].reset_index(drop=True)
    rng = np.random.default_rng(seed)
    rows = []
    for pcol in ("P_physlib", "P_phys"):
        for test_fam in sorted(set(T.family)):
            te = T[T.family == test_fam]
            tgt_pool = T[T.family != test_fam]
            for k in CFG["FEWSHOT"] + ["in-node"]:
                pick = tgt_pool.iloc[:0]
                if k == "in-node":
                    train = tgt_pool
                else:
                    pick = tgt_pool.sample(frac=k, random_state=int(rng.integers(1e6))) if k > 0 else tgt_pool.iloc[:0]
                    train = pd.concat([S[S.family != test_fam], pick], ignore_index=True)
                ytr = np.log10(train[f"P_total_{a}"].values) - np.log10(train[f"{pcol}_{a}"].values)
                est, grid = tabular_models(seed)["XGB"]
                m = fit_tuned(est, grid, Xof(train, "rtl"), ytr, train.family.values)
                p = np.log10(te[f"{pcol}_{a}"].values) + m.predict(Xof(te, "rtl"))
                off = 0.0
                if len(pick) >= CFG["MIN_RECAL_N"]:
                    off = float(np.median(np.log10(pick[f"P_total_{a}"].values) - np.log10(pick[f"{pcol}_{a}"].values) - m.predict(Xof(pick, "rtl"))))
                for key, yy, pp in zip(te.key, np.log10(te[f"P_total_{a}"].values), p):
                    rows.append(dict(key=key, family=test_fam, seed=seed, prior=pcol, setting=str(k), variant="swap", y=yy, pred=pp))
                    if len(pick) >= CFG["MIN_RECAL_N"]:
                        rows.append(dict(key=key, family=test_fam, seed=seed, prior=pcol, setting=str(k), variant="swap+recal", y=yy, pred=pp + off))
    return pd.DataFrame(rows)


def residual_attribution(df, a):
    """N10: which pre-synthesis descriptors drive the learned correction to the liberty prior (exact TreeSHAP contributions
    from XGBoost, residual model fitted on all benchmark circuits; reported overall and per family)."""
    import numpy as np, pandas as pd, xgboost as xgb
    X = Xof(df, "rtl")
    r = np.log10(df[f"P_total_{a}"].values) - np.log10(df[f"P_physlib_{a}"].values)
    est, grid = tabular_models(11)["XGB"]
    m = fit_tuned(est, grid, X, r, df.family.values)
    C = m.get_booster().predict(xgb.DMatrix(X), pred_contribs=True)[:, :-1]
    names = FEATSETS["rtl"]
    out = [dict(scope="ALL", feature=n, mean_abs_contrib=float(np.abs(C[:, k]).mean()), mean_contrib=float(C[:, k].mean())) for k, n in enumerate(names)]
    for f in sorted(set(df.family)):
        sel = df.family.values == f
        out += [dict(scope=f, feature=n, mean_abs_contrib=float(np.abs(C[sel, k]).mean()), mean_contrib=float(C[sel, k].mean())) for k, n in enumerate(names)]
    out.append(dict(scope="ALL", feature="(residual log10 mean, |mean|)", mean_abs_contrib=float(np.abs(r).mean()), mean_contrib=float(r.mean())))
    return pd.DataFrame(out).sort_values(["scope", "mean_abs_contrib"], ascending=[True, False])


def paired_stats(preds, ref, others):
    """v1.3 primary: per-circuit |log10 error| averaged over seeds, Wilcoxon signed-rank, Holm (p_holm). Secondary
    (v1.2 protocol): per-circuit APE, paired t-test + bootstrap CI of the mean difference (other - ref), d_z."""
    import numpy as np, pandas as pd
    from scipy.stats import ttest_rel, wilcoxon
    P = preds.assign(ape=ape(preds.y, preds.pred)).groupby(["model", "key"]).ape.mean().unstack(0)
    Lg = preds.assign(ale=(preds.y - preds.pred).abs()).groupby(["model", "key"]).ale.mean().unstack(0)
    rows = []
    rng = np.random.default_rng(0)
    for o in others:
        if o not in P or ref not in P:
            continue
        d = (P[o] - P[ref]).dropna()
        if len(d) < 3:
            continue
        t = ttest_rel(P.loc[d.index, o], P.loc[d.index, ref])
        boot = [rng.choice(d.values, len(d)).mean() for _ in range(5000)]
        dl = (Lg.loc[d.index, o] - Lg.loc[d.index, ref])
        w = wilcoxon(Lg.loc[d.index, o], Lg.loc[d.index, ref]) if (dl != 0).any() else None
        rows.append(dict(reference=ref, comparator=o, n_circuits=len(d), MALE_ref=Lg.loc[d.index, ref].mean(), MALE_comp=Lg.loc[d.index, o].mean(),
                         ref_better_share=float((dl > 0).mean()), p_wilcoxon=float(w.pvalue) if w else 1.0,
                         mean_APE_ref=P.loc[d.index, ref].mean(),
                         mean_APE_comp=P.loc[d.index, o].mean(), diff_comp_minus_ref=d.mean(),
                         ci_lo=np.percentile(boot, 2.5), ci_hi=np.percentile(boot, 97.5), t=t.statistic, p=t.pvalue,
                         d_z=d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else float("nan")))
    R = pd.DataFrame(rows)
    def holm(pv):
        order = pv.argsort().values
        adj, running = np.empty(len(pv)), 0.0
        for rank, i in enumerate(order):
            running = max(running, min(1.0, (len(pv) - rank) * pv.iloc[i]))
            adj[i] = running
        return adj
    if len(R):
        R["p_holm"] = holm(R.p_wilcoxon)            # primary (v1.3)
        R["p_holm_ttest_APE"] = holm(R.p)           # secondary (v1.2 protocol)
    return R


# ------------------------------------------------------------------ F. driver
def _label_job(job):
    c, libs_ = job   # both libraries of one circuit in one worker (they share the pre-synthesis folder)
    return [label_circuit(c, l_) for l_ in libs_]


def main():
    import numpy as np, pandas as pd
    t0 = time.time()
    json.dump(CFG, open(os.path.join(OUTD["config"], "config.json"), "w"), indent=1)
    log(f"P27 pipeline {CFG['MODEL_VERSION']} MODE={MODE} account={CFG['RUN_ACCOUNT']} seeds={CFG['SEEDS']}")
    if MODE == "SMOKE":
        log("SMOKE_TEST: engineering check only - performance numbers are meaningless and not for publication")
    fetch_sources()
    circuits = list_circuits()
    micro_checkpoint("sources", "ON_OBJECTIVE", [CFG["SRC"]], f"{len(circuits)} circuits listed")
    libs = list(CFG["LIBS"])
    jobs = [(c, libs) for c in circuits]
    # v1.4: labelling runs in parallel worker processes (each job writes only its own files; results kept in job order)
    from concurrent.futures import ProcessPoolExecutor
    nw = int(os.environ.get("P27_JOBS", str(max(1, min(4, os.cpu_count() or 1)))))
    log(f"labelling {len(jobs)} circuits x {len(libs)} libraries with {nw} parallel workers")
    recs = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for i, r in enumerate(ex.map(_label_job, jobs)):
            recs.extend(r)
            if i % 10 == 0:
                el = time.time() - t0
                log(f"progress {i + 1}/{len(jobs)} circuits, elapsed {el / 60:.1f} min, ETA {el / (i + 1) * (len(jobs) - i - 1) / 60:.1f} min")
    audit = pd.DataFrame([{k: r.get(k) for k in ["key", "lib", "family", "name", "status", "n_pre_cells", "n_ff", "ff_expected", "t_pre", "t_map", "t_sta", "seconds", "msg"]} for r in recs])
    audit.to_csv(os.path.join(OUTD["data_audit"], "label_audit.csv"), index=False)
    micro_checkpoint("labels", "ON_OBJECTIVE", [OUTD["labels"]], repr(audit.groupby(["lib", "status"]).size().to_dict()))

    dfs, dfs_all, graphs, priors, qc_rows = {}, {}, {}, {}, []
    for l in libs:
        priors[l] = characterise(l)
        plib = liberty_analytic_prior(l)
        df, g = build_features(recs, l, priors[l], plib)
        # v1.3 LABEL FIX 2 (pre-declared QC): implied mean net toggle rate > 1 per cycle at the 10% input activity
        ratio = pd.concat([df[f"P_total_{a_}"] / df[f"P_phys_{a_}"] for a_ in [str(x) for x in CFG["ACTIVITIES"]]], axis=1).max(axis=1)
        df["qc_ratio_max"] = ratio
        df["qc_excluded"] = ratio > CFG["QC_MAX_RATIO"]
        df.to_csv(os.path.join(OUTD["features"], f"features_{l}.csv"), index=False)
        qc_rows.append(df[["key", "lib", "family", "name", "n_gates", "qc_ratio_max", "qc_excluded"]])
        dfs_all[l] = df[df.dup_of == ""].reset_index(drop=True)
        dfs[l] = df[(df.dup_of == "") & ~df.qc_excluded].reset_index(drop=True)
        graphs[l] = g
        assert dfs[l].key.is_unique
    qc = pd.concat(qc_rows, ignore_index=True).sort_values("qc_ratio_max", ascending=False)
    qc.to_csv(os.path.join(OUTD["tables"], "label_qc.csv"), index=False)
    log("label QC excluded: " + (", ".join(qc[qc.qc_excluded].key) or "none"))
    acc = []
    for l in libs:
        A, D, F = audit[audit.lib == l], pd.read_csv(os.path.join(OUTD["features"], f"features_{l}.csv")), dfs[l]
        for f in sorted(A.family.unique()):
            acc.append(dict(lib=l, family=f, listed=int((A.family == f).sum()), labelled_ok=int(((A.family == f) & (A.status == "ok")).sum()),
                            deferred_size=int(((A.family == f) & (A.status == "deferred_size")).sum()),
                            failed=int(((A.family == f) & A.status.str.contains("fail|timeout")).sum()),
                            ff_mismatch=int(((A.family == f) & (A.status == "ff_mismatch")).sum()),
                            structural_duplicates_removed=int(((D.family == f) & D.dup_of.fillna("").ne("")).sum()),
                            qc_excluded=int(((D.family == f) & D.qc_excluded & D.dup_of.fillna("").eq("")).sum()), final_n=int((F.family == f).sum())))
    acc = pd.DataFrame(acc)
    acc.to_csv(os.path.join(OUTD["data_audit"], "DATA_ACCOUNTING.csv"), index=False)
    log("\n" + acc.to_string(index=False))
    micro_checkpoint("features", "ON_OBJECTIVE", [OUTD["features"]])

    a = str(CFG["PRIMARY_ACTIVITY"])
    P0 = CFG["PRIMARY_LIB"]
    bench = dfs[P0][dfs[P0].family != "riscv"].reset_index(drop=True)
    # leakage assertion: no structural duplicate across families
    assert bench.dup_of.eq("").all()
    preds = pd.concat([lofo_models(bench, a, s) for s in CFG["SEEDS"]] +
                      [lofo_models(bench, a, s, target="comb") for s in CFG["SEEDS"]] + [random_split_base(bench, a)], ignore_index=True)
    curve = []
    preds = pd.concat([preds, gnn_lofo(bench, graphs[P0], a, priors[P0], CFG["SEEDS"], curve)], ignore_index=True)
    # v1.3 accuracy tier: equal-weight log10 mean of the fast model and the GNN (no tuned weight)
    hy = preds[preds.model == CFG["LEAD"]].merge(preds[preds.model == "PhysiPower-GNN@graph"][["key", "seed", "pred"]], on=["key", "seed"], suffixes=("", "_g"))
    hy = hy.assign(model=CFG["HYBRID"], pred=(hy.pred + hy.pred_g) / 2).drop(columns="pred_g")
    preds = pd.concat([preds, hy], ignore_index=True)
    pfile = os.path.join(OUTD["predictions"], f"predictions_{P0}_act{a}.csv")
    preds.to_csv(pfile, index=False)
    bench_all = dfs_all[P0][dfs_all[P0].family != "riscv"].reset_index(drop=True)
    sens_models = [CFG["LEAD"], "PhysXGB@rtl", "NNLS-energy", "NNLS+XGB@rtl", "XGB@rtl", "XGB@post", "PriorOnly"]
    if len(bench_all) > len(bench):
        sp = pd.concat([lofo_models(bench_all, a, s_) for s_ in CFG["SEEDS"]], ignore_index=True)
        sp = sp[sp.model.isin(sens_models)]
        sens = pd.DataFrame([dict(model=m_, **metrics(g_.y, g_.pred)) for m_, g_ in sp.groupby("model")])
        sens = sens.merge(paired_stats(sp, CFG["LEAD"], [x for x in sens_models if x != CFG["LEAD"]])[["comparator", "p_wilcoxon", "p_holm"]],
                          left_on="model", right_on="comparator", how="left").drop(columns="comparator")
    else:
        sens = pd.DataFrame([dict(note="no circuit excluded by label QC on the primary library")])
    sens.to_csv(os.path.join(OUTD["tables"], "sensitivity_all_circuits.csv"), index=False)
    ash = pd.concat([activity_shift(bench, a, s) for s in CFG["SEEDS"]], ignore_index=True)   # N6
    ash.to_csv(os.path.join(OUTD["predictions"], "predictions_activity_shift.csv"), index=False)
    ash_tab = pd.DataFrame([dict(a_train=a, a_test=at, lead_MAPE=float(ape(g.y, g.lead).mean()), xgb_base_MAPE=float(ape(g.y, g.xgb_base).mean()), n=len(g))
                            for at, g in ash.groupby("a_test")])
    ash_tab.to_csv(os.path.join(OUTD["tables"], "activity_shift.csv"), index=False)
    pd.DataFrame(curve).to_csv(os.path.join(OUTD["logs"], "gnn_curve.csv"), index=False)
    log_traceability_edge(os.path.join(OUTD["features"], f"features_{P0}.csv"), pfile, "features->predictions")
    micro_checkpoint("models", "ON_OBJECTIVE", [pfile])

    per = pd.DataFrame([dict(model=m, seed=s, **metrics(g.y, g.pred)) for (m, s), g in preds.groupby(["model", "seed"])])
    agg = per.groupby("model").agg(MALE=("MALE", "mean"), MdAPE=("MdAPE", "mean"), MAPE_mean=("MAPE", "mean"), MAPE_sd=("MAPE", "std"),
                                   R2_log=("R2_log", "mean"), Spearman=("Spearman", "mean"), n=("n", "first")).reset_index().sort_values("MALE")
    per.to_csv(os.path.join(OUTD["tables"], "metrics_per_seed.csv"), index=False)
    agg.to_csv(os.path.join(OUTD["tables"], "metrics_summary.csv"), index=False)
    fam_tab = []
    for (m, f), g in preds[~preds.model.str.contains(r"\[random\]")].groupby(["model", "family"]):
        fam_tab.append(dict(model=m, family=f, **metrics(g.y, g.pred), insufficient_n=g.key.nunique() < CFG["MIN_N_SUBGROUP"]))
    pd.DataFrame(fam_tab).to_csv(os.path.join(OUTD["tables"], "metrics_by_family.csv"), index=False)
    log("\n" + agg.to_string(index=False))

    lead = CFG["LEAD"]
    comps = [CFG["HYBRID"], "PhysiPower-GNN@graph", "NNLS+XGB@rtl", "PhysXGB@rtl", "PhysLibXGB@rtl+seq", "XGB@rtl", "XGB@base", "RF@base", "LR@base", "KNN@base", "SVM@base",
             "NNLS-energy", "LogLinear@counts", "PriorOnly", "Naive@gates", "XGB@post"]
    st = paired_stats(preds[~preds.model.str.contains(r"\[")], lead, comps)
    st.to_csv(os.path.join(OUTD["tables"], "paired_tests.csv"), index=False)
    log("\n" + st.to_string(index=False))

    conf = pd.concat([conformal_lofo(bench, a, s) for s in CFG["SEEDS"]], ignore_index=True)
    conf.to_csv(os.path.join(OUTD["predictions"], "conformal_intervals.csv"), index=False)
    CC = ["abs_cov", "abs_width", "mond_cov", "mond_width", "mondseq_cov", "mondseq_width", "cqr_cov", "cqr_width", "norm_cov", "norm_width",
          "up_cov", "up_factor", "upn_cov", "upn_factor", "margin30_cov", "margin50_cov"]
    cov = conf.groupby("family").agg(**{c: (c, "mean" if "cov" in c else "median") for c in CC}, n=("abs_cov", "size"),
                                     n_circuits=("key", "nunique")).reset_index()
    cov.loc[len(cov)] = ["ALL"] + [conf[c].mean() if "cov" in c else conf[c].median() for c in CC] + [len(conf), conf.key.nunique()]
    cov.to_csv(os.path.join(OUTD["tables"], "conformal_coverage.csv"), index=False)
    gb = guardband_comparison(conf)                                                     # N3
    gb.to_csv(os.path.join(OUTD["tables"], "guardband_comparison.csv"), index=False)
    attr = residual_attribution(bench, a)                                               # N10
    attr.to_csv(os.path.join(OUTD["tables"], "residual_attribution.csv"), index=False)

    xn = pd.concat([cross_node(dfs, a, s) for s in CFG["SEEDS"]], ignore_index=True) if "sky130hd" in dfs else pd.DataFrame()
    if len(xn):
        xn.to_csv(os.path.join(OUTD["predictions"], "cross_node_predictions.csv"), index=False)
        xt = pd.DataFrame([dict(prior=pr, variant=v, setting=s, **metrics(g.y, g.pred)) for (pr, v, s), g in xn.groupby(["prior", "variant", "setting"])])
        xt.to_csv(os.path.join(OUTD["tables"], "cross_node_summary.csv"), index=False)

    ff = bench.assign(ff_share_label=bench[f"P_seq_{a}"] / bench[f"P_total_{a}"], ff_share_prior=bench[f"P_phys_ff_{a}"] / bench[f"P_phys_{a}"])
    ff.groupby("family")[["ff_share_label", "ff_share_prior"]].median().to_csv(os.path.join(OUTD["tables"], "flipflop_share_by_family.csv"))

    import timeit
    est, grid = tabular_models(11)["XGB"]
    Xr = Xof(bench, "rtl")
    m = est.set_params(max_depth=2).fit(Xr, np.log10(bench[f"P_total_{a}"]) - np.log10(bench[f"P_physlib_{a}"]))
    t_pred = timeit.timeit(lambda: m.predict(Xr), number=20) / 20 / len(bench)
    rt = audit[(audit.status == "ok") & (audit.lib == P0)][["key", "n_pre_cells", "t_pre", "t_map", "t_sta"]].copy()
    rt["t_predict_s"] = t_pred
    rt["speedup_vs_map_plus_sta"] = (rt.t_map + rt.t_sta) / t_pred
    rt["t_predict_gnn_s"] = float(np.median(GNN_TIMES)) if GNN_TIMES else float("nan")
    rt["gnn_over_lead_time"] = rt.t_predict_gnn_s / t_pred
    rt.to_csv(os.path.join(OUTD["tables"], "runtime.csv"), index=False)

    riscv_tab = pd.DataFrame()
    if MODE == "FULL" and (dfs[P0].family == "riscv").any():
        R = dfs[P0][dfs[P0].family == "riscv"]
        rows = []
        for s in CFG["SEEDS"]:
            y = np.log10(bench[f"P_total_{a}"].values)
            for name, pr_col, fs in ((CFG["LEAD"], f"P_physlib_{a}", "rtl"), ("PhysXGB@rtl", f"P_phys_{a}", "rtl"), ("XGB@base", None, "base"), ("XGB@rtl", None, "rtl")):
                est, grid = tabular_models(s)["XGB"]
                if pr_col:
                    mm = fit_tuned(est, grid, Xof(bench, fs), y - np.log10(bench[pr_col].values), bench.family.values)
                    p = np.log10(R[pr_col].values) + mm.predict(Xof(R, fs))
                else:
                    mm = fit_tuned(est, grid, Xof(bench, fs), y, bench.family.values)
                    p = mm.predict(Xof(R, fs))
                for key, yy, pp in zip(R.key, np.log10(R[f"P_total_{a}"].values), p):
                    rows.append(dict(key=key, model=name, seed=s, y=yy, pred=pp, APE=float(ape(yy, pp))))
        riscv_tab = pd.DataFrame(rows)
        riscv_tab.to_csv(os.path.join(OUTD["tables"], "riscv_heldout.csv"), index=False)

    # ---------------- decision
    M = agg.set_index("model").MALE                    # v1.3 primary error: mean |log10 error|
    MP = agg.set_index("model").MAPE_mean               # secondary
    MD = agg.set_index("model").MdAPE
    base_cands = [x for x in ["XGB@base", "XGB@rtl", "RF@base", "RF@rtl", "LR@base", "KNN@base", "SVM@base", "NNLS-energy", "NNLS+XGB@rtl", "LogLinear@counts"] if x in M]
    best_base = min(base_cands, key=lambda x: M[x])
    gain = (M[best_base] - M[lead]) / M[best_base]
    HY = CFG["HYBRID"]
    sth = paired_stats(preds[~preds.model.str.contains(r"\[")], HY, base_cands + [lead, "PhysiPower-GNN@graph"])
    sth.to_csv(os.path.join(OUTD["tables"], "paired_tests_hybrid.csv"), index=False)
    hb = sth[sth.comparator == best_base]; hl = sth[sth.comparator == lead]; hg = sth[sth.comparator == "PhysiPower-GNN@graph"]
    hy_ok = bool(len(hb) and hb.p_holm.iloc[0] < 0.05 and M[HY] < M[best_base])
    row_best = st[st.comparator == best_base]
    p_best = float(row_best.p_holm.iloc[0]) if len(row_best) else float("nan")
    # v1.3 (stricter than v1.2): N2 compares against the STRONGER of the two no-library additive models
    n2_comp = min([x for x in ("NNLS-energy", "NNLS+XGB@rtl") if x in M], key=lambda x: M[x])
    nnls_row = st[st.comparator == n2_comp]
    lib_matters = bool(len(nnls_row) and nnls_row.MALE_comp.iloc[0] > nnls_row.MALE_ref.iloc[0] and nnls_row.p_holm.iloc[0] < 0.05)
    cov_all = cov[cov.family == "ALL"].iloc[0]
    best_width = min(cov_all.abs_width, cov_all.mond_width, cov_all.cqr_width)
    logic_lead = M.get(lead + "[logic]", np.nan); logic_base = M.get(best_base + "[logic]", np.nan)
    rnd = per[per.model.str.contains(r"\[random\]")].groupby("model").MAPE.mean()
    h4 = float(min(MP[x] for x in MP.index if x.endswith("@base")) / rnd.min())   # MAPE on both sides (v1.2 definition) if len(rnd) else float("nan")
    # ---- Design v3 gates (section 5)
    G = gb.set_index("rule")
    upc = G.loc["conformal upper (constant)"]
    upn = G.loc["conformal upper (normalised, N4)"]
    need_c = G.loc["fixed margin needed for equal coverage to " + ("conformal upper (normalised, N4)" if G.loc["conformal upper (normalised, N4)"].coverage >= 0.90 else "conformal upper (constant)") + " (oracle)"]
    ok_up = [r for r in (upc, upn) if r.coverage >= 0.90]
    best_up = min(ok_up, key=lambda r: r.mean_factor) if ok_up else max((upc, upn), key=lambda r: r.coverage)
    # N3 gate (revised 7 Dec 2026 after the v1.2 code check: an equal-coverage fixed margin chosen on the test circuits is
    # an oracle lower bound that a calibrated rule cannot beat by construction). Gate = the calibrated bound reaches >= 0.90
    # coverage on unseen families AND the customary +30% / +50% guard bands fall short of 0.90. The oracle margin is reported.
    gb_ok = bool(best_up.coverage >= 0.90 and max(G.loc["fixed +30%"].coverage, G.loc["fixed +50%"].coverage) < 0.90)
    fam_cov = cov[(cov.family != "ALL") & (cov.n_circuits >= 8)]
    # usable intervals only: median two-sided width <= 5x (a wider interval is not useful for early power budgeting)
    allrow = cov[cov.family == "ALL"].iloc[0]
    usable = [v for v in ["abs", "mond", "mondseq", "cqr", "norm"] if allrow[f"{v}_width"] <= 5.0] or ["abs"]
    best_iv = max(usable, key=lambda v: ((fam_cov[f"{v}_cov"].min() if len(fam_cov) else 0), -allrow[f"{v}_width"]))
    famcov_ok = bool(len(fam_cov) and fam_cov[f"{best_iv}_cov"].min() >= 0.85 and allrow[f"{best_iv}_width"] <= 5.0)
    seq_rows = bench.sequential == 1
    seqm = {mm: float((g.y - g.pred).abs().mean()) for mm, g in preds[preds.key.isin(bench.key[seq_rows]) & preds.model.isin([lead, lead + "+seq"])].groupby("model")}
    combm = {mm: float((g.y - g.pred).abs().mean()) for mm, g in preds[preds.key.isin(bench.key[~seq_rows]) & preds.model.isin([lead, lead + "+seq"])].groupby("model")}
    seq_ok = bool(seqm.get(lead + "+seq", 9) < seqm.get(lead, 0) and combm.get(lead + "+seq", 9) <= 1.02 * combm.get(lead, 0))
    A = ash_tab.set_index("a_test")
    shift_ok = bool(all(A.lead_MAPE <= 1.25 * A.loc[a, "lead_MAPE"]))
    go = lib_matters and gb_ok and famcov_ok
    if MODE == "SMOKE":
        decision, light = "SMOKE-PASS (numbers not meaningful)", "🟡"
    elif MODE == "STANDARD":
        decision, light = ("LAUNCH-FULL GO (Design v3 gates met)", "🟢") if go else ("LAUNCH-FULL NO-GO - review needed", "🟡" if lib_matters else "🔴")
    else:
        decision, light = ("PAPER-READY CANDIDATE (pending results review)", "🟢") if go else ("REVIEW (pending results review)", "🟡")

    def L(ok, amber=False):
        return "🟢" if ok else ("🟡" if amber else "🔴")
    xs_all = pd.read_csv(os.path.join(OUTD["tables"], "cross_node_summary.csv")) if len(xn) else pd.DataFrame()
    xsl = xs_all[(xs_all.prior == "P_physlib")] if len(xs_all) else xs_all
    xget = lambda st_, v: float(xsl[(xsl.setting == st_) & (xsl.variant == v)].MALE.iloc[0]) if len(xsl[(xsl.setting == st_) & (xsl.variant == v)]) else float("nan")
    gnn_ratio = float(rt.gnn_over_lead_time.iloc[0]) if len(rt) else float("nan")
    lines = [f"# P27 RESULTS_AUDIT - MODE {MODE} - pipeline {CFG['MODEL_VERSION']} (Design {CFG['DESIGN']}) - {datetime.datetime.now():%Y-%m-%d %H:%M}", "",
             f"Fast model: {lead}; accuracy model: {HY} (equal-weight log mean of {lead} and PhysiPower-GNN). n = {len(bench)} circuits ({CFG['PRIMARY_LIB']}, activity {a}) after label QC, {len(CFG['SEEDS'])} seeds, leave-one-family-out.",
             "Errors: MALE = mean |log10 error| (primary; 0.10 = typical factor 1.26), MdAPE, MAPE (secondary). Tests: Wilcoxon signed-rank on per-circuit |log10 error|, Holm.", "",
             "| Design v3 item | Light | Why (one line) |", "|---|---|---|",
             f"| N2 Does the library prior matter (vs learned per-gate energy + same residual, cross-fitted)? [GATE] | {L(lib_matters, bool(len(nnls_row) and nnls_row.MALE_comp.iloc[0] > nnls_row.MALE_ref.iloc[0]))} | MALE {n2_comp} {M[n2_comp]:.3f} (stronger no-library model; NNLS-energy {M.get('NNLS-energy', float('nan')):.3f}, NNLS+XGB {M.get('NNLS+XGB@rtl', float('nan')):.3f}) vs {lead} {M[lead]:.3f}; Holm p {float(nnls_row.p_holm.iloc[0]) if len(nnls_row) else float('nan'):.3g} |",
             f"| N3 Calibrated guard band reaches >= 0.90 coverage on unseen families while customary +30% / +50% margins fall short? [GATE] | {L(gb_ok, best_up.coverage >= 0.90)} | best conformal upper bound: coverage {best_up.coverage:.2f}, mean factor {best_up.mean_factor:.2f}x; fixed +30% {G.loc['fixed +30%'].coverage:.2f}, +50% {G.loc['fixed +50%'].coverage:.2f}; oracle equal-coverage fixed margin {need_c.mean_factor:.2f}x (chosen on test circuits, lower bound) |",
             f"| N4 Every family with n >= 8 reaches interval coverage >= 0.85 with median width <= 5x? [GATE] | {L(famcov_ok, len(fam_cov) > 0 and fam_cov[f'{best_iv}_cov'].min() >= 0.75)} | best usable variant {best_iv}: lowest family coverage {fam_cov[f'{best_iv}_cov'].min() if len(fam_cov) else float('nan'):.2f}; ALL {cov[cov.family == 'ALL'][f'{best_iv}_cov'].iloc[0]:.2f}, median width {cov[cov.family == 'ALL'][f'{best_iv}_width'].iloc[0]:.2f}x |",
             f"| N5 Sequential-aware features help sequential circuits without hurting combinational ones? | {L(seq_ok, seqm.get(lead + '+seq', 9) < seqm.get(lead, 0))} | sequential MALE {seqm.get(lead, float('nan')):.3f} -> {seqm.get(lead + '+seq', float('nan')):.3f}; combinational {combm.get(lead, float('nan')):.3f} -> {combm.get(lead + '+seq', float('nan')):.3f} |",
             f"| N6 Robust to activity shift (train 10%, test 5% / 20%)? | {L(shift_ok, True)} | lead MAPE by test activity: " + ", ".join(f"{k}: {v:.3f}" for k, v in A.lead_MAPE.items()) + "; XGB@base (no activity input): " + ", ".join(f"{k}: {v:.3f}" for k, v in A.xgb_base_MAPE.items()) + " |",
             f"| N7 Prior-swap transfer 45 nm -> 130 nm (no library flag; MALE) | {L(len(xsl) > 0 and xget('0.0', 'swap') <= 1.2 * xget('in-node', 'swap'), len(xsl) > 0)} | liberty prior: zero-shot {xget('0.0', 'swap'):.3f}; 5% {xget('0.05', 'swap'):.3f} (recal {xget('0.05', 'swap+recal'):.3f}); 20% {xget('0.2', 'swap'):.3f} (recal {xget('0.2', 'swap+recal'):.3f}); in-node {xget('in-node', 'swap'):.3f} |",
             f"| H1 (informational) fast model vs best equally tuned baseline | {L(gain >= CFG['MIN_GAIN'] and p_best < 0.05, gain > 0)} | MALE {lead} {M[lead]:.3f} vs {best_base} {M[best_base]:.3f}; gain {gain:.1%}; Holm p {p_best:.3g} |",
             f"| H1b Accuracy model ({HY}) vs best baseline, fast model and GNN | {L(hy_ok, M[HY] < M[best_base])} | MALE {M[HY]:.3f} (MdAPE {MD[HY]:.3f}, MAPE {MP[HY]:.3f}) vs {best_base} {M[best_base]:.3f} (Holm p {float(hb.p_holm.iloc[0]) if len(hb) else float('nan'):.3g}), {lead} {M[lead]:.3f} (Holm p {float(hl.p_holm.iloc[0]) if len(hl) else float('nan'):.3g}), GNN {M.get('PhysiPower-GNN@graph', float('nan')):.3f} (Holm p {float(hg.p_holm.iloc[0]) if len(hg) else float('nan'):.3g}) |",
             f"| Label QC and flip-flop fix (v1.3) | 🟢 | QC-excluded: {', '.join(qc[qc.qc_excluded].key) or 'none'}; flip-flop mismatches: {int((audit.status == 'ff_mismatch').sum())}; sensitivity with excluded circuits kept: tables/sensitivity_all_circuits.csv |",
             f"| N1/H4 Random split overstates accuracy | {L(h4 > 1.2, h4 > 1.0)} | best LOFO / random MAPE ratio {h4:.2f} |",
             f"| Logic-only (combinational) power (limitation check, MALE) | {L(logic_lead < logic_base, False)} | {lead}[logic] {logic_lead:.3f} vs {best_base}[logic] {logic_base:.3f} |",
             f"| N11 Speed | 🟢 | lead prediction {t_pred:.2e} s/circuit; GNN {gnn_ratio:.0f}x slower than the lead; see runtime.csv |",
             f"| N9 Real-design held-out test (FULL only) | {L(len(riscv_tab) > 0, MODE != 'FULL')} | {'see tables/riscv_heldout.csv' if len(riscv_tab) else 'not run in ' + MODE} |",
             "", f"Overall: {light} {decision}", "",
             "## Plain-language summary",
             f"On circuit families never seen in training ({len(bench)} circuits), the fast liberty-prior model ({lead}) has mean |log10 error| {M[lead]:.3f} (MdAPE {MD[lead]:.3f}) and the accuracy model ({HY}) {M[HY]:.3f} (MdAPE {MD[HY]:.3f}). "
             f"Replacing the library prior with a learned per-gate energy {'makes it significantly worse' if lib_matters else 'does not make it significantly worse'}. "
             f"The best conformal upper bound covers {best_up.coverage:.0%} of circuits at a mean margin of {best_up.mean_factor:.2f}x; fixed +30% and +50% margins cover {G.loc['fixed +30%'].coverage:.0%} and {G.loc['fixed +50%'].coverage:.0%}.",
             "", "## GATE_CHANGELOG (v1.4, 7 Dec 2026)",
             "- v1.4 adds the IWLS 2005 OpenCores family (real RTL, 23 designs) and raises the size cap to 300000 gates (largest EPFL circuits). Gate definitions unchanged; N4 (every family with n >= 8) now also covers opencores. $scopeinfo bookkeeping cells no longer counted as gates (all families).",
             "", "## GATE_CHANGELOG (v1.3, 7 Dec 2026)",
             "- Gate definitions N2/N3/N4 unchanged. Primary error metric changed from MAPE to MALE and primary test from paired t-test on APE to Wilcoxon on |log10 error| (APE is heavy-tailed; v1.2 MAPE was driven by a few small or mislabelled circuits). MAPE/t-test kept in paired_tests.csv (p_holm_ttest_APE).",
             "- N2 made stricter: the comparator is the stronger of NNLS-energy and NNLS+XGB (residual now cross-fitted; v1.2 used in-sample NNLS residuals and only NNLS+XGB).",
             f"- Accuracy model {HY} added after the v1.2 post-run review (post hoc in v1.2; tested here on corrected labels; confirmatory test = FULL held-out RISC-V).",
             "- Labels: flip-flop fix (ISCAS'89 files without a dff definition) and pre-declared activity-blow-up QC; see tables/label_qc.csv.",
             "", "## Data accounting", acc.to_string(index=False), "", "## Model summary (leave-one-family-out unless marked)", agg.to_string(index=False),
             "", "## Paired tests vs fast model (primary p_holm = Wilcoxon on |log10 error|)", st.to_string(index=False), "", "## Paired tests vs accuracy model", sth.to_string(index=False), "", "## Intervals", cov.to_string(index=False),
             "", "## Guard bands (N3)", gb.to_string(index=False), "", "## Activity shift (N6)", ash_tab.to_string(index=False),
             "", "## Residual attribution, top features (N10)", attr[attr.scope == "ALL"].head(8).to_string(index=False),
             "", "Fidelity notes: OpenSTA labels without wire-load model or clock tree; vectorless input activity with propagation (runaway labels removed by the QC rule) (simulated vectors deferred: no VCD reader in the available OpenSTA build); open-library labels, no industry-tool check; OpenCores designs: asynchronous resets converted to synchronous form (async2sync), memories mapped to flip-flops, every clock port at the same 10 ns period."]
    open(os.path.join(CFG["OUT"], "RESULTS_AUDIT.md"), "w").write("\n".join(lines))
    micro_checkpoint("decision", "ON_OBJECTIVE", ["RESULTS_AUDIT.md"], decision)
    log_traceability_edge(pfile, os.path.join(OUTD["tables"], "paired_tests.csv"), "predictions->H1 slot")

    req = ["RESULTS_AUDIT.md", "tables/metrics_summary.csv", "tables/metrics_per_seed.csv", "tables/metrics_by_family.csv", "tables/paired_tests.csv",
           "tables/conformal_coverage.csv", "tables/flipflop_share_by_family.csv", "tables/runtime.csv", "data_audit/DATA_ACCOUNTING.csv",
           "tables/guardband_comparison.csv", "tables/activity_shift.csv", "tables/residual_attribution.csv", "tables/label_qc.csv",
           "tables/sensitivity_all_circuits.csv", "tables/paired_tests_hybrid.csv",
           "logs/micro_checkpoint_logs.txt", "logs/traceability_graph.json", "logs/gnn_curve.csv", "config/config.json"]
    if "sky130hd" in dfs:
        req.append("tables/cross_node_summary.csv")
    if MODE == "FULL":
        req.append("tables/riscv_heldout.csv")
    missing = [r for r in req if not os.path.exists(os.path.join(CFG["OUT"], r))]
    zp = os.path.join(CFG["OUT"], f"P27_{MODE}_results.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(CFG["OUT"]):
            for fn in files:
                if fn.endswith(".zip") or "_files" in root:
                    continue
                z.write(os.path.join(root, fn), os.path.relpath(os.path.join(root, fn), CFG["OUT"]))
    log(f"{light} {decision}")
    log(f"total time {(time.time() - t0) / 60:.1f} min")
    log("missing outputs: " + (", ".join(missing) if missing else "none"))


if __name__ == "__main__":
    main()
