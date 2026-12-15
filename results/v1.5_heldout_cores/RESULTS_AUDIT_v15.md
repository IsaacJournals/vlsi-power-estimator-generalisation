# P27 RESULTS_AUDIT - ADD-ON v1.5 (on STANDARD v1.4) - 2026-12-14 04:47

Post hoc (stated): candidates PhysLibXGB@rtl+seq and Ensemble-E were chosen after the v1.4 results; the held-out real cores are their first test. Benchmark = the 95 v1.4 circuits (nangate45, activity 0.1, leave-one-family-out). Primary error MALE = mean |log10 error|.

| Item | Light | Why (one line) |
|---|---|---|
| C1 Ensemble-E on benchmark (LOFO) | 🟡 | MALE 0.124 vs NNLS-energy 0.136 (Holm p 0.586); vs XGB@base 0.414 |
| A1 Held-out cores nangate45 (n = 6) | 🟢 | best PhysLibXGB@rtl+seq MALE 0.140; Ensemble-E 0.154; +seq 0.140; NNLS-energy 0.173; XGB@base 0.391 |
| A1 Held-out cores sky130hd (n = 6) | 🟢 | best PhysLibXGB@rtl MALE 0.153; Ensemble-E 0.162; +seq 0.159; NNLS-energy 0.169; XGB@base 0.345 |
| B1 Guard band reaches >= 0.90 on unseen families with every family (n >= 8) >= 0.80 | 🟢 | PhysLibXGB@rtl+seq / mondsize_famw@0.90: coverage 0.94, mean factor 2.37x, worst family epfl_arith 0.83; fixed +30% 0.68, +50% 0.85 |
| B2 Same rule on held-out cores | 🟢 | nangate45 coverage 0.90 (mean factor 2.11x); sky130hd coverage 0.97 (mean factor 2.85x) |

## Benchmark LOFO summary (v1.4 predictions + Ensemble-E)
               model     MALE    MdAPE     MAPE   R2_log  Spearman  n
          Ensemble-E 0.123807 0.242537 0.266094 0.970577  0.985173 95
  PhysLibXGB@rtl+seq 0.130462 0.251342 0.298483 0.968378  0.981382 95
         PhysXGB@rtl 0.133841 0.269664 0.320244 0.968469  0.980915 95
         NNLS-energy 0.135744 0.195998 0.281397 0.956766  0.978727 95
   PhysiPower-Hybrid 0.142377 0.243881 0.308250 0.961911  0.973886 95
            XGB@post 0.144734 0.240818 0.371506 0.947777  0.981729 95
           PriorOnly 0.148778 0.269160 0.435129 0.953727  0.971959 95
        NNLS+XGB@rtl 0.149882 0.298799 0.386352 0.956200  0.977553 95
PhysiPower-GNN@graph 0.152177 0.302040 0.310280 0.951777  0.970638 95
             RF@post 0.155515 0.255217 0.453789 0.944827  0.973190 95
      PhysLibXGB@rtl 0.157095 0.306771 0.375956 0.951513  0.967416 95
        LibPriorOnly 0.230305 0.327019 0.792112 0.891244  0.925080 95
             XGB@rtl 0.242799 0.385289 0.517686 0.853666  0.941894 95
              RF@rtl 0.254796 0.357503 0.670708 0.846409  0.917490 95
         Naive@gates 0.322840 0.467218 0.954467 0.804823  0.881343 95
    LogLinear@counts 0.346181 0.454865 0.619447 0.685488  0.849526 95
            SVM@base 0.358352 0.673623 0.827768 0.757915  0.902270 95
             LR@base 0.401735 0.684449 0.842854 0.630776  0.808428 95
            XGB@base 0.413679 0.636414 0.709574 0.584879  0.813483 95
             RF@base 0.451206 0.658839 0.797877 0.520628  0.766303 95
            KNN@base 0.490030 0.777354 1.352632 0.546958  0.738091 95

## Paired tests (Wilcoxon on |log10 error|, Holm)
         reference           comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share   p_wilcoxon       p_holm
        Ensemble-E          NNLS-energy          95  0.123807   0.135744          0.526316 1.951689e-01 5.855066e-01
        Ensemble-E       PhysLibXGB@rtl          95  0.123807   0.157095          0.631579 2.496376e-02 1.497826e-01
        Ensemble-E   PhysLibXGB@rtl+seq          95  0.123807   0.130462          0.557895 2.638790e-01 5.855066e-01
        Ensemble-E    PhysiPower-Hybrid          95  0.123807   0.142377          0.600000 1.001032e-01 4.004126e-01
        Ensemble-E PhysiPower-GNN@graph          95  0.123807   0.152177          0.536842 3.373847e-02 1.686924e-01
        Ensemble-E             XGB@post          95  0.123807   0.144734          0.484211 5.827617e-01 5.855066e-01
        Ensemble-E              XGB@rtl          95  0.123807   0.242799          0.694737 7.328203e-06 5.129742e-05
        Ensemble-E             XGB@base          95  0.123807   0.413679          0.852632 4.077205e-13 4.077205e-12
        Ensemble-E              RF@base          95  0.123807   0.451206          0.842105 2.045783e-13 2.250361e-12
        Ensemble-E              LR@base          95  0.123807   0.401735          0.768421 1.386639e-11 1.109311e-10
        Ensemble-E             SVM@base          95  0.123807   0.358352          0.852632 4.938155e-13 4.444339e-12
        Ensemble-E             KNN@base          95  0.123807   0.490030          0.905263 4.800804e-15 5.760964e-14
PhysLibXGB@rtl+seq          NNLS-energy          95  0.130462   0.135744          0.463158 9.940768e-01 1.000000e+00
PhysLibXGB@rtl+seq       PhysLibXGB@rtl          95  0.130462   0.157095          0.610526 5.622050e-03 2.811025e-02
PhysLibXGB@rtl+seq    PhysiPower-Hybrid          95  0.130462   0.142377          0.557895 2.178231e-01 6.534693e-01
PhysLibXGB@rtl+seq PhysiPower-GNN@graph          95  0.130462   0.152177          0.557895 1.104666e-01 4.418663e-01
PhysLibXGB@rtl+seq             XGB@post          95  0.130462   0.144734          0.473684 7.693411e-01 1.000000e+00
PhysLibXGB@rtl+seq              XGB@rtl          95  0.130462   0.242799          0.673684 3.381169e-05 2.028701e-04
PhysLibXGB@rtl+seq             XGB@base          95  0.130462   0.413679          0.810526 1.616626e-11 1.293301e-10
PhysLibXGB@rtl+seq              RF@base          95  0.130462   0.451206          0.821053 1.457064e-12 1.457064e-11
PhysLibXGB@rtl+seq              LR@base          95  0.130462   0.401735          0.736842 1.223692e-10 8.565845e-10
PhysLibXGB@rtl+seq             SVM@base          95  0.130462   0.358352          0.831579 2.760028e-12 2.484025e-11
PhysLibXGB@rtl+seq             KNN@base          95  0.130462   0.490030          0.873684 7.249170e-15 7.974087e-14

## Guard bands (benchmark, LOFO)
             model               rule  coverage  mean_factor  median_factor  min_family_coverage_n8 worst_family  n_rows  n_circuits
    PhysLibXGB@rtl         const@0.80  0.845614     1.894808       1.607295                0.416667    opencores     285          95
    PhysLibXGB@rtl         const@0.85  0.870175     2.111297       1.862012                0.500000    opencores     285          95
    PhysLibXGB@rtl         const@0.90  0.884211     2.329702       2.124742                0.550000    opencores     285          95
    PhysLibXGB@rtl         const@0.95  0.982456     3.135099       2.988884                0.950000    opencores     285          95
    PhysLibXGB@rtl          famw@0.90  0.884211     2.212854       2.005007                0.550000    opencores     285          95
    PhysLibXGB@rtl         fixed+100%  0.926316     2.000000       2.000000                0.750000    opencores     285          95
    PhysLibXGB@rtl          fixed+30%  0.729825     1.300000       1.300000                0.450000    opencores     285          95
    PhysLibXGB@rtl          fixed+50%  0.814035     1.500000       1.500000                0.550000    opencores     285          95
    PhysLibXGB@rtl      mondsize@0.90  0.943860     3.007133       3.027233                0.733333    opencores     285          95
    PhysLibXGB@rtl mondsize_famw@0.90  0.915789     2.525986       2.787478                0.700000    opencores     285          95
PhysLibXGB@rtl+seq         const@0.80  0.856140     1.789145       1.539189                0.600000    opencores     285          95
PhysLibXGB@rtl+seq         const@0.85  0.884211     1.979792       1.717472                0.616667    opencores     285          95
PhysLibXGB@rtl+seq         const@0.90  0.940351     2.177430       1.884455                0.750000   epfl_arith     285          95
PhysLibXGB@rtl+seq         const@0.95  0.989474     2.853036       2.965432                0.875000   epfl_arith     285          95
PhysLibXGB@rtl+seq          famw@0.90  0.936842     2.111675       1.884455                0.750000   epfl_arith     285          95
PhysLibXGB@rtl+seq         fixed+100%  0.968421     2.000000       2.000000                0.875000   epfl_arith     285          95
PhysLibXGB@rtl+seq          fixed+30%  0.680702     1.300000       1.300000                0.350877        itc99     285          95
PhysLibXGB@rtl+seq          fixed+50%  0.845614     1.500000       1.500000                0.700000    opencores     285          95
PhysLibXGB@rtl+seq      mondsize@0.90  0.975439     2.693597       2.965432                0.875000   epfl_arith     285          95
PhysLibXGB@rtl+seq mondsize_famw@0.90  0.943860     2.373598       2.342944                0.833333   epfl_arith     285          95
        Ensemble-E         const@0.80  0.838596     1.635998       1.570149                0.625000   epfl_arith     285          95
        Ensemble-E         const@0.85  0.894737     1.727316       1.667024                0.708333   epfl_arith     285          95
        Ensemble-E         const@0.90  0.922807     1.805529       1.771793                0.750000   epfl_arith     285          95
        Ensemble-E         const@0.95  0.971930     2.214090       2.048075                0.750000   epfl_arith     285          95
        Ensemble-E          famw@0.90  0.922807     1.810319       1.814133                0.750000   epfl_arith     285          95
        Ensemble-E         fixed+100%  0.975439     2.000000       2.000000                0.833333   epfl_arith     285          95
        Ensemble-E          fixed+30%  0.642105     1.300000       1.300000                0.350000    opencores     285          95
        Ensemble-E          fixed+50%  0.821053     1.500000       1.500000                0.578947        itc99     285          95
        Ensemble-E      mondsize@0.90  0.968421     2.396710       2.035581                0.875000   epfl_arith     285          95
        Ensemble-E mondsize_famw@0.90  0.943860     2.191740       1.904868                0.708333   epfl_arith     285          95
       NNLS-energy         const@0.80  0.800000     1.776415       1.830488                0.500000   epfl_arith     285          95
       NNLS-energy         const@0.85  0.863158     1.962044       1.941314                0.684211        itc99     285          95
       NNLS-energy         const@0.90  0.926316     2.129224       2.086266                0.750000   epfl_arith     285          95
       NNLS-energy         const@0.95  0.978947     2.552781       2.434866                0.875000   epfl_arith     285          95
       NNLS-energy          famw@0.90  0.947368     2.120172       2.123750                0.750000   epfl_arith     285          95
       NNLS-energy         fixed+100%  0.863158     2.000000       2.000000                0.684211        itc99     285          95
       NNLS-energy          fixed+30%  0.673684     1.300000       1.300000                0.250000   epfl_arith     285          95
       NNLS-energy          fixed+50%  0.747368     1.500000       1.500000                0.375000   epfl_arith     285          95
       NNLS-energy      mondsize@0.90  0.978947     2.623454       2.133436                0.875000   epfl_arith     285          95
       NNLS-energy mondsize_famw@0.90  0.947368     2.424453       2.095717                0.850000    opencores     285          95

## Held-out cores - label audit
                                         key       lib        family               name status  n_pre_cells  n_ff  t_pre  t_map  t_sta  seconds msg
          nangate45__riscv_heldout__picorv32 nangate45 riscv_heldout           picorv32     ok         9664  1601    3.4    6.5    3.8     13.7    
           sky130hd__riscv_heldout__picorv32  sky130hd riscv_heldout           picorv32     ok         9664  1601    0.1    7.2    3.9     11.3    
              nangate45__riscv_heldout__serv nangate45 riscv_heldout               serv     ok         5218  1336   15.6    5.2    2.4     23.3    
               sky130hd__riscv_heldout__serv  sky130hd riscv_heldout               serv     ok         5218  1336    0.0    4.8    3.2      8.2    
         nangate45__riscv_heldout__darkriscv nangate45 riscv_heldout          darkriscv     ok         8475  1688    2.0   11.6    5.7     19.4    
          sky130hd__riscv_heldout__darkriscv  sky130hd riscv_heldout          darkriscv     ok         8475  1688    0.1    9.6    4.6     14.4    
   nangate45__riscv_heldout__femtorv32_quark nangate45 riscv_heldout    femtorv32_quark     ok         5741  1215    1.3    7.3    3.2     11.7    
    sky130hd__riscv_heldout__femtorv32_quark  sky130hd riscv_heldout    femtorv32_quark     ok         5741  1215    0.0    6.4    3.2      9.7    
nangate45__riscv_heldout__femtorv32_electron nangate45 riscv_heldout femtorv32_electron     ok        14737  1401    3.1    9.3    5.3     17.9    
 sky130hd__riscv_heldout__femtorv32_electron  sky130hd riscv_heldout femtorv32_electron     ok        14737  1401    0.1    8.2    5.3     13.7    
nangate45__riscv_heldout__femtorv32_gracilis nangate45 riscv_heldout femtorv32_gracilis     ok        16365  1509    3.7   11.8    6.0     21.7    
 sky130hd__riscv_heldout__femtorv32_gracilis  sky130hd riscv_heldout femtorv32_gracilis     ok        16365  1509    0.1   12.3    6.0     18.6    

## Held-out cores - metrics (mean over 5 seeds)
      lib activity              model     MAPE    MdAPE     MALE     R2_log  Spearman  n  worst_ratio  best_ratio
nangate45     0.05 PhysLibXGB@rtl+seq 0.185086 0.163600 0.094613   0.353103  0.828571  6     1.698357    0.947023
nangate45     0.05         Ensemble-E 0.186544 0.173804 0.098018   0.236448  0.942857  6     1.730759    1.006377
nangate45     0.05        NNLS-energy 0.216846 0.183820 0.114387   0.084040  0.942857  6     1.764215    1.048411
nangate45     0.05     PhysLibXGB@rtl 0.246253 0.194525 0.126822   0.119017  0.828571  6     1.667064    1.155001
nangate45     0.05            RF@base 0.299854 0.258664 0.172870  -1.071154  0.542857  6     2.248621    0.981291
nangate45     0.05           SVM@base 0.370630 0.418399 0.227496  -2.381222 -0.085714  6     3.093645    1.043009
nangate45     0.05            XGB@rtl 0.406852 0.488319 0.235475  -1.800216  0.771429  6     2.020730    1.276898
nangate45     0.05       LibPriorOnly 0.497506 0.510420 0.306703  -3.508335  0.714286  6     2.797216    1.467932
nangate45     0.05           XGB@base 0.503751 0.470806 0.323709  -4.490619  0.600000  6     3.676202    1.444164
nangate45     0.05           KNN@base 0.543041 0.575541 0.371894  -6.427891  0.405840  6     3.871964    1.361946
nangate45     0.05            LR@base 0.643781 0.711059 0.477727 -10.296354  0.485714  6     4.699100    1.704474
nangate45     0.05        Naive@gates 0.775890 0.780419 0.662503 -19.113693  0.714286  6     6.848223    3.001239
nangate45      0.1 PhysLibXGB@rtl+seq 0.250484 0.231667 0.140009  -0.035156  0.885714  6     2.121284    0.970649
nangate45      0.1         Ensemble-E 0.274232 0.255001 0.154394  -0.176243  0.885714  6     2.179855    1.049293
nangate45      0.1     PhysLibXGB@rtl 0.297535 0.237182 0.161248  -0.036546  0.828571  6     1.960326    1.198117
nangate45      0.1        NNLS-energy 0.306326 0.277341 0.173146  -0.344797  0.942857  6     2.241257    1.128872
nangate45      0.1            RF@base 0.403680 0.350581 0.250930  -1.738828  0.542857  6     3.042645    1.142272
nangate45      0.1            XGB@rtl 0.451528 0.525747 0.271764  -1.594392  0.828571  6     2.305813    1.361376
nangate45      0.1           SVM@base 0.448953 0.531650 0.299153  -2.946301 -0.085714  6     4.169527    1.159707
nangate45      0.1       LibPriorOnly 0.535643 0.550546 0.345739  -3.081535  0.714286  6     3.312911    1.493328
nangate45      0.1           XGB@base 0.561689 0.543084 0.391489  -4.745424  0.600000  6     4.762839    1.384567
nangate45      0.1           KNN@base 0.597512 0.646388 0.435138  -5.997636  0.405840  6     4.809805    1.423001
nangate45      0.1            LR@base 0.669860 0.734779 0.518064  -8.357410  0.485714  6     5.694208    1.723056
nangate45      0.1        Naive@gates 0.776548 0.786942 0.666794 -13.337818  0.714286  6     7.406927    2.916656
nangate45      0.2 PhysLibXGB@rtl+seq 0.295146 0.270367 0.171455  -0.128970  0.885714  6     2.450676    0.948485
nangate45      0.2     PhysLibXGB@rtl 0.335666 0.288314 0.191063  -0.156343  0.771429  6     2.267934    1.207541
nangate45      0.2         Ensemble-E 0.336951 0.322548 0.200371  -0.426492  0.885714  6     2.637744    1.078201
nangate45      0.2        NNLS-energy 0.391848 0.370871 0.237128  -0.793060  0.942857  6     2.842241    1.226436
nangate45      0.2           SVM@base 0.405311 0.485685 0.272077  -1.776068  0.028571  6     4.165328    0.936769
nangate45      0.2            XGB@rtl 0.488044 0.542383 0.303026  -1.421440  0.771429  6     2.566141    1.422827
nangate45      0.2            RF@base 0.498611 0.435901 0.330659  -2.283120  0.542857  6     3.805998    1.350116
nangate45      0.2       LibPriorOnly 0.579390 0.596217 0.394043  -3.052217  0.714286  6     3.983043    1.565703
nangate45      0.2           XGB@base 0.622018 0.611597 0.468766  -5.211141  0.485714  6     6.156749    1.482897
nangate45      0.2           KNN@base 0.644320 0.706301 0.499289  -5.933986  0.405840  6     6.304970    1.486541
nangate45      0.2            LR@base 0.693783 0.749903 0.559196  -7.315774  0.314286  6     6.817276    1.742448
nangate45      0.2        Naive@gates 0.777757 0.784239 0.673035 -10.150555  0.714286  6     8.008298    2.866645
 sky130hd     0.05     PhysLibXGB@rtl 0.221053 0.175382 0.117876   0.461529  0.942857  6     1.904295    0.973674
 sky130hd     0.05         Ensemble-E 0.207178 0.075868 0.120279   0.183866  0.771429  6     2.359328    0.922549
 sky130hd     0.05 PhysLibXGB@rtl+seq 0.216243 0.144445 0.121051   0.225915  0.657143  6     2.287662    0.867132
 sky130hd     0.05        NNLS-energy 0.205205 0.080326 0.122387   0.117270  0.942857  6     2.434358    0.978236
 sky130hd     0.05            RF@base 0.306560 0.204291 0.180098  -0.381587  0.657143  6     2.964116    0.852109
 sky130hd     0.05            XGB@rtl 0.323493 0.260123 0.185429  -0.175992  0.942857  6     2.558578    1.149445
 sky130hd     0.05           KNN@base 0.411737 0.408719 0.212470  -0.357221  0.347863  6     2.607329    0.628427
 sky130hd     0.05           SVM@base 0.546328 0.557992 0.238522  -0.765029 -0.600000  6     2.816320    0.512122
 sky130hd     0.05       LibPriorOnly 0.443955 0.426817 0.263417  -0.845739  0.942857  6     2.701639    1.436779
 sky130hd     0.05           XGB@base 0.487505 0.482524 0.307861  -1.647526  0.771429  6     3.302202    1.466885
 sky130hd     0.05            LR@base 0.530164 0.541807 0.382324  -3.705802  0.085714  6     5.150085    1.305326
 sky130hd     0.05        Naive@gates 0.799126 0.805755 0.702171 -10.885663  0.885714  6     6.186042    3.797257
 sky130hd      0.1     PhysLibXGB@rtl 0.257317 0.168181 0.152780   0.395259  1.000000  6     2.567229    0.980742
 sky130hd      0.1 PhysLibXGB@rtl+seq 0.282325 0.239422 0.159318   0.346709  1.000000  6     2.739350    0.762308
 sky130hd      0.1         Ensemble-E 0.263211 0.135122 0.161524   0.253720  1.000000  6     2.976867    0.890077
 sky130hd      0.1        NNLS-energy 0.260046 0.135933 0.169428   0.116502  0.942857  6     3.239711    0.973775
 sky130hd      0.1            XGB@rtl 0.387786 0.347765 0.237036  -0.034053  1.000000  6     3.072904    1.167822
 sky130hd      0.1            RF@base 0.387557 0.281432 0.254208  -0.504355  0.257143  6     4.446613    0.830435
 sky130hd      0.1           KNN@base 0.455208 0.475133 0.263295  -0.425233  0.115954  6     4.047431    0.571456
 sky130hd      0.1           SVM@base 0.633547 0.644312 0.293520  -0.575647 -0.771429  6     3.974641    0.433896
 sky130hd      0.1       LibPriorOnly 0.501283 0.472563 0.321732  -0.604584  0.942857  6     3.694974    1.462112
 sky130hd      0.1           XGB@base 0.506143 0.484292 0.344778  -1.040699  0.657143  6     4.599228    1.401435
 sky130hd      0.1            LR@base 0.540837 0.579753 0.436771  -2.785226 -0.085714  6     7.877235    1.225555
 sky130hd      0.1        Naive@gates 0.773242 0.775340 0.658985  -4.882714  0.942857  6     7.129242    3.022950
 sky130hd      0.2     PhysLibXGB@rtl 0.262596 0.117039 0.177407   0.349803  1.000000  6     3.469091    0.994604
 sky130hd      0.2         Ensemble-E 0.311756 0.176115 0.203494   0.270812  1.000000  6     3.754054    0.887361
 sky130hd      0.2 PhysLibXGB@rtl+seq 0.354516 0.311019 0.205640   0.355581  1.000000  6     3.409937    0.718650
 sky130hd      0.2        NNLS-energy 0.313393 0.217650 0.218244   0.128797  1.000000  6     4.147050    0.979124
 sky130hd      0.2            XGB@rtl 0.381409 0.351721 0.247781   0.166295  1.000000  6     3.586791    1.117300
 sky130hd      0.2            RF@base 0.440347 0.382603 0.318615  -0.536654  0.428571  6     6.332339    0.767266
 sky130hd      0.2           KNN@base 0.532944 0.523434 0.334896  -0.563020  0.085714  6     6.219769    0.512672
 sky130hd      0.2           SVM@base 0.713977 0.790883 0.361341  -0.748433 -0.828571  6     6.400031    0.385126
 sky130hd      0.2       LibPriorOnly 0.532291 0.490728 0.366048  -0.426511  0.942857  6     4.882502    1.441732
 sky130hd      0.2           XGB@base 0.507788 0.494852 0.387967  -0.942913  0.657143  6     7.012893    1.160259
 sky130hd      0.2            LR@base 0.537126 0.616679 0.486554  -2.312050 -0.085714  6    11.544426    1.037633
 sky130hd      0.2        Naive@gates 0.745882 0.739866 0.626957  -2.572226  0.942857  6     8.212728    2.483552

## Held-out cores - per core (activity 0.1)
model                                                   Ensemble-E  KNN@base  LR@base  LibPriorOnly  NNLS-energy  Naive@gates  PhysLibXGB@rtl  PhysLibXGB@rtl+seq  RF@base  SVM@base  XGB@base  XGB@rtl
lib       key                                                                                                                                                                                          
nangate45 nangate45__riscv_heldout__darkriscv                 1.88      3.07     4.18          3.31         1.99         7.41            1.84                1.78     3.04      2.29      4.76     2.21
          nangate45__riscv_heldout__femtorv32_electron        1.27      2.62     3.59          1.49         1.33         2.92            1.20                1.21     1.52      2.39      2.02     1.36
          nangate45__riscv_heldout__femtorv32_gracilis        2.18      4.81     5.69          2.50         2.24         4.84            1.96                2.12     2.78      4.17      3.60     2.31
          nangate45__riscv_heldout__femtorv32_quark           1.05      4.10     3.97          1.94         1.13         4.35            1.26                0.97     1.40      1.16      2.16     2.11
          nangate45__riscv_heldout__picorv32                  1.42      1.81     2.20          2.25         1.44         4.56            1.37                1.41     1.56      2.00      2.24     1.39
          nangate45__riscv_heldout__serv                      1.09      1.42     1.72          2.20         1.13         4.83            1.25                1.05     1.14      1.18      1.38     2.12
sky130hd  sky130hd__riscv_heldout__darkriscv                  1.17      0.95     2.06          2.01         1.30         4.74            1.19                1.05     1.56      0.90      2.68     1.41
          sky130hd__riscv_heldout__femtorv32_electron         2.13      2.65     5.99          2.64         2.28         5.20            2.03                1.99     2.89      2.49      3.00     2.40
          sky130hd__riscv_heldout__femtorv32_gracilis         2.98      4.05     7.88          3.69         3.24         7.13            2.57                2.74     4.45      3.97      4.60     3.07
          sky130hd__riscv_heldout__femtorv32_quark            0.89      1.49     2.82          1.65         1.04         4.03            1.08                0.76     0.83      0.59      1.54     1.30
          sky130hd__riscv_heldout__picorv32                   0.92      1.30     1.24          1.46         0.99         3.02            0.98                0.86     1.17      0.74      1.54     1.17
          sky130hd__riscv_heldout__serv                       0.97      0.57     1.23          1.79         0.97         4.20            1.23                0.97     0.84      0.43      1.40     1.69

## Held-out cores - guard bands (calibrated on benchmark only)
      lib              model               rule  coverage  mean_factor  n_rows
nangate45         Ensemble-E         const@0.80  0.666667     1.477105      30
nangate45         Ensemble-E         const@0.85  0.666667     1.609367      30
nangate45         Ensemble-E         const@0.90  0.666667     1.696241      30
nangate45         Ensemble-E         const@0.95  0.833333     1.997883      30
nangate45         Ensemble-E          famw@0.90  0.666667     1.696241      30
nangate45         Ensemble-E         fixed+100%  0.833333          NaN      30
nangate45         Ensemble-E          fixed+30%  0.500000          NaN      30
nangate45         Ensemble-E          fixed+50%  0.666667          NaN      30
nangate45         Ensemble-E      mondsize@0.90  0.866667     2.087016      30
nangate45         Ensemble-E mondsize_famw@0.90  0.866667     2.087016      30
nangate45        NNLS-energy         const@0.80  0.666667     1.758239      30
nangate45        NNLS-energy         const@0.85  0.833333     2.028411      30
nangate45        NNLS-energy         const@0.90  0.833333     2.081494      30
nangate45        NNLS-energy         const@0.95  1.000000     2.367253      30
nangate45        NNLS-energy          famw@0.90  0.833333     2.081494      30
nangate45        NNLS-energy         fixed+100%  0.833333          NaN      30
nangate45        NNLS-energy          fixed+30%  0.333333          NaN      30
nangate45        NNLS-energy          fixed+50%  0.666667          NaN      30
nangate45        NNLS-energy      mondsize@0.90  1.000000     2.850950      30
nangate45        NNLS-energy mondsize_famw@0.90  1.000000     2.850950      30
nangate45     PhysLibXGB@rtl         const@0.80  0.666667     1.496234      30
nangate45     PhysLibXGB@rtl         const@0.85  0.666667     1.640567      30
nangate45     PhysLibXGB@rtl         const@0.90  0.900000     1.940375      30
nangate45     PhysLibXGB@rtl         const@0.95  1.000000     2.725349      30
nangate45     PhysLibXGB@rtl          famw@0.90  0.733333     1.742143      30
nangate45     PhysLibXGB@rtl         fixed+100%  0.900000          NaN      30
nangate45     PhysLibXGB@rtl          fixed+30%  0.466667          NaN      30
nangate45     PhysLibXGB@rtl          fixed+50%  0.666667          NaN      30
nangate45     PhysLibXGB@rtl      mondsize@0.90  1.000000     2.614178      30
nangate45     PhysLibXGB@rtl mondsize_famw@0.90  1.000000     2.614178      30
nangate45 PhysLibXGB@rtl+seq         const@0.80  0.600000     1.437549      30
nangate45 PhysLibXGB@rtl+seq         const@0.85  0.666667     1.505610      30
nangate45 PhysLibXGB@rtl+seq         const@0.90  0.733333     1.707063      30
nangate45 PhysLibXGB@rtl+seq         const@0.95  0.933333     2.152572      30
nangate45 PhysLibXGB@rtl+seq          famw@0.90  0.733333     1.691913      30
nangate45 PhysLibXGB@rtl+seq         fixed+100%  0.866667          NaN      30
nangate45 PhysLibXGB@rtl+seq          fixed+30%  0.500000          NaN      30
nangate45 PhysLibXGB@rtl+seq          fixed+50%  0.666667          NaN      30
nangate45 PhysLibXGB@rtl+seq      mondsize@0.90  0.900000     2.107479      30
nangate45 PhysLibXGB@rtl+seq mondsize_famw@0.90  0.900000     2.107479      30
 sky130hd         Ensemble-E         const@0.80  0.666667     1.816097      30
 sky130hd         Ensemble-E         const@0.85  0.666667     1.914184      30
 sky130hd         Ensemble-E         const@0.90  0.833333     2.609407      30
 sky130hd         Ensemble-E         const@0.95  1.000000     4.175502      30
 sky130hd         Ensemble-E          famw@0.90  1.000000     3.203044      30
 sky130hd         Ensemble-E         fixed+100%  0.666667          NaN      30
 sky130hd         Ensemble-E          fixed+30%  0.666667          NaN      30
 sky130hd         Ensemble-E          fixed+50%  0.666667          NaN      30
 sky130hd         Ensemble-E      mondsize@0.90  1.000000     4.471885      30
 sky130hd         Ensemble-E mondsize_famw@0.90  1.000000     4.495183      30
 sky130hd        NNLS-energy         const@0.80  0.666667     2.114880      30
 sky130hd        NNLS-energy         const@0.85  0.833333     2.366858      30
 sky130hd        NNLS-energy         const@0.90  0.833333     3.004811      30
 sky130hd        NNLS-energy         const@0.95  1.000000     5.076317      30
 sky130hd        NNLS-energy          famw@0.90  1.000000     4.430820      30
 sky130hd        NNLS-energy         fixed+100%  0.666667          NaN      30
 sky130hd        NNLS-energy          fixed+30%  0.500000          NaN      30
 sky130hd        NNLS-energy          fixed+50%  0.666667          NaN      30
 sky130hd        NNLS-energy      mondsize@0.90  1.000000     6.326796      30
 sky130hd        NNLS-energy mondsize_famw@0.90  1.000000     7.113083      30
 sky130hd     PhysLibXGB@rtl         const@0.80  0.866667     2.368879      30
 sky130hd     PhysLibXGB@rtl         const@0.85  0.933333     2.630406      30
 sky130hd     PhysLibXGB@rtl         const@0.90  1.000000     3.053358      30
 sky130hd     PhysLibXGB@rtl         const@0.95  1.000000     3.946267      30
 sky130hd     PhysLibXGB@rtl          famw@0.90  1.000000     3.169427      30
 sky130hd     PhysLibXGB@rtl         fixed+100%  0.766667          NaN      30
 sky130hd     PhysLibXGB@rtl          fixed+30%  0.600000          NaN      30
 sky130hd     PhysLibXGB@rtl          fixed+50%  0.666667          NaN      30
 sky130hd     PhysLibXGB@rtl      mondsize@0.90  1.000000     3.920291      30
 sky130hd     PhysLibXGB@rtl mondsize_famw@0.90  1.000000     3.416893      30
 sky130hd PhysLibXGB@rtl+seq         const@0.80  0.733333     1.916866      30
 sky130hd PhysLibXGB@rtl+seq         const@0.85  0.766667     2.117675      30
 sky130hd PhysLibXGB@rtl+seq         const@0.90  0.833333     2.512222      30
 sky130hd PhysLibXGB@rtl+seq         const@0.95  1.000000     3.738847      30
 sky130hd PhysLibXGB@rtl+seq          famw@0.90  0.933333     2.771684      30
 sky130hd PhysLibXGB@rtl+seq         fixed+100%  0.766667          NaN      30
 sky130hd PhysLibXGB@rtl+seq          fixed+30%  0.666667          NaN      30
 sky130hd PhysLibXGB@rtl+seq          fixed+50%  0.666667          NaN      30
 sky130hd PhysLibXGB@rtl+seq      mondsize@0.90  1.000000     3.651790      30
 sky130hd PhysLibXGB@rtl+seq mondsize_famw@0.90  0.966667     2.847475      30

## GATE_CHANGELOG (v1.5 add-on, 12 Dec 2026)
- Post hoc after v1.4: candidates PhysLibXGB@rtl+seq and Ensemble-E (equal weights, no tuning); guard-band rules family-balanced and Mondrian-size added; levels 0.80-0.95 reported as a curve. The held-out cores are the confirmatory test.
- v1.4 gates N2/N3/N4 and their results are unchanged and remain reported.

Fidelity notes: as v1.4 (open-tool labels, vectorless activity, no wire-load model or clock tree). Cores: memories (register files) mapped to flip-flops; asynchronous resets converted (async2sync).