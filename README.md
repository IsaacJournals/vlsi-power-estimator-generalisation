# Generalisation of machine learning power estimators for digital circuits

Code, labels and result tables for the paper

> E. Poovannan and R. Augustian Isaac, "Generalisation of Machine Learning Power Estimators for Digital Circuits on Unseen Designs and Real Processor Cores" (submitted to *Discover Computing*).

The study labels 95 open benchmark circuits (Nangate45) and 93 (sky130_fd_sc_hd) in six families with an open flow (Yosys + ABC mapping, OpenSTA vectorless power), trains pre-synthesis power estimators, and tests them under leave-one-family-out (LOFO) evaluation and on six real RISC-V cores that were never used for training, model selection or calibration (PicoRV32, SERV, DarkRISCV, FemtoRV32 quark, electron and gracilis). It also reports one-sided conformal upper bounds, workload and placement labels for two cores, and cross-node transfer.

## Repository layout

| Folder | Contents |
|---|---|
| `src/` | Pipeline scripts (Python). `SHA256SUMS` lists their checksums. |
| `notebooks/` | Google Colab notebooks that install the tools and run each script, in order 01 to 05. |
| `results/` | The saved outputs used in the paper: labels, features, predictions, tables, logs and an audit file per run. |

| Script | Run | What it does |
|---|---|---|
| `src/P27_pipeline_v1.4.py` | 01 STANDARD v1.4 | Labelling (both libraries, 5/10/20% activity), features, all benchmark models, LOFO evaluation, statistics, bounds |
| `src/P27_addon_v1.5.py` | 02 v1.5 | Six held-out RISC-V cores, split-conformal upper bounds, PhysLibXGB@rtl+seq and Ensemble-E |
| `src/P27_revision_v1.6.py` | 03 and 04 v1.6 | Liberty prior v2, operator-graph (SOG) baselines, tuned GNN-SAGE/GNN-GIN, core analysis, workload and placement labels (stage R11) |
| `src/P27_revision_v1.7.py` | 05 v1.7 | Density-weighted prior, register-file analysis, net-level activity check, bounds at several levels, cross-node transfer both ways, GNN ablation |
| `src/xgb_early_stopping_check.py` | local | Early stopping on a held-out training family for PhysLibXGB@rtl+seq (runs on the saved v1.4 features, a few minutes on a CPU) |

| Results folder | Produced by |
|---|---|
| `results/v1.4_standard/` | notebook 01 |
| `results/v1.5_heldout_cores/` | notebook 02 |
| `results/v1.6_analyses/` | notebook 03 |
| `results/v1.6b_workload_R11/` | notebook 04 |
| `results/v1.7_analyses/` | notebook 05 |
| `results/xgb_early_stopping/` | `src/xgb_early_stopping_check.py` |

Each run folder has a `RESULTS_AUDIT*.md` that lists its tables and checks. Large intermediate files (mapped netlists, simulation dumps, model checkpoints) are not included.

## Reproducing the results

1. Open the notebooks in Google Colab in the order 01 to 05. In the first code cell of each notebook set `BASE` to a folder on your Google Drive (the notebooks use `/content/drive/MyDrive/P27`).
2. Choose the runtime given at the top of each notebook (High-RAM; a T4 or L4 GPU for notebooks 03 and 05) and use **Run all**. Each notebook writes the scripts from `src/` to the Colab disk, installs the tools, and writes its outputs under `BASE/`.
3. Compare the new tables with the ones in `results/`.

The early-stopping check runs locally from the repository root:

```
pip install -r requirements.txt
python src/xgb_early_stopping_check.py
```

It reproduces `results/xgb_early_stopping/xgb_es_predictions.csv` exactly (MALE 0.129 without and 0.135 with early stopping; Wilcoxon p = 0.24).

## Tools and sources

- Synthesis and mapping: Yosys (YoWASP build) with ABC; power: OpenSTA 2.3.1; placement, clock tree and parasitics: OpenROAD; simulation: Icarus Verilog. The notebooks install these tools.
- OpenSTA 2.3's `set_power_activity -pins` applies only to input pins; flip-flop outputs are annotated with `sta::set_power_pin_activity` in the v1.7 workload labels.
- Benchmark sources and cell libraries are downloaded by the notebooks at pinned commits and are not redistributed here: ISCAS'85, ISCAS'89 and IWLS 2005 OpenCores from github.com/ispras/hdl-benchmarks (10c3fb51), EPFL from github.com/lsils/benchmarks (82d8cc69), ITC'99 from github.com/cad-polito-it/I99T (8a2c3b50), Nangate45 and sky130 from github.com/The-OpenROAD-Project/OpenROAD-flow-scripts (58710a4b), and the cores from github.com/YosysHQ/picorv32 (ef203c2b), github.com/olofk/serv (f200eb2e), github.com/darklife/darkriscv (09cd9363) and github.com/BrunoLevy/learn-fpga (f5ada24a).
- Seeds 11, 22 and 33 are used for the benchmark runs.

## Licence

Code and result tables: MIT licence (see `LICENSE`). Benchmark circuits, cell libraries and processor cores keep their own licences.

## Citation

Please cite the paper and the archived release: E. Poovannan and R. Augustian Isaac, *Generalisation of machine learning power estimators for digital circuits: code and result tables*, v1.0.0, Zenodo, https://doi.org/10.5281/zenodo.25224334 (all versions: https://doi.org/10.5281/zenodo.25224333).
