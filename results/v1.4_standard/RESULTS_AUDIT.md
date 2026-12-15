# P27 RESULTS_AUDIT - MODE STANDARD - pipeline 1.4 (Design v3.1) - 2026-12-10 16:16

Fast model: PhysLibXGB@rtl; accuracy model: PhysiPower-Hybrid (equal-weight log mean of PhysLibXGB@rtl and PhysiPower-GNN). n = 95 circuits (nangate45, activity 0.1) after label QC, 3 seeds, leave-one-family-out.
Errors: MALE = mean |log10 error| (primary; 0.10 = typical factor 1.26), MdAPE, MAPE (secondary). Tests: Wilcoxon signed-rank on per-circuit |log10 error|, Holm.

| Design v3 item | Light | Why (one line) |
|---|---|---|
| N2 Does the library prior matter (vs learned per-gate energy + same residual, cross-fitted)? [GATE] | 🔴 | MALE NNLS-energy 0.136 (stronger no-library model; NNLS-energy 0.136, NNLS+XGB 0.150) vs PhysLibXGB@rtl 0.157; Holm p 0.938 |
| N3 Calibrated guard band reaches >= 0.90 coverage on unseen families while customary +30% / +50% margins fall short? [GATE] | 🔴 | best conformal upper bound: coverage 0.88, mean factor 2.33x; fixed +30% 0.73, +50% 0.81; oracle equal-coverage fixed margin 1.69x (chosen on test circuits, lower bound) |
| N4 Every family with n >= 8 reaches interval coverage >= 0.85 with median width <= 5x? [GATE] | 🟡 | best usable variant abs: lowest family coverage 0.75; ALL 0.93, median width 6.21x |
| N5 Sequential-aware features help sequential circuits without hurting combinational ones? | 🟢 | sequential MALE 0.151 -> 0.115; combinational 0.172 -> 0.167 |
| N6 Robust to activity shift (train 10%, test 5% / 20%)? | 🟢 | lead MAPE by test activity: 0.05: 0.340, 0.1: 0.376, 0.2: 0.435; XGB@base (no activity input): 0.05: 0.900, 0.1: 0.710, 0.2: 0.630 |
| N7 Prior-swap transfer 45 nm -> 130 nm (no library flag; MALE) | 🟡 | liberty prior: zero-shot 0.328; 5% 0.323 (recal nan); 20% 0.304 (recal 0.242); in-node 0.257 |
| H1 (informational) fast model vs best equally tuned baseline | 🔴 | MALE PhysLibXGB@rtl 0.157 vs NNLS-energy 0.136; gain -15.7%; Holm p 0.938 |
| H1b Accuracy model (PhysiPower-Hybrid) vs best baseline, fast model and GNN | 🔴 | MALE 0.142 (MdAPE 0.244, MAPE 0.308) vs NNLS-energy 0.136 (Holm p 0.711), PhysLibXGB@rtl 0.157 (Holm p 0.449), GNN 0.152 (Holm p 0.578) |
| Label QC and flip-flop fix (v1.3) | 🟢 | QC-excluded: sky130hd__epfl_arith__sqrt, sky130hd__epfl_arith__log2, sky130hd__epfl_arith__sin, sky130hd__epfl_arith__multiplier, nangate45__opencores__vga_lcd, nangate45__epfl_arith__sqrt, sky130hd__epfl_ctrl__voter, nangate45__opencores__ethernet; flip-flop mismatches: 2; sensitivity with excluded circuits kept: tables/sensitivity_all_circuits.csv |
| N1/H4 Random split overstates accuracy | 🟢 | best LOFO / random MAPE ratio 1.61 |
| Logic-only (combinational) power (limitation check, MALE) | 🟢 | PhysLibXGB@rtl[logic] 0.188 vs NNLS-energy[logic] 0.254 |
| N11 Speed | 🟢 | lead prediction 2.60e-05 s/circuit; GNN 358x slower than the lead; see runtime.csv |
| N9 Real-design held-out test (FULL only) | 🟡 | not run in STANDARD |

Overall: 🔴 LAUNCH-FULL NO-GO - review needed

## Plain-language summary
On circuit families never seen in training (95 circuits), the fast liberty-prior model (PhysLibXGB@rtl) has mean |log10 error| 0.157 (MdAPE 0.307) and the accuracy model (PhysiPower-Hybrid) 0.142 (MdAPE 0.244). Replacing the library prior with a learned per-gate energy does not make it significantly worse. The best conformal upper bound covers 88% of circuits at a mean margin of 2.33x; fixed +30% and +50% margins cover 73% and 81%.

## GATE_CHANGELOG (v1.4, 7 Dec 2026)
- v1.4 adds the IWLS 2005 OpenCores family (real RTL, 23 designs) and raises the size cap to 300000 gates (largest EPFL circuits). Gate definitions unchanged; N4 (every family with n >= 8) now also covers opencores. $scopeinfo bookkeeping cells no longer counted as gates (all families).

## GATE_CHANGELOG (v1.3, 7 Dec 2026)
- Gate definitions N2/N3/N4 unchanged. Primary error metric changed from MAPE to MALE and primary test from paired t-test on APE to Wilcoxon on |log10 error| (APE is heavy-tailed; v1.2 MAPE was driven by a few small or mislabelled circuits). MAPE/t-test kept in paired_tests.csv (p_holm_ttest_APE).
- N2 made stricter: the comparator is the stronger of NNLS-energy and NNLS+XGB (residual now cross-fitted; v1.2 used in-sample NNLS residuals and only NNLS+XGB).
- Accuracy model PhysiPower-Hybrid added after the v1.2 post-run review (post hoc in v1.2; tested here on corrected labels; confirmatory test = FULL held-out RISC-V).
- Labels: flip-flop fix (ISCAS'89 files without a dff definition) and pre-declared activity-blow-up QC; see tables/label_qc.csv.

## Data accounting
      lib     family  listed  labelled_ok  deferred_size  failed  ff_mismatch  structural_duplicates_removed  qc_excluded  final_n
nangate45 epfl_arith      10            9              1       0            0                              0            1        8
nangate45  epfl_ctrl      10           10              0       0            0                              0            0       10
nangate45    iscas85      11           11              0       0            0                              0            0       11
nangate45    iscas89      28           27              0       0            1                              0            0       27
nangate45      itc99      21           19              0       2            0                              0            0       19
nangate45  opencores      23           22              0       1            0                              0            2       20
 sky130hd epfl_arith      10            9              1       0            0                              0            4        5
 sky130hd  epfl_ctrl      10           10              0       0            0                              0            1        9
 sky130hd    iscas85      11           11              0       0            0                              0            0       11
 sky130hd    iscas89      28           27              0       0            1                              0            0       27
 sky130hd      itc99      21           19              0       2            0                              0            0       19
 sky130hd  opencores      23           22              0       1            0                              0            0       22

## Model summary (leave-one-family-out unless marked)
                    model     MALE    MdAPE  MAPE_mean  MAPE_sd   R2_log  Spearman  n
       PhysLibXGB@rtl+seq 0.130462 0.251342   0.298483 0.007668 0.968378  0.981382 95
              PhysXGB@rtl 0.133841 0.269664   0.320244 0.007441 0.968469  0.980915 95
              NNLS-energy 0.135744 0.195998   0.281397 0.000000 0.956766  0.978727 95
        PhysiPower-Hybrid 0.142377 0.243881   0.308250 0.013232 0.961911  0.973886 95
                 XGB@post 0.144734 0.240818   0.371506 0.019694 0.947777  0.981729 95
                PriorOnly 0.148778 0.269160   0.435129 0.000000 0.953727  0.971959 95
             NNLS+XGB@rtl 0.149882 0.298799   0.386352 0.006197 0.956200  0.977553 95
     PhysiPower-GNN@graph 0.152177 0.302040   0.310280 0.022748 0.951777  0.970638 95
      LibPriorOnly[logic] 0.153388 0.283570   0.369497 0.000000 0.957938  0.973589 95
                  RF@post 0.155515 0.255217   0.453789 0.011791 0.944827  0.973190 95
         SVM@base[random] 0.156151 0.240111   0.443294 0.141457 0.927185  0.956749 19
           PhysLibXGB@rtl 0.157095 0.306771   0.375956 0.001556 0.951513  0.967416 95
          RF@base[random] 0.166627 0.261538   0.441549 0.223452 0.922177  0.955524 19
           RF@post[logic] 0.177390 0.370189   0.463378 0.006887 0.949406  0.967997 95
          XGB@post[logic] 0.177958 0.366559   0.405320 0.007937 0.947229  0.966185 95
PhysLibXGB@rtl+seq[logic] 0.182123 0.344417   0.448914 0.026403 0.945732  0.960147 95
    PhysLibXGB@rtl[logic] 0.188398 0.369329   0.470635 0.021359 0.941817  0.959932 95
         PriorOnly[logic] 0.200424 0.415740   0.505564 0.000000 0.936649  0.958416 95
       Naive@gates[logic] 0.211594 0.445524   0.514179 0.000000 0.920061  0.954790 95
       PhysXGB@rtl[logic] 0.224141 0.454437   0.545400 0.008182 0.916963  0.950675 95
             LibPriorOnly 0.230305 0.327019   0.792112 0.000000 0.891244  0.925080 95
         KNN@base[random] 0.239827 0.431016   0.679904 0.240070 0.858631  0.899213 19
                  XGB@rtl 0.242799 0.385289   0.517686 0.010840 0.853666  0.941894 95
          LR@base[random] 0.245566 0.381168   0.661923 0.151050 0.860208  0.914470 19
       NNLS-energy[logic] 0.253673 0.382408   0.446207 0.000000 0.868588  0.943403 95
                   RF@rtl 0.254796 0.357503   0.670708 0.004047 0.846409  0.917490 95
            RF@rtl[logic] 0.291732 0.561412   0.628397 0.007709 0.852483  0.924777 95
      NNLS+XGB@rtl[logic] 0.298746 0.519668   0.642463 0.010127 0.849904  0.919658 95
           XGB@rtl[logic] 0.308046 0.546110   0.605423 0.010063 0.818920  0.915822 95
  LogLinear@counts[logic] 0.317081 0.463717   0.514486 0.000000 0.725798  0.849029 95
              Naive@gates 0.322840 0.467218   0.954467 0.000000 0.804823  0.881343 95
         LogLinear@counts 0.346181 0.454865   0.619447 0.000000 0.685488  0.849526 95
                 SVM@base 0.358352 0.673623   0.827768 0.000000 0.757915  0.902270 95
                  LR@base 0.401735 0.684449   0.842854 0.000000 0.630776  0.808428 95
                 XGB@base 0.413679 0.636414   0.709574 0.021397 0.584879  0.813483 95
          XGB@base[logic] 0.445849 0.671831   0.787982 0.008227 0.566903  0.762917 95
                  RF@base 0.451206 0.658839   0.797877 0.007667 0.520628  0.766303 95
           LR@base[logic] 0.473385 0.712272   1.062248 0.000000 0.514992  0.716840 95
                 KNN@base 0.490030 0.777354   1.352632 0.000000 0.546958  0.738091 95
           RF@base[logic] 0.510527 0.776634   0.905533 0.007656 0.423139  0.700191 95
          KNN@base[logic] 0.535599 0.822063   1.080468 0.000000 0.503514  0.699086 95
          SVM@base[logic] 0.547537 0.802340   0.985875 0.000000 0.376189  0.694359 95

## Paired tests vs fast model (primary p_holm = Wilcoxon on |log10 error|)
     reference           comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share   p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref     ci_lo     ci_hi         t        p       d_z       p_holm  p_holm_ttest_APE
PhysLibXGB@rtl    PhysiPower-Hybrid          95  0.157095   0.142377          0.410526 1.121336e-01      0.375956       0.308250            -0.067706 -0.115158 -0.023772 -2.903658 0.004596 -0.297909 6.728016e-01          0.036771
PhysLibXGB@rtl PhysiPower-GNN@graph          95  0.157095   0.152177          0.484211 8.353351e-01      0.375956       0.310280            -0.065676 -0.141250  0.006505 -1.722667 0.088237 -0.176742 1.000000e+00          0.441186
PhysLibXGB@rtl         NNLS+XGB@rtl          95  0.157095   0.149882          0.484211 7.636733e-01      0.375956       0.386352             0.010395 -0.068861  0.091503  0.244504 0.807373  0.025086 1.000000e+00          1.000000
PhysLibXGB@rtl          PhysXGB@rtl          95  0.157095   0.133841          0.368421 1.682832e-02      0.375956       0.320244            -0.055713 -0.095816 -0.018784 -2.794642 0.006298 -0.286724 1.177982e-01          0.044087
PhysLibXGB@rtl   PhysLibXGB@rtl+seq          95  0.157095   0.130462          0.389474 5.622050e-03      0.375956       0.298483            -0.077473 -0.123998 -0.037323 -3.507431 0.000696 -0.359855 4.497640e-02          0.007654
PhysLibXGB@rtl              XGB@rtl          95  0.157095   0.242799          0.631579 7.016652e-04      0.375956       0.517686             0.141730  0.000496  0.336013  1.619066 0.108784  0.166113 6.314987e-03          0.441186
PhysLibXGB@rtl             XGB@base          95  0.157095   0.413679          0.757895 8.678561e-10      0.375956       0.709574             0.333618  0.175525  0.536347  3.706344 0.000355  0.380263 1.214999e-08          0.004263
PhysLibXGB@rtl              RF@base          95  0.157095   0.451206          0.757895 2.995229e-10      0.375956       0.797877             0.421920  0.222833  0.688607  3.321718 0.001275  0.340801 4.492843e-09          0.012753
PhysLibXGB@rtl              LR@base          95  0.157095   0.401735          0.694737 2.083660e-08      0.375956       0.842854             0.466897  0.288555  0.654416  4.872033 0.000004  0.499860 2.292026e-07          0.000067
PhysLibXGB@rtl             KNN@base          95  0.157095   0.490030          0.842105 1.107274e-13      0.375956       1.352632             0.976676  0.615636  1.422483  4.735864 0.000008  0.485889 1.771638e-12          0.000108
PhysLibXGB@rtl             SVM@base          95  0.157095   0.358352          0.768421 1.095243e-09      0.375956       0.827768             0.451812  0.267668  0.666760  4.357829 0.000034  0.447104 1.423816e-08          0.000436
PhysLibXGB@rtl          NNLS-energy          95  0.157095   0.135744          0.421053 1.926217e-01      0.375956       0.281397            -0.094560 -0.183652  0.004054 -1.984083 0.050163 -0.203563 9.380036e-01          0.300978
PhysLibXGB@rtl     LogLinear@counts          95  0.157095   0.346181          0.715789 8.408579e-07      0.375956       0.619447             0.243491  0.100390  0.401540  3.147693 0.002205  0.322946 8.408579e-06          0.019848
PhysLibXGB@rtl            PriorOnly          95  0.157095   0.148778          0.484211 4.737513e-01      0.375956       0.435129             0.059173 -0.034823  0.163949  1.168076 0.245730  0.119842 1.000000e+00          0.737190
PhysLibXGB@rtl          Naive@gates          95  0.157095   0.322840          0.757895 4.021729e-09      0.375956       0.954467             0.578510  0.372649  0.805925  5.134584 0.000002  0.526797 4.826075e-08          0.000024
PhysLibXGB@rtl             XGB@post          95  0.157095   0.144734          0.473684 1.876007e-01      0.375956       0.371506            -0.004450 -0.140007  0.199898 -0.050205 0.960066 -0.005151 9.380036e-01          1.000000

## Paired tests vs accuracy model
        reference           comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share   p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref     ci_lo    ci_hi         t            p       d_z       p_holm  p_holm_ttest_APE
PhysiPower-Hybrid             XGB@base          95  0.142377   0.413679          0.789474 2.428288e-11       0.30825       0.709574             0.401324  0.255530 0.582097  4.613333 1.250380e-05  0.473318 2.185459e-10      1.125342e-04
PhysiPower-Hybrid              XGB@rtl          95  0.142377   0.242799          0.673684 4.169283e-05       0.30825       0.517686             0.209436  0.073144 0.403478  2.408560 1.796581e-02  0.247113 2.084642e-04      8.982905e-02
PhysiPower-Hybrid              RF@base          95  0.142377   0.451206          0.778947 1.836482e-11       0.30825       0.797877             0.489626  0.297323 0.775365  3.916794 1.700209e-04  0.401855 2.020130e-10      1.190147e-03
PhysiPower-Hybrid               RF@rtl          95  0.142377   0.254796          0.610526 3.067209e-05       0.30825       0.670708             0.362458  0.121026 0.743179  2.178648 3.185852e-02  0.223525 1.840325e-04      1.274341e-01
PhysiPower-Hybrid              LR@base          95  0.142377   0.401735          0.726316 9.092996e-10       0.30825       0.842854             0.534603  0.365956 0.723824  5.912612 5.395432e-08  0.606621 7.274397e-09      6.474518e-07
PhysiPower-Hybrid             KNN@base          95  0.142377   0.490030          0.863158 1.950436e-14       0.30825       1.352632             1.044382  0.694037 1.480394  5.068434 2.002593e-06  0.520010 2.340523e-13      2.002593e-05
PhysiPower-Hybrid             SVM@base          95  0.142377   0.358352          0.768421 1.836482e-11       0.30825       0.827768             0.519518  0.343734 0.739771  5.253636 9.268031e-07  0.539012 2.020130e-10      1.019483e-05
PhysiPower-Hybrid          NNLS-energy          95  0.142377   0.135744          0.442105 3.891547e-01       0.30825       0.281397            -0.026853 -0.092924 0.049155 -0.771889 4.421166e-01 -0.079194 7.107092e-01      8.842332e-01
PhysiPower-Hybrid         NNLS+XGB@rtl          95  0.142377   0.149882          0.526316 3.553546e-01       0.30825       0.386352             0.078101  0.004298 0.156083  1.987599 4.976586e-02  0.203923 7.107092e-01      1.492976e-01
PhysiPower-Hybrid     LogLinear@counts          95  0.142377   0.346181          0.726316 3.190090e-08       0.30825       0.619447             0.311197  0.177427 0.467898  4.193718 6.208884e-05  0.430266 2.233063e-07      4.967107e-04
PhysiPower-Hybrid       PhysLibXGB@rtl          95  0.142377   0.157095          0.589474 1.121336e-01       0.30825       0.375956             0.067706  0.024480 0.113584  2.903658 4.596373e-03  0.297909 4.485344e-01      2.757824e-02
PhysiPower-Hybrid PhysiPower-GNN@graph          95  0.142377   0.152177          0.526316 1.926217e-01       0.30825       0.310280             0.002030 -0.032342 0.036426  0.114117 9.093884e-01  0.011708 5.778650e-01      9.093884e-01

## Intervals
    family  abs_cov  abs_width  mond_cov  mond_width  mondseq_cov  mondseq_width  cqr_cov  cqr_width  norm_cov  norm_width   up_cov  up_factor  upn_cov  upn_factor  margin30_cov  margin50_cov   n  n_circuits
epfl_arith 0.750000   4.162626  1.000000    8.913478     0.750000       4.402241 0.750000   4.875124  0.541667    1.867313 0.875000   1.872294 0.750000    1.280874      0.750000      0.750000  24           8
 epfl_ctrl 1.000000   7.398701  0.966667   12.951967     1.000000      30.559552 1.000000  10.288659  0.800000    5.330073 1.000000   1.997240 1.000000    1.789900      0.933333      1.000000  30          10
   iscas85 1.000000   7.875798  1.000000   11.307904     1.000000      11.752188 0.939394  12.260137  1.000000    8.370035 1.000000   1.957358 1.000000    1.945403      0.878788      1.000000  33          11
   iscas89 0.962963  11.533886  1.000000   16.486118     0.962963      11.994979 0.962963   7.172630  1.000000   11.512657 0.962963   3.396157 1.000000    3.300797      0.962963      0.962963  81          27
     itc99 1.000000   6.061652  1.000000    8.335454     1.000000       8.602636 1.000000   8.678647  1.000000    6.391418 1.000000   2.252415 1.000000    2.196630      0.491228      0.701754  57          19
 opencores 0.816667   4.842239  0.916667    7.551609     0.783333       4.823559 0.850000   5.155120  0.783333    4.307156 0.550000   1.509049 0.516667    1.479707      0.450000      0.550000  60          20
       ALL 0.929825   6.212401  0.978947    9.587220     0.922807      10.616748 0.929825   7.380695  0.894737    6.189233 0.884211   2.124742 0.877193    1.944629      0.729825      0.814035 285          95

## Guard bands (N3)
                                                                               rule  coverage  mean_factor  median_factor
                                                         conformal upper (constant)  0.884211     2.329702       2.124742
                           fixed margin = conformal upper (constant) median (2.12x)  0.936842     2.124742       2.124742
      fixed margin needed for equal coverage to conformal upper (constant) (oracle)  0.887719     1.687567       1.687567
                                                   conformal upper (normalised, N4)  0.877193     2.330084       1.944629
                     fixed margin = conformal upper (normalised, N4) median (1.94x)  0.919298     1.944629       1.944629
fixed margin needed for equal coverage to conformal upper (normalised, N4) (oracle)  0.880702     1.673918       1.673918
                                                                         fixed +30%  0.729825     1.300000       1.300000
                                                                         fixed +50%  0.814035     1.500000       1.500000

## Activity shift (N6)
a_train a_test  lead_MAPE  xgb_base_MAPE   n
    0.1   0.05   0.340098       0.900468 285
    0.1    0.1   0.375956       0.709574 285
    0.1    0.2   0.434860       0.630314 285

## Residual attribution, top features (N10)
scope                       feature  mean_abs_contrib  mean_contrib
  ALL (residual log10 mean, |mean|)          0.213301     -0.143587
  ALL                           DFF          0.146169     -0.003795
  ALL                   fanout_mean          0.037871      0.003746
  ALL                    fanout_max          0.031062      0.001035
  ALL                           INV          0.019603      0.001730
  ALL                           OUT          0.018778     -0.001310
  ALL                       n_gates          0.018392      0.000467
  ALL                           AND          0.016585     -0.000959

Fidelity notes: OpenSTA labels without wire-load model or clock tree; vectorless input activity with propagation (runaway labels removed by the QC rule) (simulated vectors deferred: no VCD reader in the available OpenSTA build); open-library labels, no industry-tool check; OpenCores designs: asynchronous resets converted to synchronous form (async2sync), memories mapped to flip-flops, every clock port at the same 10 ns period.