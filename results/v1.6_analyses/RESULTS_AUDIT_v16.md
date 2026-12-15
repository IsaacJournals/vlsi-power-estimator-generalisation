# P27 REVISION v1.6 - 2026-12-14 08:43

| Stage | Status |
|---|---|
| R31 | ok (3.4 min) |
| R12 | ok (1.5 min) |
| R22 | ok (0.9 min) |
| R13 | ok (1.2 min) |
| R11 | FAILED: AssertionError:  |
| R21 | ok (20.6 min) |

## guardband_summary_v16_traincuts.csv
             model               rule  coverage  mean_factor  median_factor  min_family_coverage_n8 worst_family  n_rows  n_circuits
    PhysLibXGB@rtl         const@0.80    0.8456       1.8948         1.6073                  0.4167    opencores     285          95
    PhysLibXGB@rtl         const@0.85    0.8702       2.1113         1.8620                  0.5000    opencores     285          95
    PhysLibXGB@rtl         const@0.90    0.8842       2.3297         2.1247                  0.5500    opencores     285          95
    PhysLibXGB@rtl         const@0.95    0.9825       3.1351         2.9889                  0.9500    opencores     285          95
    PhysLibXGB@rtl          famw@0.90    0.8842       2.2129         2.0050                  0.5500    opencores     285          95
    PhysLibXGB@rtl         fixed+100%    0.9263       2.0000         2.0000                  0.7500    opencores     285          95
    PhysLibXGB@rtl          fixed+30%    0.7298       1.3000         1.3000                  0.4500    opencores     285          95
    PhysLibXGB@rtl          fixed+50%    0.8140       1.5000         1.5000                  0.5500    opencores     285          95
    PhysLibXGB@rtl      mondsize@0.90    0.9544       3.1366         3.0272                  0.8333    opencores     285          95
    PhysLibXGB@rtl mondsize_famw@0.90    0.8912       2.4040         2.1667                  0.5833    opencores     285          95
PhysLibXGB@rtl+seq         const@0.80    0.8561       1.7891         1.5392                  0.6000    opencores     285          95
PhysLibXGB@rtl+seq         const@0.85    0.8842       1.9798         1.7175                  0.6167    opencores     285          95
PhysLibXGB@rtl+seq         const@0.90    0.9404       2.1774         1.8845                  0.7500   epfl_arith     285          95
PhysLibXGB@rtl+seq         const@0.95    0.9895       2.8530         2.9654                  0.8750   epfl_arith     285          95
PhysLibXGB@rtl+seq          famw@0.90    0.9368       2.1117         1.8845                  0.7500   epfl_arith     285          95
PhysLibXGB@rtl+seq         fixed+100%    0.9684       2.0000         2.0000                  0.8750   epfl_arith     285          95
PhysLibXGB@rtl+seq          fixed+30%    0.6807       1.3000         1.3000                  0.3509        itc99     285          95
PhysLibXGB@rtl+seq          fixed+50%    0.8456       1.5000         1.5000                  0.7000    opencores     285          95
PhysLibXGB@rtl+seq      mondsize@0.90    0.9860       2.7974         3.0099                  0.8333   epfl_arith     285          95
PhysLibXGB@rtl+seq mondsize_famw@0.90    0.9228       2.2644         1.9869                  0.7500    opencores     285          95
        Ensemble-E         const@0.80    0.8386       1.6360         1.5701                  0.6250   epfl_arith     285          95
        Ensemble-E         const@0.85    0.8947       1.7273         1.6670                  0.7083   epfl_arith     285          95
        Ensemble-E         const@0.90    0.9228       1.8055         1.7718                  0.7500   epfl_arith     285          95
        Ensemble-E         const@0.95    0.9719       2.2141         2.0481                  0.7500   epfl_arith     285          95
        Ensemble-E          famw@0.90    0.9228       1.8103         1.8141                  0.7500   epfl_arith     285          95
        Ensemble-E         fixed+100%    0.9754       2.0000         2.0000                  0.8333   epfl_arith     285          95
        Ensemble-E          fixed+30%    0.6421       1.3000         1.3000                  0.3500    opencores     285          95
        Ensemble-E          fixed+50%    0.8211       1.5000         1.5000                  0.5789        itc99     285          95
        Ensemble-E      mondsize@0.90    0.9649       2.4761         2.0356                  0.7500   epfl_arith     285          95
        Ensemble-E mondsize_famw@0.90    0.9368       2.0675         2.0192                  0.7083   epfl_arith     285          95
       NNLS-energy         const@0.80    0.8000       1.7764         1.8305                  0.5000   epfl_arith     285          95
       NNLS-energy         const@0.85    0.8632       1.9620         1.9413                  0.6842        itc99     285          95
       NNLS-energy         const@0.90    0.9263       2.1292         2.0863                  0.7500   epfl_arith     285          95
       NNLS-energy         const@0.95    0.9789       2.5528         2.4349                  0.8750   epfl_arith     285          95
       NNLS-energy          famw@0.90    0.9474       2.1202         2.1237                  0.7500   epfl_arith     285          95
       NNLS-energy         fixed+100%    0.8632       2.0000         2.0000                  0.6842        itc99     285          95
       NNLS-energy          fixed+30%    0.6737       1.3000         1.3000                  0.2500   epfl_arith     285          95
       NNLS-energy          fixed+50%    0.7474       1.5000         1.5000                  0.3750   epfl_arith     285          95
       NNLS-energy      mondsize@0.90    0.9789       2.7487         2.3622                  0.8750   epfl_arith     285          95
       NNLS-energy mondsize_famw@0.90    0.9368       2.2419         2.2208                  0.8500    opencores     285          95

## prior2_lofo_summary.csv
               model   MALE  MdAPE   MAPE
 PhysLib2XGB@rtl+seq 0.1132 0.2236 0.2763
          Ensemble-E 0.1238 0.2425 0.2661
  PhysLibXGB@rtl+seq 0.1305 0.2513 0.2985
         PhysXGB@rtl 0.1338 0.2697 0.3202
         NNLS-energy 0.1357 0.1960 0.2814
   PhysiPower-Hybrid 0.1424 0.2439 0.3083
            XGB@post 0.1447 0.2408 0.3715
           PriorOnly 0.1488 0.2692 0.4351
        NNLS+XGB@rtl 0.1499 0.2988 0.3864
PhysiPower-GNN@graph 0.1522 0.3020 0.3103
             RF@post 0.1555 0.2552 0.4538
      PhysLibXGB@rtl 0.1571 0.3068 0.3760
     PhysLib2XGB@rtl 0.1611 0.3238 0.3916
       LibPrior2Only 0.1965 0.3972 0.4496
        LibPriorOnly 0.2303 0.3270 0.7921
             XGB@rtl 0.2428 0.3853 0.5177
              RF@rtl 0.2548 0.3575 0.6707
         Naive@gates 0.3228 0.4672 0.9545
    LogLinear@counts 0.3462 0.4549 0.6194
            SVM@base 0.3584 0.6736 0.8278
             LR@base 0.4017 0.6844 0.8429
            XGB@base 0.4137 0.6364 0.7096
             RF@base 0.4512 0.6588 0.7979
            KNN@base 0.4900 0.7774 1.3526

## prior2_paired.csv
      reference          comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share  p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref   ci_lo   ci_hi       t      p     d_z  p_holm  p_holm_ttest_APE
PhysLib2XGB@rtl      PhysLibXGB@rtl          95    0.1611     0.1571            0.4947      0.8878        0.3916         0.3760              -0.0156 -0.0950  0.0593 -0.3914 0.6964 -0.0402  0.8878            0.9175
PhysLib2XGB@rtl  PhysLibXGB@rtl+seq          95    0.1611     0.1305            0.4211      0.0319        0.3916         0.2985              -0.0931 -0.1586 -0.0352 -2.9379 0.0042 -0.3014  0.1277            0.0208
PhysLib2XGB@rtl PhysLib2XGB@rtl+seq          95    0.1611     0.1132            0.3158      0.0001        0.3916         0.2763              -0.1153 -0.1768 -0.0545 -3.7280 0.0003 -0.3825  0.0008            0.0020
PhysLib2XGB@rtl         NNLS-energy          95    0.1611     0.1357            0.4000      0.0341        0.3916         0.2814              -0.1102 -0.1944 -0.0204 -2.4837 0.0148 -0.2548  0.1277            0.0591
PhysLib2XGB@rtl       LibPrior2Only          95    0.1611     0.1965            0.6526      0.0022        0.3916         0.4496               0.0580 -0.0092  0.1183  1.8009 0.0749  0.1848  0.0130            0.2248
PhysLib2XGB@rtl        LibPriorOnly          95    0.1611     0.2303            0.5895      0.0095        0.3916         0.7921               0.4005  0.2083  0.6160  3.7654 0.0003  0.3863  0.0474            0.0020
PhysLib2XGB@rtl           PriorOnly          95    0.1611     0.1488            0.4421      0.3515        0.3916         0.4351               0.0436 -0.0652  0.1656  0.7439 0.4588  0.0763  0.7030            0.9175

## cores_prior2_metrics.csv
              model   MAPE  MdAPE   MALE  R2_log  Spearman  n
      LibPrior2Only 0.2408 0.1736 0.1234  0.2733    0.9429  6
    PhysLib2XGB@rtl 0.2743 0.2533 0.1561 -0.2601    0.9429  6
PhysLib2XGB@rtl+seq 0.2953 0.2854 0.1687 -0.3629    0.9429  6

## sog_lofo_summary.csv
               model   MALE  MdAPE   MAPE  Spearman
          Ensemble-E 0.1238 0.2425 0.2661    0.9852
  PhysLibXGB@rtl+seq 0.1305 0.2513 0.2985    0.9814
         PhysXGB@rtl 0.1338 0.2697 0.3202    0.9809
         NNLS-energy 0.1357 0.1960 0.2814    0.9787
   PhysiPower-Hybrid 0.1424 0.2439 0.3083    0.9739
            XGB@post 0.1447 0.2408 0.3715    0.9817
           PriorOnly 0.1488 0.2692 0.4351    0.9720
        NNLS+XGB@rtl 0.1499 0.2988 0.3864    0.9776
PhysiPower-GNN@graph 0.1522 0.3020 0.3103    0.9706
             RF@post 0.1555 0.2552 0.4538    0.9732
      PhysLibXGB@rtl 0.1571 0.3068 0.3760    0.9674
             SOG-XGB 0.1852 0.3268 0.4711    0.9619
         SOG+RTL-XGB 0.2046 0.3832 0.5074    0.9540
        LibPriorOnly 0.2303 0.3270 0.7921    0.9251
             XGB@rtl 0.2428 0.3853 0.5177    0.9419
              RF@rtl 0.2548 0.3575 0.6707    0.9175
         Naive@gates 0.3228 0.4672 0.9545    0.8813
    LogLinear@counts 0.3462 0.4549 0.6194    0.8495
            SVM@base 0.3584 0.6736 0.8278    0.9023
             LR@base 0.4017 0.6844 0.8429    0.8084
            XGB@base 0.4137 0.6364 0.7096    0.8135
             RF@base 0.4512 0.6588 0.7979    0.7663
            KNN@base 0.4900 0.7774 1.3526    0.7381

## sog_paired.csv
         reference  comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share  p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref   ci_lo  ci_hi       t      p     d_z  p_holm  p_holm_ttest_APE
PhysLibXGB@rtl+seq     SOG-XGB          95    0.1305     0.1852            0.6105      0.0012        0.2985         0.4711               0.1726  0.0516 0.3411  2.1901 0.0310  0.2247  0.0024            0.0620
PhysLibXGB@rtl+seq SOG+RTL-XGB          95    0.1305     0.2046            0.7263      0.0000        0.2985         0.5074               0.2089  0.0740 0.4063  2.3763 0.0195  0.2438  0.0000            0.0585
PhysLibXGB@rtl+seq NNLS-energy          95    0.1305     0.1357            0.4632      0.9941        0.2985         0.2814              -0.0171 -0.0915 0.0658 -0.4188 0.6763 -0.0430  0.9941            0.6763
PhysLibXGB@rtl+seq     XGB@rtl          95    0.1305     0.2428            0.6737      0.0000        0.2985         0.5177               0.2192  0.0891 0.4127  2.5638 0.0119  0.2630  0.0001            0.0478
PhysLibXGB@rtl+seq    XGB@base          95    0.1305     0.4137            0.8105      0.0000        0.2985         0.7096               0.4111  0.2662 0.5971  4.7672 0.0000  0.4891  0.0000            0.0000

## cores_sog_metrics.csv
      model   MAPE  MdAPE   MALE  R2_log  Spearman  n
SOG+RTL-XGB 0.4616 0.4913 0.2804 -1.7539    0.7714  6
    SOG-XGB 0.5419 0.5762 0.3517 -3.1931    0.7714  6

## cores_analysis.csv
      lib  kind                                          key        family  n_gates  n_ff  ff_frac  rf_ff  rf_ff_frac  ff_fanout_mean  label_seq_share  prior_ff_share_lib  prior_ff_share_char  label_over_physprior  label_over_libprior  seq_ratio_true_pred
nangate45  core           nangate45__riscv_heldout__picorv32 riscv_heldout     9664  1601   0.1657   1034      0.6458          4.3473           0.4502              0.3058               0.6214                1.6730               1.9910               1.4111
nangate45  core               nangate45__riscv_heldout__serv riscv_heldout     5218  1336   0.2560   1178      0.8817          2.7231           0.5654              0.4245               0.7268                1.3805               1.9500               1.0452
nangate45  core          nangate45__riscv_heldout__darkriscv riscv_heldout     8475  1688   0.1992   1034      0.6126          3.6771           0.3595              0.3316               0.6505                2.3802               2.9337               1.7822
nangate45  core    nangate45__riscv_heldout__femtorv32_quark riscv_heldout     5741  1215   0.2116   1024      0.8428          2.4955           0.5888              0.3453               0.6653                1.3691               1.7186               0.9706
nangate45  core nangate45__riscv_heldout__femtorv32_electron riscv_heldout    14737  1401   0.0951   1024      0.7309          3.4069           0.4199              0.1858               0.4882                1.4370               1.3224               1.2096
nangate45  core nangate45__riscv_heldout__femtorv32_gracilis riscv_heldout    16365  1509   0.0922   1024      0.6786          3.4321           0.2519              0.1826               0.4799                2.4030               2.2113               2.1213
nangate45 bench                    nangate45__iscas85__c1355       iscas85      920     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.2081               0.1277                  NaN
nangate45 bench                      nangate45__iscas85__c17       iscas85       12     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7031               0.4234                  NaN
nangate45 bench                    nangate45__iscas85__c1908       iscas85      739     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.3628               0.2237                  NaN
nangate45 bench                    nangate45__iscas85__c2670       iscas85     1040     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4882               0.3156                  NaN
nangate45 bench                    nangate45__iscas85__c3540       iscas85     1403     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7942               0.5220                  NaN
nangate45 bench                     nangate45__iscas85__c432       iscas85      282     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7032               0.4120                  NaN
nangate45 bench                     nangate45__iscas85__c499       iscas85      200     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7235               0.3292                  NaN
nangate45 bench                    nangate45__iscas85__c5315       iscas85     2413     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5923               0.3888                  NaN
nangate45 bench                    nangate45__iscas85__c6288       iscas85     4432     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4752               0.2880                  NaN
nangate45 bench                    nangate45__iscas85__c7552       iscas85     3294     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5188               0.3282                  NaN
nangate45 bench                     nangate45__iscas85__c880       iscas85      481     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5669               0.3650                  NaN
nangate45 bench                 nangate45__epfl_arith__adder    epfl_arith     2162     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.6589               0.3922                  NaN
nangate45 bench                   nangate45__epfl_arith__bar    epfl_arith     5263     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.0069               0.6384                  NaN
nangate45 bench                   nangate45__epfl_arith__div    epfl_arith   101603     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.2583               0.1595                  NaN
nangate45 bench                  nangate45__epfl_arith__log2    epfl_arith    54467     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.6979               0.4352                  NaN
nangate45 bench                   nangate45__epfl_arith__max    epfl_arith     5383     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.8336               1.1183                  NaN
nangate45 bench            nangate45__epfl_arith__multiplier    epfl_arith    50504     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4770               0.2914                  NaN
nangate45 bench                   nangate45__epfl_arith__sin    epfl_arith     8898     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7503               0.4714                  NaN
nangate45 bench                nangate45__epfl_arith__square    epfl_arith    35492     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5363               0.3257                  NaN
nangate45 bench                nangate45__epfl_ctrl__arbiter     epfl_ctrl    23233     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7083               0.4282                  NaN
nangate45 bench                  nangate45__epfl_ctrl__cavlc     epfl_ctrl     1279     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5242               0.3210                  NaN
nangate45 bench                   nangate45__epfl_ctrl__ctrl     epfl_ctrl      306     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.3562               0.2204                  NaN
nangate45 bench                    nangate45__epfl_ctrl__dec     epfl_ctrl      312     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7204               0.5093                  NaN
nangate45 bench                    nangate45__epfl_ctrl__i2c     epfl_ctrl     2176     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4358               0.2746                  NaN
nangate45 bench              nangate45__epfl_ctrl__int2float     epfl_ctrl      443     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4624               0.2881                  NaN
nangate45 bench               nangate45__epfl_ctrl__mem_ctrl     epfl_ctrl    82265     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.6207               0.3842                  NaN
nangate45 bench               nangate45__epfl_ctrl__priority     epfl_ctrl     1907     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4785               0.2896                  NaN
nangate45 bench                 nangate45__epfl_ctrl__router     epfl_ctrl      459     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.3577               0.2206                  NaN
nangate45 bench                  nangate45__epfl_ctrl__voter     epfl_ctrl    26718     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4043               0.2449                  NaN
nangate45 bench                    nangate45__iscas89__s1238       iscas89      756    18   0.0238      0      0.0000          1.6667           0.4071              0.0758               0.2330                0.7536               0.5928                  NaN
nangate45 bench                   nangate45__iscas89__s13207       iscas89     4092   484   0.1183      0      0.0000          3.3905           0.7978              0.3106               0.6255                0.8585               1.0308                  NaN
nangate45 bench                    nangate45__iscas89__s1423       iscas89      727    74   0.1018      0      0.0000          2.9730           0.7020              0.2771               0.5879                1.0895               1.2418                  NaN
nangate45 bench                    nangate45__iscas89__s1488       iscas89      709     6   0.0085      0      0.0000         29.1667           0.2158              0.0266               0.0863                1.1240               0.8386                  NaN
nangate45 bench                   nangate45__iscas89__s15850       iscas89     4815   464   0.0964      0      0.0000          3.1466           0.7370              0.2623               0.5663                0.9177               1.0279                  NaN
nangate45 bench                      nangate45__iscas89__s27       iscas89       17     3   0.1765      0      0.0000          1.0000           0.7810              0.4289               0.7464                1.1235               1.5613                  NaN
nangate45 bench                     nangate45__iscas89__s298       iscas89      168    14   0.0833      0      0.0000          4.5714           0.7351              0.2346               0.5318                0.9285               0.9904                  NaN
nangate45 bench                     nangate45__iscas89__s344       iscas89      163    15   0.0920      0      0.0000          2.1333           0.6871              0.2536               0.5560                1.0167               1.1215                  NaN
nangate45 bench                     nangate45__iscas89__s349       iscas89      169    15   0.0888      0      0.0000          2.2000           0.6800              0.2466               0.5475                1.0216               1.1126                  NaN
nangate45 bench                   nangate45__iscas89__s35932       iscas89    20995  1728   0.0823      0      0.0000          3.3646           0.7862              0.2345               0.5402                0.8457               0.8879                  NaN
nangate45 bench                     nangate45__iscas89__s382       iscas89      252    21   0.0833      0      0.0000          3.6667           0.7784              0.2389               0.5458                0.9408               0.9958                  NaN
nangate45 bench                   nangate45__iscas89__s38417       iscas89    15248  1463   0.0959      0      0.0000          2.8927           0.7016              0.2657               0.5784                0.9148               1.0160                  NaN
nangate45 bench                   nangate45__iscas89__s38584       iscas89    17980  1423   0.0791      0      0.0000          4.1096           0.6179              0.2232               0.5139                1.0513               1.1042                  NaN
nangate45 bench                     nangate45__iscas89__s386       iscas89      187     6   0.0321      0      0.0000          6.3333           0.5059              0.0961               0.2700                0.8480               0.7299                  NaN
nangate45 bench                     nangate45__iscas89__s400       iscas89      264    21   0.0795      0      0.0000          3.8095           0.7795              0.2294               0.5321                0.9219               0.9613                  NaN
nangate45 bench                     nangate45__iscas89__s420       iscas89      272    16   0.0588      0      0.0000          3.8750           0.6900              0.1769               0.4512                0.7367               0.6986                  NaN
nangate45 bench                     nangate45__iscas89__s444       iscas89      283    21   0.0742      0      0.0000          3.9048           0.7835              0.2165               0.5148                0.8873               0.9024                  NaN
nangate45 bench                     nangate45__iscas89__s510       iscas89      342     6   0.0175      0      0.0000         10.5000           0.3867              0.0578               0.1898                0.9739               0.7167                  NaN
nangate45 bench                     nangate45__iscas89__s526       iscas89      320    21   0.0656      0      0.0000          5.0952           0.7190              0.1910               0.4654                0.8683               0.8617                  NaN
nangate45 bench                    nangate45__iscas89__s5378       iscas89     2365   160   0.0677      0      0.0000          3.4250           0.7299              0.2025               0.4956                0.7918               0.7823                  NaN
nangate45 bench                     nangate45__iscas89__s641       iscas89      211    17   0.0806      0      0.0000          1.1176           0.6378              0.2253               0.5158                1.0473               1.1065                  NaN
nangate45 bench                     nangate45__iscas89__s713       iscas89      227    17   0.0749      0      0.0000          1.1176           0.6230              0.2115               0.4948                1.0372               1.0723                  NaN
nangate45 bench                     nangate45__iscas89__s820       iscas89      500     5   0.0100      0      0.0000         19.8000           0.3306              0.0328               0.1111                0.7712               0.5510                  NaN
nangate45 bench                     nangate45__iscas89__s832       iscas89      512     5   0.0098      0      0.0000         20.2000           0.3513              0.0320               0.1084                0.7728               0.5520                  NaN
nangate45 bench                     nangate45__iscas89__s838       iscas89      564    32   0.0567      0      0.0000          4.0625           0.7052              0.1713               0.4413                0.6897               0.6475                  NaN
nangate45 bench                    nangate45__iscas89__s9234       iscas89     1590   131   0.0824      0      0.0000          4.2290           0.7811              0.2316               0.5277                0.8344               0.8855                  NaN
nangate45 bench                     nangate45__iscas89__s953       iscas89      597    29   0.0486      0      0.0000          2.2414           0.6386              0.1499               0.4047                0.8644               0.7743                  NaN
nangate45 bench                        nangate45__itc99__b01         itc99       79     5   0.0633      0      0.0000          3.2000           0.6257              0.1901               0.4813                0.9788               0.9352                  NaN
nangate45 bench                        nangate45__itc99__b02         itc99       42     4   0.0952      0      0.0000          3.7500           0.7109              0.2679               0.5903                1.0381               1.1395                  NaN
nangate45 bench                        nangate45__itc99__b03         itc99      270    30   0.1111      0      0.0000          3.1000           0.7143              0.3030               0.6324                1.1288               1.3080                  NaN
nangate45 bench                        nangate45__itc99__b04         itc99     1088    66   0.0607      0      0.0000          3.2879           0.5471              0.1836               0.4711                1.0469               0.9865                  NaN
nangate45 bench                        nangate45__itc99__b06         itc99       81     8   0.0988      0      0.0000          3.6250           0.7579              0.2743               0.5958                1.0562               1.1760                  NaN
nangate45 bench                        nangate45__itc99__b07         itc99      708    45   0.0636      0      0.0000          3.2000           0.5746              0.1910               0.4828                1.0070               0.9632                  NaN
nangate45 bench                        nangate45__itc99__b08         itc99      304    21   0.0691      0      0.0000          3.3333           0.5817              0.2045               0.5029                1.1752               1.1559                  NaN
nangate45 bench                        nangate45__itc99__b09         itc99      280    28   0.1000      0      0.0000          3.5357           0.7177              0.2786               0.6041                0.9984               1.1133                  NaN
nangate45 bench                        nangate45__itc99__b10         itc99      344    17   0.0494      0      0.0000          4.4118           0.5537              0.1527               0.4150                1.1022               0.9807                  NaN
nangate45 bench                        nangate45__itc99__b11         itc99     1177    31   0.0263      0      0.0000          7.1935           0.3758              0.0861               0.2717                1.3101               1.0033                  NaN
nangate45 bench                        nangate45__itc99__b12         itc99     1891   119   0.0629      0      0.0000          3.0840           0.5851              0.1882               0.4756                0.9992               0.9563                  NaN
nangate45 bench                        nangate45__itc99__b13         itc99      552    50   0.0906      0      0.0000          3.8000           0.7439              0.2586               0.5823                0.8909               0.9567                  NaN
nangate45 bench                        nangate45__itc99__b14         itc99    10714   215   0.0201      0      0.0000          3.6651           0.2310              0.0659               0.2159                1.2087               0.8926                  NaN
nangate45 bench                        nangate45__itc99__b15         itc99    14804   417   0.0282      0      0.0000          5.8201           0.3251              0.0906               0.2793                1.2071               0.9475                  NaN
nangate45 bench                        nangate45__itc99__b17         itc99    48218  1316   0.0273      0      0.0000          6.1672           0.2839              0.0880               0.2729                1.5132               1.1802                  NaN
nangate45 bench                        nangate45__itc99__b18         itc99   143108  3014   0.0211      0      0.0000          6.3033           0.3908              0.0690               0.2241                0.6923               0.5154                  NaN
nangate45 bench                        nangate45__itc99__b20         itc99    22006   430   0.0195      0      0.0000          4.2047           0.2333              0.0645               0.2126                1.1903               0.8727                  NaN
nangate45 bench                        nangate45__itc99__b21         itc99    22871   430   0.0188      0      0.0000          4.3488           0.2303              0.0621               0.2058                1.1787               0.8600                  NaN
nangate45 bench                        nangate45__itc99__b22         itc99    33015   613   0.0186      0      0.0000          4.3703           0.2305              0.0614               0.2039                1.1794               0.8584                  NaN
nangate45 bench              nangate45__opencores__ac97_ctrl     opencores     7306  2211   0.3026      0      0.0000          2.1126           0.7803              0.4982               0.7852                1.1464               1.7589                  NaN
nangate45 bench             nangate45__opencores__aes_cipher     opencores    10305   562   0.0545      0      0.0000          3.5498           0.2610              0.0894               0.2779                1.2547               0.9762                  NaN
nangate45 bench         nangate45__opencores__aes_inv_cipher     opencores    14545  2104   0.1447      0      0.0000          2.3275           0.3701              0.2229               0.5321                1.5810               1.6015                  NaN
nangate45 bench               nangate45__opencores__des_area     opencores     1919    64   0.0334      0      0.0000          1.0000           0.2181              0.0682               0.2125                0.9913               0.7692                  NaN
nangate45 bench               nangate45__opencores__des_perf     opencores    12336  1984   0.1608      0      0.0000          2.1331           0.6136              0.2479               0.5634                0.9325               0.9922                  NaN
nangate45 bench              nangate45__opencores__des3_area     opencores     3501    64   0.0183      0      0.0000          3.0000           0.1447              0.0410               0.1336                0.9933               0.7363                  NaN
nangate45 bench                    nangate45__opencores__i2c     opencores     1135   128   0.1128      0      0.0000          1.0156           0.7096              0.2383               0.5337                1.0502               1.1341                  NaN
nangate45 bench               nangate45__opencores__mem_ctrl     opencores    16034  1069   0.0667      0      0.0000          2.0309           0.7307              0.1513               0.3895                0.6588               0.6187                  NaN
nangate45 bench                    nangate45__opencores__pci     opencores    12635  3408   0.2697      0      0.0000          1.0446           0.6339              0.4338               0.7407                1.3625               1.9298                  NaN
nangate45 bench                   nangate45__opencores__sasc     opencores      365   116   0.3178      0      0.0000          1.3103           0.7386              0.5023               0.7966                1.2698               1.9361                  NaN
nangate45 bench             nangate45__opencores__simple_spi     opencores      714   132   0.1849      0      0.0000          1.5909           0.7267              0.3520               0.6709                1.1380               1.4438                  NaN
nangate45 bench                    nangate45__opencores__spi     opencores     3140   229   0.0729      0      0.0000          1.0000           0.4780              0.1400               0.3746                1.0408               0.9405                  NaN
nangate45 bench                 nangate45__opencores__ss_pcm     opencores      164    87   0.5305      0      0.0000          1.6322           0.7759              0.6980               0.8970                1.3735               2.5847                  NaN
nangate45 bench             nangate45__opencores__systemcaes     opencores     8620   669   0.0776      0      0.0000          1.0000           0.4186              0.1505               0.4040                1.2732               1.1471                  NaN
nangate45 bench             nangate45__opencores__systemcdes     opencores     1627   190   0.1168      0      0.0000          1.0000           0.4222              0.1960               0.4779                1.4783               1.4663                  NaN
nangate45 bench                   nangate45__opencores__tv80     opencores     8383   359   0.0428      0      0.0000          5.6741           0.3649              0.1042               0.2971                1.0747               0.9118                  NaN
nangate45 bench              nangate45__opencores__usb_funct     opencores    11332  1737   0.1533      0      0.0000          3.0587           0.6875              0.3079               0.6331                1.1969               1.4077                  NaN
nangate45 bench                nangate45__opencores__usb_phy     opencores      507    98   0.1933      0      0.0000          2.6327           0.7796              0.4084               0.7226                1.2423               1.6982                  NaN
nangate45 bench              nangate45__opencores__wb_conmax     opencores    52328   770   0.0147      0      0.0000          1.1260           0.1990              0.0364               0.1179                0.8829               0.6594                  NaN
nangate45 bench                 nangate45__opencores__wb_dma     opencores     4462   563   0.1262      0      0.0000          2.1279           0.7072              0.2662               0.5705                0.9946               1.1223                  NaN
 sky130hd  core            sky130hd__riscv_heldout__picorv32 riscv_heldout     9664  1601   0.1657   1034      0.6458          4.3473           0.7953              0.2975               0.8568                1.1600               2.4992               0.8592
 sky130hd  core                sky130hd__riscv_heldout__serv riscv_heldout     5218  1336   0.2560   1178      0.8817          2.7231           0.8695              0.4142               0.9060                1.0803               3.0642               0.9653
 sky130hd  core           sky130hd__riscv_heldout__darkriscv riscv_heldout     8475  1688   0.1992   1034      0.6126          3.6771           0.6378              0.3154               0.8662                1.5222               3.4389               1.0527
 sky130hd  core     sky130hd__riscv_heldout__femtorv32_quark riscv_heldout     5741  1215   0.2116   1024      0.8428          2.4955           0.7746              0.3279               0.8733                1.2138               2.8278               0.7623
 sky130hd  core  sky130hd__riscv_heldout__femtorv32_electron riscv_heldout    14737  1401   0.0951   1024      0.7309          3.4069           0.2632              0.1768               0.7785                3.2058               4.5174               1.9868
 sky130hd  core  sky130hd__riscv_heldout__femtorv32_gracilis riscv_heldout    16365  1509   0.0922   1024      0.6786          3.4321           0.1875              0.1744               0.7730                4.5107               6.3158               2.7394
 sky130hd bench                     sky130hd__iscas85__c1355       iscas85      920     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.7338               0.6618                  NaN
 sky130hd bench                       sky130hd__iscas85__c17       iscas85       12     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7531               0.2807                  NaN
 sky130hd bench                     sky130hd__iscas85__c1908       iscas85      739     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.3805               0.5296                  NaN
 sky130hd bench                     sky130hd__iscas85__c2670       iscas85     1040     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.0556               0.4352                  NaN
 sky130hd bench                     sky130hd__iscas85__c3540       iscas85     1403     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.7267               0.7355                  NaN
 sky130hd bench                      sky130hd__iscas85__c432       iscas85      282     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.3417               0.4884                  NaN
 sky130hd bench                      sky130hd__iscas85__c499       iscas85      200     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                4.3481               1.2371                  NaN
 sky130hd bench                     sky130hd__iscas85__c5315       iscas85     2413     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.2700               0.5360                  NaN
 sky130hd bench                     sky130hd__iscas85__c6288       iscas85     4432     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                5.2438               2.1273                  NaN
 sky130hd bench                     sky130hd__iscas85__c7552       iscas85     3294     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.3198               0.5302                  NaN
 sky130hd bench                      sky130hd__iscas85__c880       iscas85      481     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.0607               0.4398                  NaN
 sky130hd bench                  sky130hd__epfl_arith__adder    epfl_arith     2162     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.4946               0.5494                  NaN
 sky130hd bench                    sky130hd__epfl_arith__bar    epfl_arith     5263     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.9820               0.3906                  NaN
 sky130hd bench                    sky130hd__epfl_arith__div    epfl_arith   101603     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.3537               0.1359                  NaN
 sky130hd bench                    sky130hd__epfl_arith__max    epfl_arith     5383     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                3.4730               1.3195                  NaN
 sky130hd bench                 sky130hd__epfl_arith__square    epfl_arith    35492     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                4.6304               1.7434                  NaN
 sky130hd bench                 sky130hd__epfl_ctrl__arbiter     epfl_ctrl    23233     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7671               0.2872                  NaN
 sky130hd bench                   sky130hd__epfl_ctrl__cavlc     epfl_ctrl     1279     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.7042               0.2679                  NaN
 sky130hd bench                    sky130hd__epfl_ctrl__ctrl     epfl_ctrl      306     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.4807               0.1855                  NaN
 sky130hd bench                     sky130hd__epfl_ctrl__dec     epfl_ctrl      312     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.6013               0.2708                  NaN
 sky130hd bench                     sky130hd__epfl_ctrl__i2c     epfl_ctrl     2176     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5217               0.2057                  NaN
 sky130hd bench               sky130hd__epfl_ctrl__int2float     epfl_ctrl      443     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.5832               0.2269                  NaN
 sky130hd bench                sky130hd__epfl_ctrl__mem_ctrl     epfl_ctrl    82265     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.8584               0.3310                  NaN
 sky130hd bench                sky130hd__epfl_ctrl__priority     epfl_ctrl     1907     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                1.7003               0.6380                  NaN
 sky130hd bench                  sky130hd__epfl_ctrl__router     epfl_ctrl      459     0   0.0000      0      0.0000          0.0000           0.0000              0.0000               0.0000                0.3776               0.1448                  NaN
 sky130hd bench                     sky130hd__iscas89__s1238       iscas89      756    18   0.0238      0      0.0000          1.6667           0.6642              0.0858               0.5772                0.8988               0.8289                  NaN
 sky130hd bench                    sky130hd__iscas89__s13207       iscas89     4092   484   0.1183      0      0.0000          3.3905           0.9307              0.3405               0.8835                0.9849               2.3553                  NaN
 sky130hd bench                     sky130hd__iscas89__s1423       iscas89      727    74   0.1018      0      0.0000          2.9730           0.8571              0.3044               0.8635                1.0875               2.3786                  NaN
 sky130hd bench                     sky130hd__iscas89__s1488       iscas89      709     6   0.0085      0      0.0000         29.1667           0.3135              0.0303               0.2942                1.6950               1.0817                  NaN
 sky130hd bench                    sky130hd__iscas89__s15850       iscas89     4815   464   0.0964      0      0.0000          3.1466           0.8792              0.2896               0.8558                1.0339               2.1708                  NaN
 sky130hd bench                       sky130hd__iscas89__s27       iscas89       17     3   0.1765      0      0.0000          1.0000           0.9172              0.4612               0.9282                1.0479               3.2308                  NaN
 sky130hd bench                      sky130hd__iscas89__s298       iscas89      168    14   0.0833      0      0.0000          4.5714           0.8589              0.2593               0.8346                1.0360               1.9968                  NaN
 sky130hd bench                      sky130hd__iscas89__s344       iscas89      163    15   0.0920      0      0.0000          2.1333           0.8068              0.2798               0.8486                1.1351               2.3225                  NaN
 sky130hd bench                      sky130hd__iscas89__s349       iscas89      169    15   0.0888      0      0.0000          2.2000           0.8097              0.2723               0.8441                1.1331               2.2681                  NaN
 sky130hd bench                    sky130hd__iscas89__s35932       iscas89    20995  1728   0.0823      0      0.0000          3.3646           0.8794              0.2608               0.8463                1.0055               1.9224                  NaN
 sky130hd bench                      sky130hd__iscas89__s382       iscas89      252    21   0.0833      0      0.0000          3.6667           0.9186              0.2635               0.8408                0.9539               1.8550                  NaN
 sky130hd bench                    sky130hd__iscas89__s38417       iscas89    15248  1463   0.0959      0      0.0000          2.8927           0.8881              0.2932               0.8620                1.0088               2.1287                  NaN
 sky130hd bench                    sky130hd__iscas89__s38584       iscas89    17980  1423   0.0791      0      0.0000          4.1096           0.8420              0.2476               0.8268                1.0735               1.9946                  NaN
 sky130hd bench                      sky130hd__iscas89__s386       iscas89      187     6   0.0321      0      0.0000          6.3333           0.6919              0.1086               0.6253                0.9957               1.0725                  NaN
 sky130hd bench                      sky130hd__iscas89__s400       iscas89      264    21   0.0795      0      0.0000          3.8095           0.9078              0.2535               0.8338                0.9552               1.8020                  NaN
 sky130hd bench                      sky130hd__iscas89__s420       iscas89      272    16   0.0588      0      0.0000          3.8750           0.8823              0.1973               0.7860                0.9650               1.5026                  NaN
 sky130hd bench                      sky130hd__iscas89__s444       iscas89      283    21   0.0742      0      0.0000          3.9048           0.9155              0.2401               0.8261                0.9464               1.7065                  NaN
 sky130hd bench                      sky130hd__iscas89__s510       iscas89      342     6   0.0175      0      0.0000         10.5000           0.6180              0.0656               0.5134                1.0413               0.8250                  NaN
 sky130hd bench                      sky130hd__iscas89__s526       iscas89      320    21   0.0656      0      0.0000          5.0952           0.8860              0.2123               0.7941                0.9451               1.5675                  NaN
 sky130hd bench                     sky130hd__iscas89__s5378       iscas89     2365   160   0.0677      0      0.0000          3.4250           0.8885              0.2235               0.8068                0.9399               1.6156                  NaN
 sky130hd bench                      sky130hd__iscas89__s641       iscas89      211    17   0.0806      0      0.0000          1.1176           0.8059              0.2505               0.8305                1.0760               2.0135                  NaN
 sky130hd bench                      sky130hd__iscas89__s713       iscas89      227    17   0.0749      0      0.0000          1.1176           0.8166              0.2355               0.8180                1.0419               1.8611                  NaN
 sky130hd bench                      sky130hd__iscas89__s820       iscas89      500     5   0.0100      0      0.0000         19.8000           0.4950              0.0373               0.3559                1.0009               0.6506                  NaN
 sky130hd bench                      sky130hd__iscas89__s832       iscas89      512     5   0.0098      0      0.0000         20.2000           0.4975              0.0364               0.3496                0.9620               0.6211                  NaN
 sky130hd bench                      sky130hd__iscas89__s838       iscas89      564    32   0.0567      0      0.0000          4.0625           0.8957              0.1912               0.7793                0.9272               1.4111                  NaN
 sky130hd bench                     sky130hd__iscas89__s9234       iscas89     1590   131   0.0824      0      0.0000          4.2290           0.9184              0.2568               0.8354                0.9488               1.8096                  NaN
 sky130hd bench                      sky130hd__iscas89__s953       iscas89      597    29   0.0486      0      0.0000          2.2414           0.8302              0.1679               0.7535                0.9650               1.3339                  NaN
 sky130hd bench                         sky130hd__itc99__b01         itc99       79     5   0.0633      0      0.0000          3.2000           0.7818              0.2131               0.8153                1.1692               1.8965                  NaN
 sky130hd bench                         sky130hd__itc99__b02         itc99       42     4   0.0952      0      0.0000          3.7500           0.8826              0.2963               0.8706                1.0828               2.2868                  NaN
 sky130hd bench                         sky130hd__itc99__b03         itc99      270    30   0.1111      0      0.0000          3.1000           0.8758              0.3340               0.8910                1.1169               2.5977                  NaN
 sky130hd bench                         sky130hd__itc99__b04         itc99     1088    66   0.0607      0      0.0000          3.2879           0.7500              0.2059               0.8088                1.1679               1.8448                  NaN
 sky130hd bench                         sky130hd__itc99__b06         itc99       81     8   0.0988      0      0.0000          3.6250           0.8634              0.3035               0.8743                1.1028               2.3750                  NaN
 sky130hd bench                         sky130hd__itc99__b07         itc99      708    45   0.0636      0      0.0000          3.2000           0.7593              0.2140               0.8160                1.1436               1.8607                  NaN
 sky130hd bench                         sky130hd__itc99__b08         itc99      304    21   0.0691      0      0.0000          3.3333           0.7536              0.2288               0.8280                1.2709               2.1789                  NaN
 sky130hd bench                         sky130hd__itc99__b09         itc99      280    28   0.1000      0      0.0000          3.5357           0.8873              0.3082               0.8790                1.0413               2.2651                  NaN
 sky130hd bench                         sky130hd__itc99__b10         itc99      344    17   0.0494      0      0.0000          4.4118           0.7181              0.1721               0.7714                1.2294               1.7020                  NaN
 sky130hd bench                         sky130hd__itc99__b11         itc99     1177    31   0.0263      0      0.0000          7.1935           0.5469              0.0980               0.6399                1.4899               1.4155                  NaN
 sky130hd bench                         sky130hd__itc99__b12         itc99     1891   119   0.0629      0      0.0000          3.0840           0.7965              0.2110               0.8117                1.1041               1.7810                  NaN
 sky130hd bench                         sky130hd__itc99__b13         itc99      552    50   0.0906      0      0.0000          3.8000           0.8797              0.2868               0.8689                1.0797               2.2114                  NaN
 sky130hd bench                         sky130hd__itc99__b14         itc99    10714   215   0.0201      0      0.0000          3.6651           0.3562              0.0753               0.5667                1.7976               1.4821                  NaN
 sky130hd bench                         sky130hd__itc99__b15         itc99    14804   417   0.0282      0      0.0000          5.8201           0.5520              0.1031               0.6478                1.3608               1.3440                  NaN
 sky130hd bench                         sky130hd__itc99__b17         itc99    48218  1316   0.0273      0      0.0000          6.1672           0.4600              0.1002               0.6405                1.7620               1.7102                  NaN
 sky130hd bench                         sky130hd__itc99__b18         itc99   143108  3014   0.0211      0      0.0000          6.3033           0.5125              0.0788               0.5783                1.2594               1.0641                  NaN
 sky130hd bench                         sky130hd__itc99__b20         itc99    22006   430   0.0195      0      0.0000          4.2047           0.3174              0.0736               0.5618                2.0387               1.6577                  NaN
 sky130hd bench                         sky130hd__itc99__b21         itc99    22871   430   0.0188      0      0.0000          4.3488           0.3187              0.0709               0.5515                1.9742               1.5755                  NaN
 sky130hd bench                         sky130hd__itc99__b22         itc99    33015   613   0.0186      0      0.0000          4.3703           0.2638              0.0701               0.5488                2.8857               2.2882                  NaN
 sky130hd bench               sky130hd__opencores__ac97_ctrl     opencores     7306  2211   0.3026      0      0.0000          2.1126           0.9178              0.4910               0.9307                1.0520               3.4436                  NaN
 sky130hd bench              sky130hd__opencores__aes_cipher     opencores    10305   562   0.0545      0      0.0000          3.5498           0.3043              0.0801               0.5602                2.0349               1.8062                  NaN
 sky130hd bench          sky130hd__opencores__aes_inv_cipher     opencores    14545  2104   0.1447      0      0.0000          2.3275           0.2032              0.2025               0.7900                4.4028               7.0033                  NaN
 sky130hd bench                sky130hd__opencores__des_area     opencores     1919    64   0.0334      0      0.0000          1.0000           0.1556              0.0649               0.4901                4.1499               3.4099                  NaN
 sky130hd bench                sky130hd__opencores__des_perf     opencores    12336  1984   0.1608      0      0.0000          2.1331           0.4633              0.2267               0.8106                2.0041               3.4769                  NaN
 sky130hd bench               sky130hd__opencores__des3_area     opencores     3501    64   0.0183      0      0.0000          3.0000           0.1506              0.0400               0.3614                3.4423               2.3640                  NaN
 sky130hd bench                sky130hd__opencores__ethernet     opencores    31327 10544   0.3366      0      0.0000          1.7869           0.8310              0.4967               0.9317                1.1600               3.8365                  NaN
 sky130hd bench                     sky130hd__opencores__i2c     opencores     1135   128   0.1128      0      0.0000          1.0156           0.8713              0.2370               0.8096                0.9411               1.7093                  NaN
 sky130hd bench                sky130hd__opencores__mem_ctrl     opencores    16034  1069   0.0667      0      0.0000          2.0309           0.8931              0.1519               0.7068                0.8231               1.0974                  NaN
 sky130hd bench                     sky130hd__opencores__pci     opencores    12635  3408   0.2697      0      0.0000          1.0446           0.8793              0.4187               0.9097                1.0848               3.0979                  NaN
 sky130hd bench                    sky130hd__opencores__sasc     opencores      365   116   0.3178      0      0.0000          1.3103           0.8838              0.4881               0.9333                1.1162               3.6221                  NaN
 sky130hd bench              sky130hd__opencores__simple_spi     opencores      714   132   0.1849      0      0.0000          1.5909           0.9095              0.3476               0.8832                1.0189               2.4884                  NaN
 sky130hd bench                     sky130hd__opencores__spi     opencores     3140   229   0.0729      0      0.0000          1.0000           0.6228              0.1328               0.6779                1.1547               1.4031                  NaN
 sky130hd bench                  sky130hd__opencores__ss_pcm     opencores      164    87   0.5305      0      0.0000          1.6322           0.8991              0.6833               0.9682                1.1333               4.9627                  NaN
 sky130hd bench              sky130hd__opencores__systemcaes     opencores     8620   669   0.0776      0      0.0000          1.0000           0.4444              0.1431               0.7079                1.8686               2.3429                  NaN
 sky130hd bench              sky130hd__opencores__systemcdes     opencores     1627   190   0.1168      0      0.0000          1.0000           0.4819              0.1816               0.7565                1.6925               2.5205                  NaN
 sky130hd bench                    sky130hd__opencores__tv80     opencores     8383   359   0.0428      0      0.0000          5.6741           0.5972              0.1054               0.6148                1.1521               1.2259                  NaN
 sky130hd bench               sky130hd__opencores__usb_funct     opencores    11332  1737   0.1533      0      0.0000          3.0587           0.8427              0.3052               0.8677                1.1049               2.4111                  NaN
 sky130hd bench                 sky130hd__opencores__usb_phy     opencores      507    98   0.1933      0      0.0000          2.6327           0.9184              0.4205               0.9127                1.0398               2.9722                  NaN
 sky130hd bench                 sky130hd__opencores__vga_lcd     opencores    39396 17078   0.4335      0      0.0000          2.0054           0.7359              0.5709               0.9474                1.3347               4.9901                  NaN
 sky130hd bench               sky130hd__opencores__wb_conmax     opencores    52328   770   0.0147      0      0.0000          1.1260           0.4281              0.0369               0.3375                0.9112               0.6180                  NaN
 sky130hd bench                  sky130hd__opencores__wb_dma     opencores     4462   563   0.1262      0      0.0000          2.1279           0.9007              0.2662               0.8326                0.9741               1.9323                  NaN

## cores_ratio_correlations.csv
      lib              feature  spearman_with_log_ratio  n
nangate45              ff_frac                  -0.7143  6
nangate45           rf_ff_frac                  -0.7714  6
nangate45       ff_fanout_mean                   0.7714  6
nangate45      label_seq_share                  -0.9429  6
nangate45  prior_ff_share_char                  -0.7143  6
nangate45 label_over_physprior                   1.0000  6
nangate45  label_over_libprior                   0.7714  6
nangate45              n_gates                   0.7143  6
 sky130hd              ff_frac                  -0.7143  6
 sky130hd           rf_ff_frac                  -0.2571  6
 sky130hd       ff_fanout_mean                   0.2571  6
 sky130hd      label_seq_share                  -0.7714  6
 sky130hd  prior_ff_share_char                  -0.7143  6
 sky130hd label_over_physprior                   0.7714  6
 sky130hd  label_over_libprior                   0.9429  6
 sky130hd              n_gates                   0.7143  6

## gnn_struct_summary.csv
               model   MALE  MALE_sd  MdAPE   MAPE
       GNN-GIN-tuned 0.1038   0.0049 0.1998 0.2514
      GNN-SAGE-tuned 0.1095   0.0070 0.2205 0.2472
          Ensemble-E 0.1238   0.0022 0.2425 0.2661
  PhysLibXGB@rtl+seq 0.1305   0.0041 0.2513 0.2985
         PhysXGB@rtl 0.1338   0.0042 0.2697 0.3202
         NNLS-energy 0.1357   0.0000 0.1960 0.2814
   PhysiPower-Hybrid 0.1424   0.0045 0.2439 0.3083
            XGB@post 0.1447   0.0057 0.2408 0.3715
           PriorOnly 0.1488   0.0000 0.2692 0.4351
        NNLS+XGB@rtl 0.1499   0.0015 0.2988 0.3864
PhysiPower-GNN@graph 0.1522   0.0094 0.3020 0.3103
             RF@post 0.1555   0.0063 0.2552 0.4538
      PhysLibXGB@rtl 0.1571   0.0029 0.3068 0.3760
        LibPriorOnly 0.2303   0.0000 0.3270 0.7921
             XGB@rtl 0.2428   0.0085 0.3853 0.5177
              RF@rtl 0.2548   0.0009 0.3575 0.6707
         Naive@gates 0.3228   0.0000 0.4672 0.9545
    LogLinear@counts 0.3462   0.0000 0.4549 0.6194
            SVM@base 0.3584   0.0000 0.6736 0.8278
             LR@base 0.4017   0.0000 0.6844 0.8429
            XGB@base 0.4137   0.0079 0.6364 0.7096
             RF@base 0.4512   0.0044 0.6588 0.7979
            KNN@base 0.4900   0.0000 0.7774 1.3526

## gnn_struct_paired.csv
  reference           comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share  p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref   ci_lo  ci_hi       t      p     d_z  p_holm  p_holm_ttest_APE
NNLS-energy       GNN-SAGE-tuned          95    0.1357     0.1095            0.4526      0.1080        0.2814         0.2472              -0.0342 -0.1062 0.0221 -1.0317 0.3049 -0.1058  0.3240               1.0
NNLS-energy        GNN-GIN-tuned          95    0.1357     0.1038            0.4211      0.0471        0.2814         0.2514              -0.0300 -0.1059 0.0360 -0.8183 0.4152 -0.0840  0.1882               1.0
NNLS-energy PhysiPower-GNN@graph          95    0.1357     0.1522            0.5368      0.2901        0.2814         0.3103               0.0289 -0.0287 0.0817  1.0017 0.3191  0.1028  0.5802               1.0
NNLS-energy   PhysLibXGB@rtl+seq          95    0.1357     0.1305            0.5368      0.9941        0.2814         0.2985               0.0171 -0.0732 0.0929  0.4188 0.6763  0.0430  0.9941               1.0

## cores_gnn_struct_metrics.csv
         model   MAPE  MdAPE   MALE  R2_log  Spearman  n
 GNN-GIN-tuned 0.2183 0.1506 0.1153  0.3087    1.0000  6
GNN-SAGE-tuned 0.2172 0.1556 0.1144  0.3079    0.8286  6