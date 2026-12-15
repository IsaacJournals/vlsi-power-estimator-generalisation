# Early stopping on a held-out training family for PhysLibXGB@rtl+seq (the same tuning rule as the graph models).
# Run from the repository root: python src/xgb_early_stopping_check.py
import os, sys, importlib.util, numpy as np, pandas as pd
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # repository root
os.environ.setdefault("P27_V14", f"{B}/results/v1.4_standard"); os.environ.setdefault("P27_OUT", "/tmp/esout")
os.environ.setdefault("P27_WORK", "/tmp/eswork"); os.environ.setdefault("P27_SRC", "/tmp/essrc")
spec = importlib.util.spec_from_file_location("p15", f"{B}/src/P27_addon_v1.5.py"); p15 = importlib.util.module_from_spec(spec)
os.environ.setdefault("P27_PIPE", f"{B}/src/P27_pipeline_v1.4.py")
spec.loader.exec_module(p15); p27 = p15.p27
from xgboost import XGBRegressor
from scipy.stats import wilcoxon
a = "0.1"; df = p15.bench_of("nangate45"); fams = sorted(df.family.unique())
print(len(df), fams)
rows = []
for seed in (11, 22, 33):
    rng = np.random.default_rng(seed)
    for tf in fams:
        tr, te = df[df.family != tf], df[df.family == tf]
        y = np.log10(tr[f"P_total_{a}"].values); pr_tr = np.log10(tr[f"P_physlib_{a}"].values); pr_te = np.log10(te[f"P_physlib_{a}"].values)
        ref = p15.fit_predict("PhysLibXGB@rtl+seq", tr, te, a, seed)
        # held-out validation family drawn from the training families (different per seed)
        trf = sorted(tr.family.unique()); vf = trf[int(rng.integers(len(trf)))]
        fit, val = tr[tr.family != vf], tr[tr.family == vf]
        best = None
        for d in (2, 4):
            m = XGBRegressor(n_estimators=1000, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, max_depth=d, random_state=seed,
                             verbosity=0, early_stopping_rounds=30, eval_metric="mae")
            m.fit(p27.Xseq(fit, a), np.log10(fit[f"P_total_{a}"].values) - np.log10(fit[f"P_physlib_{a}"].values),
                  eval_set=[(p27.Xseq(val, a), np.log10(val[f"P_total_{a}"].values) - np.log10(val[f"P_physlib_{a}"].values))], verbose=False)
            sc = m.best_score
            if best is None or sc < best[0]: best = (sc, d, max(10, m.best_iteration + 1))
        _, d, nt = best
        m = XGBRegressor(n_estimators=nt, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, max_depth=d, random_state=seed, verbosity=0)
        m.fit(p27.Xseq(tr, a), y - pr_tr)
        es = pr_te + m.predict(p27.Xseq(te, a))
        yt = np.log10(te[f"P_total_{a}"].values)
        for k, yy, r, e in zip(te.key, yt, ref, es):
            rows.append(dict(seed=seed, family=tf, key=k, y=yy, ref=r, es=e, val_family=vf, depth=d, trees=nt))
R = pd.DataFrame(rows); R.to_csv(f"{B}/results/xgb_early_stopping/xgb_es_predictions.csv", index=False)
g = R.groupby("key").agg(y=("y", "first"), ref=("ref", "mean"), es=("es", "mean"), family=("family", "first"))
er, ee = (g.ref - g.y).abs(), (g.es - g.y).abs()
print("MALE ref %.3f  es %.3f" % (er.mean(), ee.mean()))
print("share es better %.2f  wilcoxon p %.3g" % ((ee < er).mean(), wilcoxon(er, ee).pvalue))
print("trees median %d range %d-%d" % (R.trees.median(), R.trees.min(), R.trees.max()), "depth", R.depth.value_counts().to_dict())
print(pd.DataFrame(dict(ref=er, es=ee, fam=g.family)).groupby("fam").mean().round(3))
