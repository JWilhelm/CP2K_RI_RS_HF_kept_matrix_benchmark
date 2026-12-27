# RI-RS Hartree-Fock exchange without k-points in CP2K: Coulomb matrix V_ll' kept during the SCF

Benchmark of a CP2K pull request. RI-RS (real-space resolution of the identity, `&HF%RI_RS`) computes the Hartree-Fock exchange from the values of the atomic orbitals at a small number of real-space points around each atom. It needs the Coulomb matrix V_ll' = Σ_PQ Z_lP Ṽ_PQ Z_l'Q between all pairs of these points l and l'. Z_lP are the RI-RS fit coefficients of the RI function P at the point l, and Ṽ_PQ is the Coulomb matrix of the RI functions, multiplied from both sides by the inverse RI metric. V_ll' does not change during the SCF, so CP2K should keep it in memory. The current CP2K master usually discards it, although there is enough memory, and computes it again in every SCF step. With the pull request it is kept.

![Run times of all 26 calculations](figure_all.png)

(a), (c), (e): time of the Hartree-Fock exchange in all SCF steps; (b), (d), (f): time of the whole calculation. The three rows show the short, medium and long calculations. DZ and TZ: basis sets cc-pVDZ and cc-pVTZ for Hartree-Fock pseudopotentials (`BASIS_ccGTH`).

## Test cases

One node with 192 cores and 730 GB, 24 MPI ranks x 8 OpenMP threads. The list was fixed before the runs and all 26 calculations finished:

- 24 calculations of molecules with full Hartree-Fock exchange: water clusters, alkane chains and pieces of diamond with hydrogen at the surface, four sizes and two basis sets each.
- The two hybrid-functional calculations of large cells without k-points from the [RI-RS benchmark set](https://github.com/JWilhelm/CP2K_RI_RS_benchmark_set). They stop after three SCF steps and start from PBE orbitals (`start.inp`, not part of the measured time).

"Matrix computed" is the number of SCF steps in which the Coulomb matrix V_ll' is computed, before and after the pull request. It follows from the number of matrix products (`dbcsr_products` in `results.csv`): seven in a step that computes the matrix, five in a step that uses the kept one. After the pull request the matrix is still computed again when the density matrix couples atoms that were not coupled in the steps before, because the matrix is stored only for pairs that are needed. This happens in the first steps, and in most steps for the longest alkane chain, which therefore gains little or nothing. For the two periodic cells the number of products is the same before and after.

Times in seconds, memory per node in GB, |ΔE| is the difference of the total energies before and after in meV.

| System | Basis functions | Matrix computed before | after | Exchange before | after | Whole run before | after | Memory before | after | \|ΔE\| |
|---|---|---|---|---|---|---|---|---|---|---|
| C₁₀H₁₆, cc-pVDZ | 210 | 13 of 13 | 1 of 13 | 0.2 | 0.1 | 2.9 | 2.8 | 12 | 12 | 0.0000 |
| C₁₀H₂₂, cc-pVDZ | 240 | 13 of 13 | 2 of 13 | 0.2 | 0.1 | 4.1 | 3.9 | 27 | 27 | 0.0001 |
| 8 H₂O, cc-pVDZ | 184 | 14 of 14 | 2 of 14 | 0.2 | 0.1 | 5.0 | 5.0 | 16 | 16 | 0.0000 |
| C₂₀H₄₂, cc-pVDZ | 470 | 13 of 13 | 2 of 13 | 0.6 | 0.3 | 7.1 | 6.9 | 38 | 38 | 0.0001 |
| C₂₆H₃₂, cc-pVDZ | 498 | 14 of 14 | 1 of 14 | 0.8 | 0.4 | 7.4 | 6.9 | 15 | 15 | 0.0000 |
| 16 H₂O, cc-pVDZ | 368 | 15 of 15 | 2 of 15 | 0.6 | 0.3 | 8.9 | 8.5 | 18 | 18 | 0.0000 |
| C₁₀H₁₆, cc-pVTZ | 514 | 12 of 12 | 1 of 12 | 0.7 | 0.3 | 10.6 | 10.2 | 15 | 15 | 0.0015 |
| C₁₀H₂₂, cc-pVTZ | 598 | 13 of 13 | 2 of 13 | 1.0 | 0.5 | 11.5 | 11.0 | 35 | 31 | 0.0024 |
| 8 H₂O, cc-pVTZ | 456 | 15 of 15 | 2 of 15 | 0.7 | 0.4 | 12.7 | 12.0 | 18 | 18 | 0.0002 |
| 32 H₂O, cc-pVDZ | 736 | 15 of 15 | 2 of 15 | 2.1 | 0.9 | 15.0 | 13.2 | 21 | 22 | 0.0000 |
| C₄₀H₈₂, cc-pVDZ | 930 | 13 of 13 | 3 of 13 | 1.9 | 1.1 | 15.3 | 14.7 | 58 | 59 | 0.0002 |
| C₂₀H₄₂, cc-pVTZ | 1168 | 13 of 13 | 2 of 13 | 3.1 | 1.5 | 22.8 | 21.2 | 44 | 44 | 0.0006 |
| 16 H₂O, cc-pVTZ | 912 | 15 of 15 | 2 of 15 | 3.0 | 1.3 | 28.1 | 25.8 | 30 | 23 | 0.0001 |
| 64 H₂O, cc-pVDZ | 1472 | 15 of 15 | 5 of 15 | 11.4 | 5.6 | 35.9 | 30.1 | 33 | 33 | 0.0000 |
| C₂₆H₃₂, cc-pVTZ | 1202 | 14 of 14 | 1 of 14 | 4.9 | 2.0 | 37.9 | 35.1 | 24 | 27 | 0.0017 |
| C₈₄H₆₄, cc-pVDZ | 1412 | 15 of 15 | 2 of 15 | 9.6 | 4.2 | 38.3 | 32.6 | 32 | 27 | 0.0007 |
| C₈₀H₁₆₂, cc-pVDZ | 1850 | 13 of 13 | 8 of 13 | 6.7 | 5.3 | 41.0 | 39.8 | 105 | 107 | 0.0008 |
| C₄₀H₈₂, cc-pVTZ | 2308 | 13 of 13 | 6 of 13 | 12.0 | 8.1 | 52.9 | 48.9 | 81 | 80 | 0.0006 |
| Si₂₁₆, periodic, HSE06, aug-DZVP | 4752 | unchanged | unchanged | 12.3 | 12.4 | 54.9 | 54.6 | 96 | 96 | 0.0000 |
| 32 H₂O, cc-pVTZ | 1824 | 15 of 15 | 2 of 15 | 17.0 | 5.5 | 68.6 | 57.0 | 39 | 39 | 0.0001 |
| C₁₄₈H₉₆, cc-pVDZ | 2404 | 16 of 16 | 2 of 16 | 39.0 | 14.9 | 107.9 | 83.5 | 53 | 49 | 0.0002 |
| C₈₀H₁₆₂, cc-pVTZ | 4588 | 10 of 13 | 10 of 13 | 37.9 | 38.0 | 156.5 | 157.0 | 173 | 172 | 0.0002 |
| 64 H₂O, cc-pVTZ | 3648 | 15 of 15 | 4 of 15 | 92.9 | 36.1 | 221.4 | 165.1 | 88 | 93 | 0.0011 |
| C₈₄H₆₄, cc-pVTZ | 3332 | 15 of 15 | 2 of 15 | 86.8 | 30.6 | 382.5 | 326.5 | 76 | 81 | 0.0034 |
| 64 H₂O, periodic, PBE0, TZV2P | 2560 | unchanged | unchanged | 2.8 | 3.1 | 448.2 | 444.0 | 41 | 37 | 0.0000 |
| C₁₄₈H₉₆, cc-pVTZ | 5636 | 15 of 15 | 2 of 15 | 381.9 | 112.9 | 1329.8 | 1059.8 | 168 | 182 | 0.0095 |
The memory is read once per second, so short peaks can be missed; differences of a few GB in both directions are scatter of this measurement. The kept matrix needs at most 0.8 GB per MPI rank (`kept_GB` in `results.csv`).

## Files

- `results.csv`: run times, number of SCF steps, memory, energy of every run. `kept_after_first_step` is what CP2K prints after the first SCF step ("1 of 1": the matrix is kept). Before the pull request it can be "1 of 1" although the matrix is discarded in the next step.
- `runs/one_node/<system>/`: `run.inp`, `run_before.out`, `run_after.out`. In the names, `D` and `T` are the basis sets, `diamond_0` to `diamond_3` are C₁₀H₁₆, C₂₆H₃₂, C₈₄H₆₄ and C₁₄₈H₉₆.
- `runs/small/`: 4 and 8 water molecules with 8 MPI ranks x 1 thread and 2 MPI ranks x 4 threads. The login node was shared with other users: only the energies and the line about the kept matrix can be compared, not the times.
- `scripts/`: evaluation and figure. The calculations were started with `run_benchmark.sh` of the RI-RS benchmark set.
- `before` is the CP2K master of 26 December 2026 (9db05bb), `after` the same source with the pull request. Afterwards only two comments were changed.

Names of users, computers and folders were taken out of the outputs.
