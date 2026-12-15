# P27 REVISION v1.7 - 2026-12-14 16:36

| Stage | Status |
|---|---|
| B31 | ok (2.9 min) |
| S1 | ok (2.3 min) |
| C1 | ok (1.4 min) |
| W1 | ok (8.1 min) |
| R11b | ok (43.6 min) |
| X1 | ok (5.8 min) |
| G2 | ok (18.1 min) |
| G1 | ok (31.7 min) |

## cores_densprior_metrics.csv
          model   MAPE  MdAPE   MALE  R2_log  Spearman  n
  DensPriorOnly 0.3667 0.3722 0.2138 -0.8580    0.9429  6
    DensXGB@rtl 0.3451 0.3377 0.1995 -0.6925    0.9429  6
DensXGB@rtl+seq 0.3624 0.3733 0.2128 -0.9047    0.9429  6

## cores_densprior_ratios.csv
          model                                          key       y    pred  ratio
  DensPriorOnly          nangate45__riscv_heldout__darkriscv -2.4802 -2.8094 2.1344
  DensPriorOnly nangate45__riscv_heldout__femtorv32_electron -2.6556 -2.8340 1.5078
  DensPriorOnly nangate45__riscv_heldout__femtorv32_gracilis -2.3925 -2.7801 2.4411
  DensPriorOnly    nangate45__riscv_heldout__femtorv32_quark -2.8729 -2.9806 1.2814
  DensPriorOnly           nangate45__riscv_heldout__picorv32 -2.6364 -2.8637 1.6879
  DensPriorOnly               nangate45__riscv_heldout__serv -2.8665 -2.9193 1.1294
    DensXGB@rtl          nangate45__riscv_heldout__darkriscv -2.4802 -2.7798 1.9936
    DensXGB@rtl nangate45__riscv_heldout__femtorv32_electron -2.6556 -2.8302 1.4948
    DensXGB@rtl nangate45__riscv_heldout__femtorv32_gracilis -2.3925 -2.7928 2.5135
    DensXGB@rtl    nangate45__riscv_heldout__femtorv32_quark -2.8729 -2.9642 1.2340
    DensXGB@rtl           nangate45__riscv_heldout__picorv32 -2.6364 -2.8198 1.5253
    DensXGB@rtl               nangate45__riscv_heldout__serv -2.8665 -2.9145 1.1170
DensXGB@rtl+seq          nangate45__riscv_heldout__darkriscv -2.4802 -2.7765 1.9783
DensXGB@rtl+seq nangate45__riscv_heldout__femtorv32_electron -2.6556 -2.8632 1.6129
DensXGB@rtl+seq nangate45__riscv_heldout__femtorv32_gracilis -2.3925 -2.8194 2.6720
DensXGB@rtl+seq    nangate45__riscv_heldout__femtorv32_quark -2.8729 -2.9795 1.2782
DensXGB@rtl+seq           nangate45__riscv_heldout__picorv32 -2.6364 -2.8347 1.5789
DensXGB@rtl+seq               nangate45__riscv_heldout__serv -2.8665 -2.9074 1.0989

## cores_gnn_all_settings_metrics.csv
         model       lib  activity   MAPE  MdAPE   MALE  R2_log  Spearman  n
 GNN-GIN-tuned nangate45      0.05 0.2071 0.1679 0.1084  0.1676    0.9429  6
 GNN-GIN-tuned nangate45      0.20 0.3548 0.3348 0.2092 -0.4459    0.9429  6
 GNN-GIN-tuned  sky130hd      0.05 0.1670 0.0914 0.0906  0.5512    1.0000  6
 GNN-GIN-tuned  sky130hd      0.10 0.2550 0.1411 0.1631  0.1869    0.9429  6
 GNN-GIN-tuned  sky130hd      0.20 0.3286 0.2250 0.2284  0.0855    1.0000  6
GNN-SAGE-tuned nangate45      0.05 0.1896 0.1528 0.0994  0.2319    0.8286  6
GNN-SAGE-tuned nangate45      0.20 0.2612 0.2225 0.1526 -0.0154    0.7714  6
GNN-SAGE-tuned  sky130hd      0.05 0.2263 0.1122 0.1335  0.0338    0.7143  6
GNN-SAGE-tuned  sky130hd      0.10 0.2709 0.1642 0.1698  0.1574    0.9429  6
GNN-SAGE-tuned  sky130hd      0.20 0.3117 0.1788 0.1845  0.4623    1.0000  6

## cores_gnn_all_settings_ratios.csv
         model       lib  activity                                          key       y    pred  ratio
 GNN-GIN-tuned nangate45      0.05          nangate45__riscv_heldout__darkriscv -2.6615 -2.8652 1.5983
 GNN-GIN-tuned nangate45      0.05 nangate45__riscv_heldout__femtorv32_electron -2.7959 -2.8708 1.1882
 GNN-GIN-tuned nangate45      0.05 nangate45__riscv_heldout__femtorv32_gracilis -2.5918 -2.8279 1.7222
 GNN-GIN-tuned nangate45      0.05    nangate45__riscv_heldout__femtorv32_quark -2.9914 -3.0315 1.0969
 GNN-GIN-tuned nangate45      0.05           nangate45__riscv_heldout__picorv32 -2.7905 -2.8753 1.2157
 GNN-GIN-tuned nangate45      0.05               nangate45__riscv_heldout__serv -2.9872 -2.9981 1.0254
 GNN-GIN-tuned nangate45      0.20          nangate45__riscv_heldout__darkriscv -2.2541 -2.6086 2.2618
 GNN-GIN-tuned nangate45      0.20 nangate45__riscv_heldout__femtorv32_electron -2.4660 -2.6195 1.4240
 GNN-GIN-tuned nangate45      0.20 nangate45__riscv_heldout__femtorv32_gracilis -2.1530 -2.5611 2.5590
 GNN-GIN-tuned nangate45      0.20    nangate45__riscv_heldout__femtorv32_quark -2.7033 -2.7814 1.1968
 GNN-GIN-tuned nangate45      0.20           nangate45__riscv_heldout__picorv32 -2.4342 -2.6361 1.5919
 GNN-GIN-tuned nangate45      0.20               nangate45__riscv_heldout__serv -2.6990 -2.7582 1.1462
 GNN-GIN-tuned  sky130hd      0.05           sky130hd__riscv_heldout__darkriscv -2.0101 -2.0830 1.1826
 GNN-GIN-tuned  sky130hd      0.05  sky130hd__riscv_heldout__femtorv32_electron -1.8182 -1.9817 1.4572
 GNN-GIN-tuned  sky130hd      0.05  sky130hd__riscv_heldout__femtorv32_gracilis -1.6596 -1.9431 1.9211
 GNN-GIN-tuned  sky130hd      0.05     sky130hd__riscv_heldout__femtorv32_quark -2.2154 -2.2193 1.0092
 GNN-GIN-tuned  sky130hd      0.05            sky130hd__riscv_heldout__picorv32 -2.1024 -2.1149 1.0292
 GNN-GIN-tuned  sky130hd      0.05                sky130hd__riscv_heldout__serv -2.2125 -2.2052 0.9832
 GNN-GIN-tuned  sky130hd      0.10           sky130hd__riscv_heldout__darkriscv -1.8962 -2.0051 1.2850
 GNN-GIN-tuned  sky130hd      0.10  sky130hd__riscv_heldout__femtorv32_electron -1.6073 -1.9516 2.2093
 GNN-GIN-tuned  sky130hd      0.10  sky130hd__riscv_heldout__femtorv32_gracilis -1.4237 -1.9133 3.0878
 GNN-GIN-tuned  sky130hd      0.10     sky130hd__riscv_heldout__femtorv32_quark -2.1409 -2.1472 1.0147
 GNN-GIN-tuned  sky130hd      0.10            sky130hd__riscv_heldout__picorv32 -2.0325 -2.0367 1.0099
 GNN-GIN-tuned  sky130hd      0.10                sky130hd__riscv_heldout__serv -2.1662 -2.1408 0.9431
 GNN-GIN-tuned  sky130hd      0.20           sky130hd__riscv_heldout__darkriscv -1.7328 -1.9252 1.5574
 GNN-GIN-tuned  sky130hd      0.20  sky130hd__riscv_heldout__femtorv32_electron -1.3585 -1.8235 2.9172
 GNN-GIN-tuned  sky130hd      0.20  sky130hd__riscv_heldout__femtorv32_gracilis -1.1599 -1.7870 4.2371
 GNN-GIN-tuned  sky130hd      0.20     sky130hd__riscv_heldout__femtorv32_quark -2.0214 -2.0498 1.0677
 GNN-GIN-tuned  sky130hd      0.20            sky130hd__riscv_heldout__picorv32 -1.9208 -1.9627 1.1013
 GNN-GIN-tuned  sky130hd      0.20                sky130hd__riscv_heldout__serv -2.0867 -2.0709 0.9643
GNN-SAGE-tuned nangate45      0.05          nangate45__riscv_heldout__darkriscv -2.6615 -2.8663 1.6024
GNN-SAGE-tuned nangate45      0.05 nangate45__riscv_heldout__femtorv32_electron -2.7959 -2.8553 1.1466
GNN-SAGE-tuned nangate45      0.05 nangate45__riscv_heldout__femtorv32_gracilis -2.5918 -2.8153 1.6732
GNN-SAGE-tuned nangate45      0.05    nangate45__riscv_heldout__femtorv32_quark -2.9914 -3.0127 1.0503
GNN-SAGE-tuned nangate45      0.05           nangate45__riscv_heldout__picorv32 -2.7905 -2.8755 1.2161
GNN-SAGE-tuned nangate45      0.05               nangate45__riscv_heldout__serv -2.9872 -2.9847 0.9943
GNN-SAGE-tuned nangate45      0.20          nangate45__riscv_heldout__darkriscv -2.2541 -2.5849 2.1418
GNN-SAGE-tuned nangate45      0.20 nangate45__riscv_heldout__femtorv32_electron -2.4660 -2.5411 1.1890
GNN-SAGE-tuned nangate45      0.20 nangate45__riscv_heldout__femtorv32_gracilis -2.1530 -2.4999 2.2228
GNN-SAGE-tuned nangate45      0.20    nangate45__riscv_heldout__femtorv32_quark -2.7033 -2.7031 0.9994
GNN-SAGE-tuned nangate45      0.20           nangate45__riscv_heldout__picorv32 -2.4342 -2.5805 1.4008
GNN-SAGE-tuned nangate45      0.20               nangate45__riscv_heldout__serv -2.6990 -2.6827 0.9631
GNN-SAGE-tuned  sky130hd      0.05           sky130hd__riscv_heldout__darkriscv -2.0101 -2.0599 1.1214
GNN-SAGE-tuned  sky130hd      0.05  sky130hd__riscv_heldout__femtorv32_electron -1.8182 -2.0946 1.8899
GNN-SAGE-tuned  sky130hd      0.05  sky130hd__riscv_heldout__femtorv32_gracilis -1.6596 -2.0609 2.5196
GNN-SAGE-tuned  sky130hd      0.05     sky130hd__riscv_heldout__femtorv32_quark -2.2154 -2.2272 1.0275
GNN-SAGE-tuned  sky130hd      0.05            sky130hd__riscv_heldout__picorv32 -2.1024 -2.0883 0.9682
GNN-SAGE-tuned  sky130hd      0.05                sky130hd__riscv_heldout__serv -2.2125 -2.1648 0.8959
GNN-SAGE-tuned  sky130hd      0.10           sky130hd__riscv_heldout__darkriscv -1.8962 -1.9654 1.1727
GNN-SAGE-tuned  sky130hd      0.10  sky130hd__riscv_heldout__femtorv32_electron -1.6073 -1.9586 2.2454
GNN-SAGE-tuned  sky130hd      0.10  sky130hd__riscv_heldout__femtorv32_gracilis -1.4237 -1.9242 3.1661
GNN-SAGE-tuned  sky130hd      0.10     sky130hd__riscv_heldout__femtorv32_quark -2.1409 -2.1537 1.0301
GNN-SAGE-tuned  sky130hd      0.10            sky130hd__riscv_heldout__picorv32 -2.0325 -2.0201 0.9721
GNN-SAGE-tuned  sky130hd      0.10                sky130hd__riscv_heldout__serv -2.1662 -2.0939 0.8466
GNN-SAGE-tuned  sky130hd      0.20           sky130hd__riscv_heldout__darkriscv -1.7328 -1.8066 1.1850
GNN-SAGE-tuned  sky130hd      0.20  sky130hd__riscv_heldout__femtorv32_electron -1.3585 -1.6941 2.1656
GNN-SAGE-tuned  sky130hd      0.20  sky130hd__riscv_heldout__femtorv32_gracilis -1.1599 -1.6603 3.1649
GNN-SAGE-tuned  sky130hd      0.20     sky130hd__riscv_heldout__femtorv32_quark -2.0214 -1.9618 0.8719
GNN-SAGE-tuned  sky130hd      0.20            sky130hd__riscv_heldout__picorv32 -1.9208 -1.8627 0.8747
GNN-SAGE-tuned  sky130hd      0.20                sky130hd__riscv_heldout__serv -2.0867 -2.0070 0.8323

## cores_regfile_model_errors.csv
              model            label   MALE  ratio_min  ratio_max
         Ensemble-E          L_label 0.1544     1.0492     2.1793
      GNN-GIN-tuned          L_label 0.1153     0.8918     1.8823
     GNN-SAGE-tuned          L_label 0.1144     0.8747     1.8087
           KNN@base          L_label 0.4351     1.4230     4.8098
            LR@base          L_label 0.5181     1.7231     5.6942
      LibPrior2Only          L_label 0.1234     0.8269     1.9608
       LibPriorOnly          L_label 0.3457     1.4933     3.3129
        NNLS-energy          L_label 0.1731     1.1289     2.2413
        Naive@gates          L_label 0.6668     2.9167     7.4069
    PhysLib2XGB@rtl          L_label 0.1561     0.9391     2.2814
PhysLib2XGB@rtl+seq          L_label 0.1687     1.0648     2.2845
     PhysLibXGB@rtl          L_label 0.1612     1.1969     1.9565
 PhysLibXGB@rtl+seq          L_label 0.1400     0.9703     2.1190
            RF@base          L_label 0.2509     1.1419     3.0375
           SVM@base          L_label 0.2992     1.1597     4.1695
           XGB@base          L_label 0.3915     1.3776     4.7215
            XGB@rtl          L_label 0.2718     1.3608     2.2997
         Ensemble-E     L_clockgated 0.1744     0.5946     1.8805
      GNN-GIN-tuned     L_clockgated 0.1765     0.5191     1.6237
     GNN-SAGE-tuned     L_clockgated 0.1850     0.5092     1.7175
           KNN@base     L_clockgated 0.3312     0.8284     4.1109
            LR@base     L_clockgated 0.3868     1.0030     4.8668
      LibPrior2Only     L_clockgated 0.1923     0.4813     1.6758
       LibPriorOnly     L_clockgated 0.2145     1.0999     3.3129
        NNLS-energy     L_clockgated 0.1690     0.6430     1.9870
        Naive@gates     L_clockgated 0.5356     2.1509     7.4069
    PhysLib2XGB@rtl     L_clockgated 0.1934     0.5467     1.9499
PhysLib2XGB@rtl+seq     L_clockgated 0.1771     0.6192     1.9737
     PhysLibXGB@rtl     L_clockgated 0.1432     0.7105     1.8354
 PhysLibXGB@rtl+seq     L_clockgated 0.1797     0.5499     1.8111
            RF@base     L_clockgated 0.2125     0.6647     3.0375
           SVM@base     L_clockgated 0.2834     0.6573     3.5637
           XGB@base     L_clockgated 0.2922     0.8019     4.7215
            XGB@rtl     L_clockgated 0.1405     1.0035     2.2121
         Ensemble-E L_macro_excluded 0.1902     0.5312     1.8805
      GNN-GIN-tuned L_macro_excluded 0.1990     0.4581     1.6237
     GNN-SAGE-tuned L_macro_excluded 0.2075     0.4493     1.7175
           KNN@base L_macro_excluded 0.3234     0.7310     4.0147
            LR@base L_macro_excluded 0.3786     0.8851     4.7529
      LibPrior2Only L_macro_excluded 0.2148     0.4247     1.6366
       LibPriorOnly L_macro_excluded 0.1911     0.9827     3.3129
        NNLS-energy L_macro_excluded 0.1849     0.5744     1.9870
        Naive@gates L_macro_excluded 0.5096     2.0439     7.4069
    PhysLib2XGB@rtl L_macro_excluded 0.2093     0.4824     1.9131
PhysLib2XGB@rtl+seq L_macro_excluded 0.1930     0.5469     1.9737
     PhysLibXGB@rtl L_macro_excluded 0.1590     0.6348     1.8354
 PhysLibXGB@rtl+seq L_macro_excluded 0.1956     0.4913     1.7798
            RF@base L_macro_excluded 0.2210     0.5866     3.0375
           SVM@base L_macro_excluded 0.2919     0.5872     3.4803
           XGB@base L_macro_excluded 0.2844     0.7077     4.7215
            XGB@rtl L_macro_excluded 0.1215     0.9536     2.2121

## cores_regfile_power.csv
                                         key               core  P_label  P_seq  n_ff  n_rf_ff  rf_internal  rf_switching  rf_leakage  rf_total  rf_share  P_clockgated  P_macro_excluded  v15_label  ratio_to_v15
          nangate45__riscv_heldout__picorv32           picorv32   0.0023 0.0010  1601     1024       0.0005           0.0      0.0001    0.0006    0.2503        0.0018            0.0017     0.0023        1.0000
              nangate45__riscv_heldout__serv               serv   0.0014 0.0008  1336     1173       0.0005           0.0      0.0001    0.0007    0.4863        0.0008            0.0007     0.0014        0.9971
         nangate45__riscv_heldout__darkriscv          darkriscv   0.0009 0.0005  1688        0       0.0000           0.0      0.0000    0.0000    0.0000        0.0009            0.0009     0.0033        0.2840
   nangate45__riscv_heldout__femtorv32_quark    femtorv32_quark   0.0013 0.0008  1215     1024       0.0005           0.0      0.0001    0.0007    0.4937        0.0008            0.0007     0.0013        1.0007
nangate45__riscv_heldout__femtorv32_electron femtorv32_electron   0.0022 0.0009  1401     1024       0.0005           0.0      0.0001    0.0007    0.2992        0.0016            0.0015     0.0022        0.9991
nangate45__riscv_heldout__femtorv32_gracilis femtorv32_gracilis   0.0040 0.0010  1509     1024       0.0005           0.0      0.0001    0.0007    0.1653        0.0035            0.0034     0.0040        1.0000

## cross_node_both_directions_summary.csv
          direction     prior setting    variant   MALE   n
nangate45->sky130hd    P_phys     0.0       swap 0.2025 273
nangate45->sky130hd    P_phys    0.05       swap 0.2086 273
nangate45->sky130hd    P_phys     0.2       swap 0.2002 273
nangate45->sky130hd    P_phys     0.2 swap+recal 0.2060 273
nangate45->sky130hd    P_phys in-node       swap 0.2132 273
nangate45->sky130hd P_physlib     0.0       swap 0.3278 273
nangate45->sky130hd P_physlib    0.05       swap 0.3224 273
nangate45->sky130hd P_physlib     0.2       swap 0.3011 273
nangate45->sky130hd P_physlib     0.2 swap+recal 0.2494 273
nangate45->sky130hd P_physlib in-node       swap 0.2573 273
sky130hd->nangate45    P_phys     0.0       swap 0.1920 273
sky130hd->nangate45    P_phys    0.05       swap 0.1954 273
sky130hd->nangate45    P_phys     0.2       swap 0.1768 273
sky130hd->nangate45    P_phys     0.2 swap+recal 0.1602 273
sky130hd->nangate45    P_phys in-node       swap 0.1267 273
sky130hd->nangate45 P_physlib     0.0       swap 0.2430 273
sky130hd->nangate45 P_physlib    0.05       swap 0.2401 273
sky130hd->nangate45 P_physlib     0.2       swap 0.2250 273
sky130hd->nangate45 P_physlib     0.2 swap+recal 0.1809 273
sky130hd->nangate45 P_physlib in-node       swap 0.1584 273

## cross_node_bounds_summary.csv
          direction     prior          rule  coverage  mean_factor  median_factor  min_family_coverage worst_family
nangate45->sky130hd    P_phys    const@0.90    0.7070       1.8337         1.6923               0.2667   epfl_arith
nangate45->sky130hd    P_phys mondsize@0.90    0.8059       2.3752         2.2352               0.3636      iscas85
nangate45->sky130hd P_physlib    const@0.90    0.6007       2.3235         2.1826               0.1500    opencores
nangate45->sky130hd P_physlib mondsize@0.90    0.7473       3.0734         3.0703               0.4167    opencores
sky130hd->nangate45    P_phys    const@0.90    1.0000       2.5334         2.5143               1.0000   epfl_arith
sky130hd->nangate45    P_phys mondsize@0.90    1.0000       4.4691         3.5715               1.0000   epfl_arith
sky130hd->nangate45 P_physlib    const@0.90    0.9927       4.7040         4.8853               0.9394      iscas85
sky130hd->nangate45 P_physlib mondsize@0.90    0.9890       6.5565         4.9739               0.9091      iscas85

## densprior_lofo_summary.csv
               model  seed   MAPE  MdAPE   MALE  R2_log  Spearman    n
 PhysLib2XGB@rtl+seq  22.0 0.2763 0.2236 0.1132  0.9739    0.9871 95.0
          Ensemble-E  22.0 0.2661 0.2425 0.1238  0.9706    0.9852 95.0
  PhysLibXGB@rtl+seq  22.0 0.2985 0.2513 0.1305  0.9684    0.9814 95.0
         PhysXGB@rtl  22.0 0.3202 0.2697 0.1338  0.9685    0.9809 95.0
         NNLS-energy  22.0 0.2814 0.1960 0.1357  0.9568    0.9787 95.0
       DensPriorOnly  22.0 0.3333 0.1917 0.1400  0.9478    0.9794 95.0
   PhysiPower-Hybrid  22.0 0.3083 0.2439 0.1424  0.9619    0.9739 95.0
            XGB@post  22.0 0.3715 0.2408 0.1447  0.9478    0.9817 95.0
           PriorOnly  22.0 0.4351 0.2692 0.1488  0.9537    0.9720 95.0
        NNLS+XGB@rtl  22.0 0.3864 0.2988 0.1499  0.9562    0.9776 95.0
PhysiPower-GNN@graph  22.0 0.3103 0.3020 0.1522  0.9518    0.9706 95.0
             RF@post  22.0 0.4538 0.2552 0.1555  0.9448    0.9732 95.0
     DensXGB@rtl+seq  22.0 0.4586 0.1995 0.1569  0.9338    0.9712 95.0
      PhysLibXGB@rtl  22.0 0.3760 0.3068 0.1571  0.9515    0.9674 95.0
     PhysLib2XGB@rtl  22.0 0.3916 0.3238 0.1611  0.9531    0.9757 95.0
         DensXGB@rtl  22.0 0.4901 0.2306 0.1649  0.9308    0.9706 95.0
             SOG-XGB  22.0 0.4711 0.3268 0.1852  0.9282    0.9619 95.0
       LibPrior2Only  22.0 0.4496 0.3972 0.1965  0.9378    0.9638 95.0
         SOG+RTL-XGB  22.0 0.5074 0.3832 0.2046  0.9203    0.9540 95.0
        LibPriorOnly  22.0 0.7921 0.3270 0.2303  0.8912    0.9251 95.0
             XGB@rtl  22.0 0.5177 0.3853 0.2428  0.8537    0.9419 95.0
              RF@rtl  22.0 0.6707 0.3575 0.2548  0.8464    0.9175 95.0
         Naive@gates  22.0 0.9545 0.4672 0.3228  0.8048    0.8813 95.0
    LogLinear@counts  22.0 0.6194 0.4549 0.3462  0.6855    0.8495 95.0
            SVM@base  22.0 0.8278 0.6736 0.3584  0.7579    0.9023 95.0
             LR@base  22.0 0.8429 0.6844 0.4017  0.6308    0.8084 95.0
            XGB@base  22.0 0.7096 0.6364 0.4137  0.5849    0.8135 95.0
             RF@base  22.0 0.7979 0.6588 0.4512  0.5206    0.7663 95.0
            KNN@base  22.0 1.3526 0.7774 0.4900  0.5470    0.7381 95.0

## densprior_paired.csv
      reference          comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share  p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref   ci_lo   ci_hi       t      p     d_z  p_holm  p_holm_ttest_APE
DensXGB@rtl+seq         DensXGB@rtl          95    0.1569     0.1649            0.5789      0.0695        0.4586         0.4901               0.0314  0.0009  0.0718  1.7223 0.0883  0.1767  0.2199            0.2649
DensXGB@rtl+seq       DensPriorOnly          95    0.1569     0.1400            0.4316      0.1155        0.4586         0.3333              -0.1254 -0.2149 -0.0414 -2.8264 0.0058 -0.2900  0.2311            0.0345
DensXGB@rtl+seq       LibPrior2Only          95    0.1569     0.1965            0.6316      0.0009        0.4586         0.4496              -0.0090 -0.1757  0.1273 -0.1132 0.9101 -0.0116  0.0052            1.0000
DensXGB@rtl+seq PhysLib2XGB@rtl+seq          95    0.1569     0.1132            0.4211      0.0377        0.4586         0.2763              -0.1824 -0.3431 -0.0555 -2.4604 0.0157 -0.2524  0.1883            0.0785
DensXGB@rtl+seq  PhysLibXGB@rtl+seq          95    0.1569     0.1305            0.5158      0.6641        0.4586         0.2985              -0.1602 -0.3085 -0.0365 -2.2390 0.0275 -0.2297  0.6641            0.1101
DensXGB@rtl+seq             SOG-XGB          95    0.1569     0.1852            0.6316      0.0550        0.4586         0.4711               0.0124 -0.1858  0.2242  0.1199 0.9048  0.0123  0.2199            1.0000

## gnn17_profile_GNN-GIN-tuned__nangate45__0.05.csv
                           tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          35                0.3128     784.3086   cuda
GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          35                0.3144     773.8711   cuda
GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          10                0.3179     766.6943   cuda

## gnn17_profile_GNN-GIN-tuned__nangate45__0.2.csv
                          tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-GIN-tuned__nangate45__0.2 nangate45  0.2       95          25                0.3187     784.3086   cuda
GNN-GIN-tuned__nangate45__0.2 nangate45  0.2       95          10                0.3162     757.1357   cuda
GNN-GIN-tuned__nangate45__0.2 nangate45  0.2       95          10                0.3150     766.6943   cuda

## gnn17_profile_GNN-GIN-tuned__sky130hd__0.05.csv
                          tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-GIN-tuned__sky130hd__0.05 sky130hd 0.05       93          15                0.2948     810.3442   cuda
GNN-GIN-tuned__sky130hd__0.05 sky130hd 0.05       93          10                0.3107     718.6011   cuda
GNN-GIN-tuned__sky130hd__0.05 sky130hd 0.05       93          35                0.2955     819.8628   cuda

## gnn17_profile_GNN-GIN-tuned__sky130hd__0.1.csv
                         tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-GIN-tuned__sky130hd__0.1 sky130hd  0.1       93          10                0.3001     810.3442   cuda
GNN-GIN-tuned__sky130hd__0.1 sky130hd  0.1       93          10                0.2999     718.6011   cuda
GNN-GIN-tuned__sky130hd__0.1 sky130hd  0.1       93          35                0.3007     819.8628   cuda

## gnn17_profile_GNN-GIN-tuned__sky130hd__0.2.csv
                         tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-GIN-tuned__sky130hd__0.2 sky130hd  0.2       93          10                0.2986     810.3442   cuda
GNN-GIN-tuned__sky130hd__0.2 sky130hd  0.2       93          10                0.3103     718.6011   cuda
GNN-GIN-tuned__sky130hd__0.2 sky130hd  0.2       93          25                0.3017     819.8628   cuda

## gnn17_profile_GNN-SAGE-tuned__nangate45__0.05.csv
                            tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          30                0.1912     701.5986   cuda
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          10                0.1835     530.7178   cuda
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          15                0.1835     597.9531   cuda

## gnn17_profile_GNN-SAGE-tuned__nangate45__0.2.csv
                           tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-SAGE-tuned__nangate45__0.2 nangate45  0.2       95          10                0.2035     702.2041   cuda
GNN-SAGE-tuned__nangate45__0.2 nangate45  0.2       95          25                0.1905     623.5981   cuda
GNN-SAGE-tuned__nangate45__0.2 nangate45  0.2       95          15                0.1866     597.9531   cuda

## gnn17_profile_GNN-SAGE-tuned__sky130hd__0.05.csv
                           tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-SAGE-tuned__sky130hd__0.05 sky130hd 0.05       93          10                0.1793     623.8887   cuda
GNN-SAGE-tuned__sky130hd__0.05 sky130hd 0.05       93          10                0.1894     500.5308   cuda
GNN-SAGE-tuned__sky130hd__0.05 sky130hd 0.05       93          75                0.1822     690.0098   cuda

## gnn17_profile_GNN-SAGE-tuned__sky130hd__0.1.csv
                          tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-SAGE-tuned__sky130hd__0.1 sky130hd  0.1       93          90                0.1827     682.6694   cuda
GNN-SAGE-tuned__sky130hd__0.1 sky130hd  0.1       93          10                0.1818     500.5308   cuda
GNN-SAGE-tuned__sky130hd__0.1 sky130hd  0.1       93          70                0.1846     690.0098   cuda

## gnn17_profile_GNN-SAGE-tuned__sky130hd__0.2.csv
                          tag      lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
GNN-SAGE-tuned__sky130hd__0.2 sky130hd  0.2       93          95                0.1839     682.6694   cuda
GNN-SAGE-tuned__sky130hd__0.2 sky130hd  0.2       93          10                0.1783     500.5308   cuda
GNN-SAGE-tuned__sky130hd__0.2 sky130hd  0.2       93          15                0.1835     510.0381   cuda

## gnn17_profile_abl0.csv
 tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
abl0 nangate45  0.1       87         250                0.1316     466.6465   cuda
abl0 nangate45  0.1       85         250                0.1456     493.4546   cuda
abl0 nangate45  0.1       84         250                0.1577     575.6465   cuda
abl0 nangate45  0.1       68         250                0.1404     585.7603   cuda
abl0 nangate45  0.1       76         250                0.1181     436.9243   cuda
abl0 nangate45  0.1       75         250                0.1348     591.1973   cuda
abl0 nangate45  0.1       87         250                0.1291     445.8530   cuda
abl0 nangate45  0.1       85         250                0.1406     522.4077   cuda
abl0 nangate45  0.1       84         250                0.1551     538.4121   cuda
abl0 nangate45  0.1       68         250                0.1411     545.8608   cuda
abl0 nangate45  0.1       76         250                0.1202     447.1270   cuda
abl0 nangate45  0.1       75         250                0.1336     563.7227   cuda
abl0 nangate45  0.1       87         250                0.1280     437.6050   cuda
abl0 nangate45  0.1       85         250                0.1421     523.2642   cuda
abl0 nangate45  0.1       84         250                0.1575     540.4375   cuda
abl0 nangate45  0.1       68         250                0.1407     590.7393   cuda
abl0 nangate45  0.1       76         250                0.1190     387.2129   cuda
abl0 nangate45  0.1       75         250                0.1355     538.1396   cuda

## gnn17_profile_abl1.csv
 tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
abl1 nangate45  0.1       87          15                0.1444     358.8496   cuda
abl1 nangate45  0.1       85         100                0.1425     459.8540   cuda
abl1 nangate45  0.1       84          75                0.1585     575.6475   cuda
abl1 nangate45  0.1       68          80                0.1433     540.3594   cuda
abl1 nangate45  0.1       76         185                0.1182     436.9253   cuda
abl1 nangate45  0.1       75          80                0.1359     523.0415   cuda
abl1 nangate45  0.1       87          30                0.1256     358.6816   cuda
abl1 nangate45  0.1       85          20                0.1399     459.8423   cuda
abl1 nangate45  0.1       84          50                0.1530     467.9976   cuda
abl1 nangate45  0.1       68          30                0.1400     474.9565   cuda
abl1 nangate45  0.1       76          30                0.1259     315.0601   cuda
abl1 nangate45  0.1       75          15                0.1452     434.3706   cuda
abl1 nangate45  0.1       87          70                0.1312     421.9937   cuda
abl1 nangate45  0.1       85          50                0.1406     501.7974   cuda
abl1 nangate45  0.1       84          15                0.1524     525.8042   cuda
abl1 nangate45  0.1       68          25                0.1414     469.6953   cuda
abl1 nangate45  0.1       76          40                0.1152     359.9780   cuda
abl1 nangate45  0.1       75          10                0.1305     442.6450   cuda

## gnn17_profile_abl2.csv
 tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
abl2 nangate45  0.1       87          10                0.1431     551.9019   cuda
abl2 nangate45  0.1       85          60                0.1684     600.1855   cuda
abl2 nangate45  0.1       84          60                0.1792     674.4395   cuda
abl2 nangate45  0.1       68          90                0.1637     783.7163   cuda
abl2 nangate45  0.1       76          15                0.1293     469.4233   cuda
abl2 nangate45  0.1       75          40                0.1575     657.0371   cuda
abl2 nangate45  0.1       87          10                0.1578     563.3491   cuda
abl2 nangate45  0.1       85          10                0.1598     485.6436   cuda
abl2 nangate45  0.1       84          10                0.1801     542.9404   cuda
abl2 nangate45  0.1       68          35                0.1700     738.2295   cuda
abl2 nangate45  0.1       76          20                0.1335     483.2744   cuda
abl2 nangate45  0.1       75          15                0.1492     570.9644   cuda
abl2 nangate45  0.1       87          15                0.1410     442.5469   cuda
abl2 nangate45  0.1       85          20                0.1696     498.8481   cuda
abl2 nangate45  0.1       84          35                0.1855     598.4663   cuda
abl2 nangate45  0.1       68          10                0.1756     621.1084   cuda
abl2 nangate45  0.1       76          10                0.1448     402.4043   cuda
abl2 nangate45  0.1       75          10                0.1650     536.5464   cuda

## gnn17_profile_abl3.csv
 tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
abl3 nangate45  0.1       87          10                0.1749     641.7334   cuda
abl3 nangate45  0.1       85          35                0.1921     760.4814   cuda
abl3 nangate45  0.1       84          10                0.2052     686.6665   cuda
abl3 nangate45  0.1       68          15                0.1947     921.6836   cuda
abl3 nangate45  0.1       76          65                0.1514     626.0005   cuda
abl3 nangate45  0.1       75          35                0.1788     942.0625   cuda
abl3 nangate45  0.1       87          15                0.1617     642.9399   cuda
abl3 nangate45  0.1       85          30                0.1857     807.2393   cuda
abl3 nangate45  0.1       84          60                0.2089     911.6440   cuda
abl3 nangate45  0.1       68          15                0.1965     801.9814   cuda
abl3 nangate45  0.1       76          25                0.1513     547.1562   cuda
abl3 nangate45  0.1       75          10                0.1781     871.2705   cuda
abl3 nangate45  0.1       87          10                0.1700     599.9170   cuda
abl3 nangate45  0.1       85          30                0.1879     955.2861   cuda
abl3 nangate45  0.1       84          10                0.2071     864.4492   cuda
abl3 nangate45  0.1       68          10                0.1900     747.4756   cuda
abl3 nangate45  0.1       76          10                0.1496     537.9648   cuda
abl3 nangate45  0.1       75          10                0.1794     745.0615   cuda

## gnn_ablation_steps.csv
                                                 reference                                           comparator  n_circuits  MALE_ref  MALE_comp  ref_better_share  p_wilcoxon  mean_APE_ref  mean_APE_comp  diff_comp_minus_ref   ci_lo  ci_hi       t      p     d_z  p_holm  p_holm_ttest_APE                                                                                                      step
                        A2 + early stopping (SAGE48, base)   A1 PhysiPower-GNN rerun (SAGE48, base, 250 epochs)          95    0.1062     0.1350            0.6947      0.0004        0.2480         0.2793               0.0314  0.0031 0.0597  2.1792 0.0318  0.2236  0.0004            0.0318                  A1 PhysiPower-GNN rerun (SAGE48, base, 250 epochs) -> A2 + early stopping (SAGE48, base)
                             A3 + 64 hidden (SAGE64, base)                   A2 + early stopping (SAGE48, base)          95    0.1049     0.1062            0.4316      0.6587        0.2437         0.2480               0.0042 -0.0069 0.0147  0.7631 0.4473  0.0783  0.6587            0.4473                                       A2 + early stopping (SAGE48, base) -> A3 + 64 hidden (SAGE64, base)
      A4 + structural features (SAGE64) = GNN-SAGE (tuned)                        A3 + 64 hidden (SAGE64, base)          95    0.1095     0.1049            0.4947      0.6163        0.2472         0.2437              -0.0035 -0.0307 0.0235 -0.2562 0.7983 -0.0263  0.6163            0.7983                     A3 + 64 hidden (SAGE64, base) -> A4 + structural features (SAGE64) = GNN-SAGE (tuned)
A6 GIN64, structural, pooling correction = GNN-GIN (tuned)          A5 GIN64, structural, no pooling correction          95    0.1038     0.1104            0.6000      0.0531        0.2514         0.2532               0.0018 -0.0209 0.0212  0.1686 0.8665  0.0173  0.0531            0.8665 A5 GIN64, structural, no pooling correction -> A6 GIN64, structural, pooling correction = GNN-GIN (tuned)
               A5 GIN64, structural, no pooling correction A4 + structural features (SAGE64) = GNN-SAGE (tuned)          95    0.1104     0.1095            0.4947      0.6749        0.2532         0.2472              -0.0059 -0.0225 0.0094 -0.7185 0.4742 -0.0737  0.6749            0.4742       A4 + structural features (SAGE64) = GNN-SAGE (tuned) -> A5 GIN64, structural, no pooling correction

## gnn_ablation_summary.csv
                                                     model   MALE  MALE_sd  MdAPE  Spearman
                  A0 PhysiPower-GNN as reported (v1.4 run) 0.1522   0.0094 0.3020    0.9706
        A1 PhysiPower-GNN rerun (SAGE48, base, 250 epochs) 0.1350   0.0183 0.2269    0.9760
                        A2 + early stopping (SAGE48, base) 0.1062   0.0153 0.1941    0.9870
                             A3 + 64 hidden (SAGE64, base) 0.1049   0.0055 0.1974    0.9873
      A4 + structural features (SAGE64) = GNN-SAGE (tuned) 0.1095   0.0070 0.2205    0.9866
               A5 GIN64, structural, no pooling correction 0.1104   0.0102 0.2231    0.9868
A6 GIN64, structural, pooling correction = GNN-GIN (tuned) 0.1038   0.0049 0.1998    0.9874

## gnn_scalability_largest.csv
                            key     family  n_gates  nodes  edges  sec_per_step  peak_gpu_mb device      gpu
          nangate45__itc99__b18      itc99   143108 143108 223658        0.0280     395.3545   cuda Tesla T4
     nangate45__epfl_arith__div epfl_arith   101603 101603 154470        0.0176     287.7002   cuda Tesla T4
 nangate45__epfl_ctrl__mem_ctrl  epfl_ctrl    82265  82265 116398        0.0142     237.2388   cuda Tesla T4
    nangate45__epfl_arith__log2 epfl_arith    54467  54467  84535        0.0098     165.0781   cuda Tesla T4
nangate45__opencores__wb_conmax  opencores    52328  52328  89905        0.0094     160.7788   cuda Tesla T4

## gnn_training_profile_all.csv
                            tag       lib  act  n_train  epochs_run  sec_per_epoch_median  peak_gpu_mb device
 GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          35                0.3128     784.3086   cuda
 GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          35                0.3144     773.8711   cuda
 GNN-GIN-tuned__nangate45__0.05 nangate45 0.05       95          10                0.3179     766.6943   cuda
  GNN-GIN-tuned__nangate45__0.2 nangate45 0.20       95          25                0.3187     784.3086   cuda
  GNN-GIN-tuned__nangate45__0.2 nangate45 0.20       95          10                0.3162     757.1357   cuda
  GNN-GIN-tuned__nangate45__0.2 nangate45 0.20       95          10                0.3150     766.6943   cuda
  GNN-GIN-tuned__sky130hd__0.05  sky130hd 0.05       93          15                0.2948     810.3442   cuda
  GNN-GIN-tuned__sky130hd__0.05  sky130hd 0.05       93          10                0.3107     718.6011   cuda
  GNN-GIN-tuned__sky130hd__0.05  sky130hd 0.05       93          35                0.2955     819.8628   cuda
   GNN-GIN-tuned__sky130hd__0.1  sky130hd 0.10       93          10                0.3001     810.3442   cuda
   GNN-GIN-tuned__sky130hd__0.1  sky130hd 0.10       93          10                0.2999     718.6011   cuda
   GNN-GIN-tuned__sky130hd__0.1  sky130hd 0.10       93          35                0.3007     819.8628   cuda
   GNN-GIN-tuned__sky130hd__0.2  sky130hd 0.20       93          10                0.2986     810.3442   cuda
   GNN-GIN-tuned__sky130hd__0.2  sky130hd 0.20       93          10                0.3103     718.6011   cuda
   GNN-GIN-tuned__sky130hd__0.2  sky130hd 0.20       93          25                0.3017     819.8628   cuda
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          30                0.1912     701.5986   cuda
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          10                0.1835     530.7178   cuda
GNN-SAGE-tuned__nangate45__0.05 nangate45 0.05       95          15                0.1835     597.9531   cuda
 GNN-SAGE-tuned__nangate45__0.2 nangate45 0.20       95          10                0.2035     702.2041   cuda
 GNN-SAGE-tuned__nangate45__0.2 nangate45 0.20       95          25                0.1905     623.5981   cuda
 GNN-SAGE-tuned__nangate45__0.2 nangate45 0.20       95          15                0.1866     597.9531   cuda
 GNN-SAGE-tuned__sky130hd__0.05  sky130hd 0.05       93          10                0.1793     623.8887   cuda
 GNN-SAGE-tuned__sky130hd__0.05  sky130hd 0.05       93          10                0.1894     500.5308   cuda
 GNN-SAGE-tuned__sky130hd__0.05  sky130hd 0.05       93          75                0.1822     690.0098   cuda
  GNN-SAGE-tuned__sky130hd__0.1  sky130hd 0.10       93          90                0.1827     682.6694   cuda
  GNN-SAGE-tuned__sky130hd__0.1  sky130hd 0.10       93          10                0.1818     500.5308   cuda
  GNN-SAGE-tuned__sky130hd__0.1  sky130hd 0.10       93          70                0.1846     690.0098   cuda
  GNN-SAGE-tuned__sky130hd__0.2  sky130hd 0.20       93          95                0.1839     682.6694   cuda
  GNN-SAGE-tuned__sky130hd__0.2  sky130hd 0.20       93          10                0.1783     500.5308   cuda
  GNN-SAGE-tuned__sky130hd__0.2  sky130hd 0.20       93          15                0.1835     510.0381   cuda
                           abl0 nangate45 0.10       87         250                0.1316     466.6465   cuda
                           abl0 nangate45 0.10       85         250                0.1456     493.4546   cuda
                           abl0 nangate45 0.10       84         250                0.1577     575.6465   cuda
                           abl0 nangate45 0.10       68         250                0.1404     585.7603   cuda
                           abl0 nangate45 0.10       76         250                0.1181     436.9243   cuda
                           abl0 nangate45 0.10       75         250                0.1348     591.1973   cuda
                           abl0 nangate45 0.10       87         250                0.1291     445.8530   cuda
                           abl0 nangate45 0.10       85         250                0.1406     522.4077   cuda
                           abl0 nangate45 0.10       84         250                0.1551     538.4121   cuda
                           abl0 nangate45 0.10       68         250                0.1411     545.8608   cuda
                           abl0 nangate45 0.10       76         250                0.1202     447.1270   cuda
                           abl0 nangate45 0.10       75         250                0.1336     563.7227   cuda
                           abl0 nangate45 0.10       87         250                0.1280     437.6050   cuda
                           abl0 nangate45 0.10       85         250                0.1421     523.2642   cuda
                           abl0 nangate45 0.10       84         250                0.1575     540.4375   cuda
                           abl0 nangate45 0.10       68         250                0.1407     590.7393   cuda
                           abl0 nangate45 0.10       76         250                0.1190     387.2129   cuda
                           abl0 nangate45 0.10       75         250                0.1355     538.1396   cuda
                           abl1 nangate45 0.10       87          15                0.1444     358.8496   cuda
                           abl1 nangate45 0.10       85         100                0.1425     459.8540   cuda
                           abl1 nangate45 0.10       84          75                0.1585     575.6475   cuda
                           abl1 nangate45 0.10       68          80                0.1433     540.3594   cuda
                           abl1 nangate45 0.10       76         185                0.1182     436.9253   cuda
                           abl1 nangate45 0.10       75          80                0.1359     523.0415   cuda
                           abl1 nangate45 0.10       87          30                0.1256     358.6816   cuda
                           abl1 nangate45 0.10       85          20                0.1399     459.8423   cuda
                           abl1 nangate45 0.10       84          50                0.1530     467.9976   cuda
                           abl1 nangate45 0.10       68          30                0.1400     474.9565   cuda
                           abl1 nangate45 0.10       76          30                0.1259     315.0601   cuda
                           abl1 nangate45 0.10       75          15                0.1452     434.3706   cuda

## guardband_levels_summary.csv
             model               rule  coverage  mean_factor  median_factor  min_family_coverage_n8 worst_family  n_rows  n_circuits
    PhysLibXGB@rtl         const@0.80    0.8456       1.8948         1.6073                  0.4167    opencores     285          95
    PhysLibXGB@rtl         const@0.85    0.8702       2.1113         1.8620                  0.5000    opencores     285          95
    PhysLibXGB@rtl         const@0.90    0.8842       2.3297         2.1247                  0.5500    opencores     285          95
    PhysLibXGB@rtl      mondsize@0.80    0.8526       2.0681         1.7167                  0.4500    opencores     285          95
    PhysLibXGB@rtl      mondsize@0.85    0.8982       2.3204         1.9884                  0.6167    opencores     285          95
    PhysLibXGB@rtl      mondsize@0.90    0.9544       3.1366         3.0272                  0.8333    opencores     285          95
    PhysLibXGB@rtl mondsize_famw@0.80    0.8456       1.9625         1.7398                  0.4500    opencores     285          95
    PhysLibXGB@rtl mondsize_famw@0.85    0.8842       2.1533         1.8625                  0.5833    opencores     285          95
    PhysLibXGB@rtl mondsize_famw@0.90    0.8912       2.4040         2.1667                  0.5833    opencores     285          95
PhysLibXGB@rtl+seq         const@0.80    0.8561       1.7891         1.5392                  0.6000    opencores     285          95
PhysLibXGB@rtl+seq         const@0.85    0.8842       1.9798         1.7175                  0.6167    opencores     285          95
PhysLibXGB@rtl+seq         const@0.90    0.9404       2.1774         1.8845                  0.7500   epfl_arith     285          95
PhysLibXGB@rtl+seq      mondsize@0.80    0.8632       1.9530         1.6769                  0.6000    opencores     285          95
PhysLibXGB@rtl+seq      mondsize@0.85    0.9228       2.1558         1.8508                  0.7833    opencores     285          95
PhysLibXGB@rtl+seq      mondsize@0.90    0.9860       2.7974         3.0099                  0.8333   epfl_arith     285          95
PhysLibXGB@rtl+seq mondsize_famw@0.80    0.8561       1.8689         1.7053                  0.6000    opencores     285          95
PhysLibXGB@rtl+seq mondsize_famw@0.85    0.8947       2.0250         1.8523                  0.7000    opencores     285          95
PhysLibXGB@rtl+seq mondsize_famw@0.90    0.9228       2.2644         1.9869                  0.7500    opencores     285          95
        Ensemble-E         const@0.80    0.8386       1.6360         1.5701                  0.6250   epfl_arith     285          95
        Ensemble-E         const@0.85    0.8947       1.7273         1.6670                  0.7083   epfl_arith     285          95
        Ensemble-E         const@0.90    0.9228       1.8055         1.7718                  0.7500   epfl_arith     285          95
        Ensemble-E      mondsize@0.80    0.8912       1.7306         1.7137                  0.6250   epfl_arith     285          95
        Ensemble-E      mondsize@0.85    0.9333       1.8910         1.9156                  0.7083   epfl_arith     285          95
        Ensemble-E      mondsize@0.90    0.9649       2.4761         2.0356                  0.7500   epfl_arith     285          95
        Ensemble-E mondsize_famw@0.80    0.8596       1.6576         1.7137                  0.6250   epfl_arith     285          95
        Ensemble-E mondsize_famw@0.85    0.9263       1.8144         1.8892                  0.6250   epfl_arith     285          95
        Ensemble-E mondsize_famw@0.90    0.9368       2.0675         2.0192                  0.7083   epfl_arith     285          95
       NNLS-energy         const@0.80    0.8000       1.7764         1.8305                  0.5000   epfl_arith     285          95
       NNLS-energy         const@0.85    0.8632       1.9620         1.9413                  0.6842        itc99     285          95
       NNLS-energy         const@0.90    0.9263       2.1292         2.0863                  0.7500   epfl_arith     285          95
       NNLS-energy      mondsize@0.80    0.8526       1.7684         1.8978                  0.6250   epfl_arith     285          95
       NNLS-energy      mondsize@0.85    0.9263       1.9432         2.2314                  0.8500    opencores     285          95
       NNLS-energy      mondsize@0.90    0.9789       2.7487         2.3622                  0.8750   epfl_arith     285          95
       NNLS-energy mondsize_famw@0.80    0.8421       1.7268         1.8978                  0.6250   epfl_arith     285          95
       NNLS-energy mondsize_famw@0.85    0.8526       1.8281         1.8978                  0.6250   epfl_arith     285          95
       NNLS-energy mondsize_famw@0.90    0.9368       2.2419         2.2208                  0.8500    opencores     285          95

## guardband_tertile_order_statistics.csv
             model  seed test_family  size_bin  n_cal  n_cal_families  level  k  k_over_n      q
    PhysLibXGB@rtl    11  epfl_arith         0     29               5   0.80 24    0.8276 0.2088
    PhysLibXGB@rtl    11  epfl_arith         0     29               5   0.85 26    0.8966 0.3368
    PhysLibXGB@rtl    11  epfl_arith         0     29               5   0.90 27    0.9310 0.5138
    PhysLibXGB@rtl    11  epfl_arith         1     29               5   0.80 24    0.8276 0.1603
    PhysLibXGB@rtl    11  epfl_arith         1     29               5   0.85 26    0.8966 0.2542
    PhysLibXGB@rtl    11  epfl_arith         1     29               5   0.90 27    0.9310 0.2814
    PhysLibXGB@rtl    11  epfl_arith         2     29               5   0.80 24    0.8276 0.2080
    PhysLibXGB@rtl    11  epfl_arith         2     29               5   0.85 26    0.8966 0.2712
    PhysLibXGB@rtl    11  epfl_arith         2     29               5   0.90 27    0.9310 0.3289
    PhysLibXGB@rtl    11   epfl_ctrl         0     28               4   0.80 24    0.8571 0.3273
    PhysLibXGB@rtl    11   epfl_ctrl         0     28               4   0.85 25    0.8929 0.3642
    PhysLibXGB@rtl    11   epfl_ctrl         0     28               4   0.90 27    0.9643 0.5409
    PhysLibXGB@rtl    11   epfl_ctrl         1     28               5   0.80 24    0.8571 0.1664
    PhysLibXGB@rtl    11   epfl_ctrl         1     28               5   0.85 25    0.8929 0.2082
    PhysLibXGB@rtl    11   epfl_ctrl         1     28               5   0.90 27    0.9643 0.3001
    PhysLibXGB@rtl    11   epfl_ctrl         2     29               4   0.80 24    0.8276 0.2432
    PhysLibXGB@rtl    11   epfl_ctrl         2     29               4   0.85 26    0.8966 0.3638
    PhysLibXGB@rtl    11   epfl_ctrl         2     29               4   0.90 27    0.9310 0.3710
    PhysLibXGB@rtl    11     iscas85         0     28               4   0.80 24    0.8571 0.2706
    PhysLibXGB@rtl    11     iscas85         0     28               4   0.85 25    0.8929 0.3108
    PhysLibXGB@rtl    11     iscas85         0     28               4   0.90 27    0.9643 0.5892
    PhysLibXGB@rtl    11     iscas85         1     28               5   0.80 24    0.8571 0.1885
    PhysLibXGB@rtl    11     iscas85         1     28               5   0.85 25    0.8929 0.2687
    PhysLibXGB@rtl    11     iscas85         1     28               5   0.90 27    0.9643 0.4759
    PhysLibXGB@rtl    11     iscas85         2     28               5   0.80 24    0.8571 0.2142
    PhysLibXGB@rtl    11     iscas85         2     28               5   0.85 25    0.8929 0.2652
    PhysLibXGB@rtl    11     iscas85         2     28               5   0.90 27    0.9643 0.4159
    PhysLibXGB@rtl    11     iscas89         0     23               4   0.80 20    0.8696 0.5399
    PhysLibXGB@rtl    11     iscas89         0     23               4   0.85 21    0.9130 0.5423
    PhysLibXGB@rtl    11     iscas89         0     23               4   0.90 22    0.9565 0.6157
    PhysLibXGB@rtl    11     iscas89         1     22               5   0.80 19    0.8636 0.3932
    PhysLibXGB@rtl    11     iscas89         1     22               5   0.85 20    0.9091 0.4737
    PhysLibXGB@rtl    11     iscas89         1     22               5   0.90 21    0.9545 0.5973
    PhysLibXGB@rtl    11     iscas89         2     23               4   0.80 20    0.8696 0.1967
    PhysLibXGB@rtl    11     iscas89         2     23               4   0.85 21    0.9130 0.2542
    PhysLibXGB@rtl    11     iscas89         2     23               4   0.90 22    0.9565 0.5017
    PhysLibXGB@rtl    11       itc99         0     25               4   0.80 21    0.8400 0.3966
    PhysLibXGB@rtl    11       itc99         0     25               4   0.85 23    0.9200 0.4687
    PhysLibXGB@rtl    11       itc99         0     25               4   0.90 24    0.9600 0.5775
    PhysLibXGB@rtl    11       itc99         1     25               5   0.80 21    0.8400 0.2160
    PhysLibXGB@rtl    11       itc99         1     25               5   0.85 23    0.9200 0.2743
    PhysLibXGB@rtl    11       itc99         1     25               5   0.90 24    0.9600 0.3297
    PhysLibXGB@rtl    11       itc99         2     26               5   0.80 22    0.8462 0.2642
    PhysLibXGB@rtl    11       itc99         2     26               5   0.85 23    0.8846 0.3452
    PhysLibXGB@rtl    11       itc99         2     26               5   0.90 25    0.9615 0.4762
    PhysLibXGB@rtl    11   opencores         0     25               4   0.80 21    0.8400 0.1787
    PhysLibXGB@rtl    11   opencores         0     25               4   0.85 23    0.9200 0.2357
    PhysLibXGB@rtl    11   opencores         0     25               4   0.90 24    0.9600 0.6004
    PhysLibXGB@rtl    11   opencores         1     25               5   0.80 21    0.8400 0.1273
    PhysLibXGB@rtl    11   opencores         1     25               5   0.85 23    0.9200 0.1726
    PhysLibXGB@rtl    11   opencores         1     25               5   0.90 24    0.9600 0.1756
    PhysLibXGB@rtl    11   opencores         2     25               5   0.80 21    0.8400 0.0993
    PhysLibXGB@rtl    11   opencores         2     25               5   0.85 23    0.9200 0.2550
    PhysLibXGB@rtl    11   opencores         2     25               5   0.90 24    0.9600 0.4755
PhysLibXGB@rtl+seq    11  epfl_arith         0     29               5   0.80 24    0.8276 0.1960
PhysLibXGB@rtl+seq    11  epfl_arith         0     29               5   0.85 26    0.8966 0.2250
PhysLibXGB@rtl+seq    11  epfl_arith         0     29               5   0.90 27    0.9310 0.3571
PhysLibXGB@rtl+seq    11  epfl_arith         1     29               5   0.80 24    0.8276 0.1543
PhysLibXGB@rtl+seq    11  epfl_arith         1     29               5   0.85 26    0.8966 0.1992
PhysLibXGB@rtl+seq    11  epfl_arith         1     29               5   0.90 27    0.9310 0.2153

## guardband_tertile_order_summary.csv
 size_bin  level  n_cal_median  n_cal_min  k_over_n_median  families_median
        0   0.80          26.5         23           0.8486              4.0
        0   0.85          26.5         23           0.9048              4.0
        0   0.90          26.5         23           0.9600              4.0
        1   0.80          26.5         22           0.8486              5.0
        1   0.85          26.5         22           0.9028              5.0
        1   0.90          26.5         22           0.9600              5.0
        2   0.80          27.0         23           0.8431              5.0
        2   0.85          27.0         23           0.8966              5.0
        2   0.90          27.0         23           0.9583              5.0

## w1_activity_by_group.csv
           group   count   mean    std  min    25%    50%    75%    max
flip-flop output  3202.0 0.0148 0.0510  0.0 0.0000 0.0000 0.0021 1.0000
           input    34.0 0.0902 0.0839  0.0 0.0567 0.0773 0.1024 0.5272
           other 48488.0 0.1745 0.4927  0.0 0.0000 0.0082 0.0725 2.0000

## w1_netlevel_power.csv
    setting  P_total  P_seq  P_comb  cycles  pins_annotated   ok  ratio_to_vectorless  ratio_to_all_nets
 vectorless   0.0023 0.0010  0.0013 30001.0               0 True               1.0000             1.3992
inputs_only   0.0026 0.0011  0.0016 30001.0               0 True               1.1342             1.5869
   ffs_only   0.0018 0.0010  0.0008 30001.0            3202 True               0.7771             1.0872
 inputs_ffs   0.0018 0.0010  0.0008 30001.0            3202 True               0.7952             1.1127
   all_nets   0.0017 0.0010  0.0006 30001.0           10814 True               0.7147             1.0000

## workload_labels.csv
    core  layout   activity  P_total  P_seq  P_comb  P_clock    cycles  reg_annotated  reg_total  mean_reg_activity   ok  v15_label_W  ratio_to_v15_label
picorv32   False vectorless   0.0023 0.0010  0.0013      NaN  332219.0           1597       1601             0.0127 True       0.0023              1.0000
picorv32   False   workload   0.0017 0.0009  0.0008      NaN  332219.0           1597       1601             0.0127 True       0.0023              0.7364
picorv32    True vectorless   0.0024 0.0010  0.0014      NaN  332219.0           1597       1601             0.0127 True       0.0023              1.0390
picorv32    True   workload   0.0020 0.0009  0.0011      NaN  332219.0           1597       1601             0.0127 True       0.0023              0.8654
    serv   False vectorless   0.0014 0.0008  0.0006      NaN 1600000.5           1336       1336             0.0082 True       0.0014              0.9971
    serv   False   workload   0.0024 0.0008  0.0016      NaN 1600000.5           1336       1336             0.0082 True       0.0014              1.7787
    serv    True vectorless   0.0016 0.0008  0.0009      NaN 1600000.5           1336       1336             0.0082 True       0.0014              1.2007
    serv    True   workload   0.0022 0.0008  0.0014      NaN 1600000.5           1336       1336             0.0082 True       0.0014              1.5993

## workload_model_comparison.csv
    core  layout   activity              model  label_W  pred_W  ratio_true_pred  abs_log10_err
picorv32   False vectorless         Ensemble-E   0.0023  0.0016           1.4238         0.1534
picorv32   False vectorless           KNN@base   0.0023  0.0013           1.8079         0.2572
picorv32   False vectorless            LR@base   0.0023  0.0011           2.1979         0.3420
picorv32   False vectorless       LibPriorOnly   0.0023  0.0010           2.2483         0.3519
picorv32   False vectorless        NNLS-energy   0.0023  0.0016           1.4375         0.1576
picorv32   False vectorless        Naive@gates   0.0023  0.0005           4.5604         0.6590
picorv32   False vectorless     PhysLibXGB@rtl   0.0023  0.0017           1.3734         0.1378
picorv32   False vectorless PhysLibXGB@rtl+seq   0.0023  0.0016           1.4103         0.1493
picorv32   False vectorless            RF@base   0.0023  0.0015           1.5556         0.1919
picorv32   False vectorless           SVM@base   0.0023  0.0012           1.9998         0.3010
picorv32   False vectorless           XGB@base   0.0023  0.0010           2.2250         0.3473
picorv32   False vectorless            XGB@rtl   0.0023  0.0017           1.3878         0.1423
picorv32   False   workload         Ensemble-E   0.0017  0.0016           1.0484         0.0205
picorv32   False   workload           KNN@base   0.0017  0.0013           1.3312         0.1243
picorv32   False   workload            LR@base   0.0017  0.0011           1.6185         0.2091
picorv32   False   workload       LibPriorOnly   0.0017  0.0010           1.6556         0.2190
picorv32   False   workload        NNLS-energy   0.0017  0.0016           1.0585         0.0247
picorv32   False   workload        Naive@gates   0.0017  0.0005           3.3581         0.5261
picorv32   False   workload     PhysLibXGB@rtl   0.0017  0.0017           1.0113         0.0049
picorv32   False   workload PhysLibXGB@rtl+seq   0.0017  0.0016           1.0385         0.0164
picorv32   False   workload            RF@base   0.0017  0.0015           1.1455         0.0590
picorv32   False   workload           SVM@base   0.0017  0.0012           1.4725         0.1681
picorv32   False   workload           XGB@base   0.0017  0.0010           1.6384         0.2144
picorv32   False   workload            XGB@rtl   0.0017  0.0017           1.0220         0.0094
picorv32    True vectorless         Ensemble-E   0.0024  0.0016           1.4793         0.1700
picorv32    True vectorless           KNN@base   0.0024  0.0013           1.8783         0.2738
picorv32    True vectorless            LR@base   0.0024  0.0011           2.2835         0.3586
picorv32    True vectorless       LibPriorOnly   0.0024  0.0010           2.3359         0.3685
picorv32    True vectorless        NNLS-energy   0.0024  0.0016           1.4935         0.1742
picorv32    True vectorless        Naive@gates   0.0024  0.0005           4.7381         0.6756
picorv32    True vectorless     PhysLibXGB@rtl   0.0024  0.0017           1.4269         0.1544
picorv32    True vectorless PhysLibXGB@rtl+seq   0.0024  0.0016           1.4652         0.1659
picorv32    True vectorless            RF@base   0.0024  0.0015           1.6162         0.2085
picorv32    True vectorless           SVM@base   0.0024  0.0012           2.0777         0.3176
picorv32    True vectorless           XGB@base   0.0024  0.0010           2.3116         0.3639
picorv32    True vectorless            XGB@rtl   0.0024  0.0017           1.4419         0.1589
picorv32    True   workload         Ensemble-E   0.0020  0.0016           1.2321         0.0907
picorv32    True   workload           KNN@base   0.0020  0.0013           1.5645         0.1944
picorv32    True   workload            LR@base   0.0020  0.0011           1.9020         0.2792
picorv32    True   workload       LibPriorOnly   0.0020  0.0010           1.9456         0.2891
picorv32    True   workload        NNLS-energy   0.0020  0.0016           1.2439         0.0948
picorv32    True   workload        Naive@gates   0.0020  0.0005           3.9464         0.5962
picorv32    True   workload     PhysLibXGB@rtl   0.0020  0.0017           1.1885         0.0750
picorv32    True   workload PhysLibXGB@rtl+seq   0.0020  0.0016           1.2204         0.0865
picorv32    True   workload            RF@base   0.0020  0.0015           1.3461         0.1291
picorv32    True   workload           SVM@base   0.0020  0.0012           1.7305         0.2382
picorv32    True   workload           XGB@base   0.0020  0.0010           1.9254         0.2845
picorv32    True   workload            XGB@rtl   0.0020  0.0017           1.2010         0.0795
    serv   False vectorless         Ensemble-E   0.0014  0.0013           1.0827         0.0345
    serv   False vectorless           KNN@base   0.0014  0.0010           1.4188         0.1519
    serv   False vectorless            LR@base   0.0014  0.0008           1.7180         0.2350
    serv   False vectorless       LibPriorOnly   0.0014  0.0006           2.1955         0.3415
    serv   False vectorless        NNLS-energy   0.0014  0.0012           1.1256         0.0514
    serv   False vectorless        Naive@gates   0.0014  0.0003           4.8205         0.6831
    serv   False vectorless     PhysLibXGB@rtl   0.0014  0.0011           1.2502         0.0970
    serv   False vectorless PhysLibXGB@rtl+seq   0.0014  0.0013           1.0416         0.0177
    serv   False vectorless            RF@base   0.0014  0.0012           1.1385         0.0563
    serv   False vectorless           SVM@base   0.0014  0.0012           1.1739         0.0696
    serv   False vectorless           XGB@base   0.0014  0.0010           1.3736         0.1378
    serv   False vectorless            XGB@rtl   0.0014  0.0006           2.1080         0.3239

## workload_model_ranking.csv
 layout   activity              model  abs_log10_err  rank
  False vectorless         Ensemble-E         0.0940   2.0
  False vectorless           KNN@base         0.2045   7.0
  False vectorless            LR@base         0.2885  10.0
  False vectorless       LibPriorOnly         0.3467  11.0
  False vectorless        NNLS-energy         0.1045   3.0
  False vectorless        Naive@gates         0.6710  12.0
  False vectorless     PhysLibXGB@rtl         0.1174   4.0
  False vectorless PhysLibXGB@rtl+seq         0.0835   1.0
  False vectorless            RF@base         0.1241   5.0
  False vectorless           SVM@base         0.1853   6.0
  False vectorless           XGB@base         0.2426   9.0
  False vectorless            XGB@rtl         0.2331   8.0
  False   workload         Ensemble-E         0.1532   2.0
  False   workload           KNN@base         0.2638   7.0
  False   workload            LR@base         0.3477  10.0
  False   workload       LibPriorOnly         0.4059  11.0
  False   workload        NNLS-energy         0.1637   3.0
  False   workload        Naive@gates         0.7303  12.0
  False   workload     PhysLibXGB@rtl         0.1766   4.0
  False   workload PhysLibXGB@rtl+seq         0.1427   1.0
  False   workload            RF@base         0.1833   5.0
  False   workload           SVM@base         0.2445   6.0
  False   workload           XGB@base         0.3018   9.0
  False   workload            XGB@rtl         0.2923   8.0
   True vectorless         Ensemble-E         0.1427   2.0
   True vectorless           KNN@base         0.2532   7.0
   True vectorless            LR@base         0.3372  10.0
   True vectorless       LibPriorOnly         0.3954  11.0
   True vectorless        NNLS-energy         0.1531   3.0
   True vectorless        Naive@gates         0.7197  12.0
   True vectorless     PhysLibXGB@rtl         0.1661   4.0
   True vectorless PhysLibXGB@rtl+seq         0.1322   1.0
   True vectorless            RF@base         0.1728   5.0
   True vectorless           SVM@base         0.2340   6.0
   True vectorless           XGB@base         0.2912   9.0
   True vectorless            XGB@rtl         0.2818   8.0
   True   workload         Ensemble-E         0.1652   2.0
   True   workload           KNN@base         0.2757   7.0
   True   workload            LR@base         0.3597  10.0
   True   workload       LibPriorOnly         0.4179  11.0
   True   workload        NNLS-energy         0.1757   3.0
   True   workload        Naive@gates         0.7422  12.0
   True   workload     PhysLibXGB@rtl         0.1886   4.0
   True   workload PhysLibXGB@rtl+seq         0.1547   1.0
   True   workload            RF@base         0.1953   5.0
   True   workload           SVM@base         0.2565   6.0
   True   workload           XGB@base         0.3138   9.0
   True   workload            XGB@rtl         0.3043   8.0