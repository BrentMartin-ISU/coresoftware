# clang-analyzer sweep

cases: ok on ana.590, 2026-12-13T23:25:14+00:00

## Blind spots

What the sweep cannot see (the rebuilt-bug cases it misses, `tidy/cases/expected.toml`):

| case | why the sweep misses it |
|---|---|
| clone_leak | the allocation is in a virtual CloneMe() defined in another file, so the leak checker cannot see it |
| cut_carries_over | a logic bug: a value meant for one loop pass is kept for the next; valid code, no checker knows the intent |
| filter_rejects_valid | a logic bug: no checker knows that intermediates should skip the PID filter |
| flag_not_restored | a logic bug: state left changed on an early return; valid code, no checker knows the intent |
| null_after_check_cout | std::cout on the null branch hides the report: the analyzer inlines libstdc++ and loses the path (clang --analyze with c++-stdlib-inlining=false reports it) |
| null_return_unchecked | suppress-null-return-paths (analyzer default): a null that comes back from a called function is not reported |
| overflow_after_guard | no array-bounds check among the enabled analyzer checks |
| streak_neighbor_wrap | no bounds check on std::vector indexing among the enabled analyzer checks (a runtime check finds it: _GLIBCXX_ASSERTIONS or ASan) |

## Packages

| package | files | built failures | not built | hits | real | unsure | false-alarm | without verdict | |
|---|---|---|---|---|---|---|---|---|---|
| calibrations/calorimeter/calo_cdb | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/calorimeter/calo_emc_noisy_tower | 1 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| calibrations/calorimeter/calo_emc_pi0_tbt | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/calorimeter/calo_tower_slope | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/centrality | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/framework/fun4cal | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| calibrations/intt/inttcalib | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/localpol/monitoring | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/mbd | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/mvtx/MvtxHotPixel | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/sepd/sepd_eventplanecalib | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tpc/TPCPedestalCalibration | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tpc/TpcDVCalib | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tpc/TpcForwardTransport | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tpc/dEdx | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tpc/fillDigitalCurrentMaps | 1 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| calibrations/tpc/fillSpaceChargeMaps | 2 | 0 | 0 | 1 | 0 + 1 draft | 0 | 0 | 1 | not done, 8 blind spots |
| calibrations/tpc/generator | 4 | 0 | 0 | 15 | 0 + 1 draft | 0 | 0 + 2 draft | 15 | not done, 8 blind spots |
| calibrations/tpc/tpcchannelmasking | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/tracking/NNScaleMap | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| calibrations/xingshift | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/FermiMotionAfterburner | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/HIJINGFlipAfterburner | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/Herwig/HepMCTrigger | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| generators/PHHerwig7 | 4 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| generators/PHJewel | 6 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| generators/PHPythia8 | 4 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| generators/ReactionPlaneAfterburner | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/flowAfterburner | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/phhepmc | 12 | 0 | 0 | 3 | 0 | 0 | 0 + 3 draft | 3 | not done, 8 blind spots |
| generators/sHijing | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| generators/sphstarlight | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Calorimeters | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Calorimeters/caloTreeGen | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/EventDisplay | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Global | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Intt | 6 | 0 | 0 | 2 | 0 | 0 + 1 draft | 0 | 2 | not done, 8 blind spots |
| offline/QA/Jet | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/KFParticle | 2 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| offline/QA/Mvtx | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/MvtxMatchingEfficiencyWithShapes | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/SimulationModules | 14 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| offline/QA/Tpc | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Tracking | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/QA/Trigger | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/database/PHParameter | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/database/cdbobjects | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/database/pdbcal/base | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/database/rundb | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/database/sphenixnpc | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | not done, 8 blind spots |
| offline/database/sphenixodbc | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/framework/ffamodules | 5 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | not done, 8 blind spots |
| offline/framework/ffaobjects | 10 | 0 | 0 | 4 | 0 | 0 | 0 + 4 draft | 4 | not done, 8 blind spots |
| offline/framework/ffarawmodules | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/framework/ffarawobjects | 36 | 0 | 0 | 29 | 0 | 0 | 0 + 29 draft | 29 | not done, 8 blind spots |
| offline/framework/frog | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/framework/fun4all | 19 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| offline/framework/fun4allraw | 26 | 0 | 0 | 4 | 0 | 0 | 0 + 4 draft | 4 | not done, 8 blind spots |
| offline/framework/fun4allutils | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/framework/phool | 16 | 0 | 0 | 7 | 0 | 0 | 0 + 4 draft | 7 | not done, 8 blind spots |
| offline/framework/phoolraw | 2 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| offline/packages/CaloBase | 37 | 0 | 0 | 17 | 0 | 0 + 1 draft | 0 + 14 draft | 17 | not done, 8 blind spots |
| offline/packages/CaloEmbedding | 4 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| offline/packages/CaloReco | 28 | 0 | 0 | 8 | 0 | 0 | 0 + 7 draft | 8 | not done, 8 blind spots |
| offline/packages/ClusterIso | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/HFTrackEfficiency | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/KFParticle_sPHENIX | 11 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| offline/packages/NodeDump | 71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/PHField | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/PHGarfield | 4 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| offline/packages/PHGenFitPkg/GenFitExp | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/PHGenFitPkg/PHGenFit | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/PHGeometry | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/QAUtils | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/ResonanceJetTagging | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| offline/packages/Skimmers/CaloPacket | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/Skimmers/CaloStatusSkimmer | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/Skimmers/Jets | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/Skimmers/Trigger | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/TPCHitTrackDisplay | 1 | 0 | 0 | 7 | 0 | 0 | 0 + 7 draft | 7 | not done, 8 blind spots |
| offline/packages/TpcConditions | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/TpcLineLaserDiode | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/TrackerMillepedeAlignment | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/TrackingDiagnostics | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/TruthNeutralMesonFinder | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/bcolumicount | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/caloTreeGen | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/calovtxreco | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/centrality | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/compressor | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/decayfinder | 3 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| offline/packages/epd | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/eventplaneinfo | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/globalvertex | 27 | 0 | 0 | 2 | 0 | 0 | 0 + 2 draft | 2 | not done, 8 blind spots |
| offline/packages/intt | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/jetbackground | 16 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | not done, 8 blind spots |
| offline/packages/jetbase | 21 | 0 | 2 | 2 | 0 | 0 | 0 + 1 draft | 2 | not done, 8 blind spots |
| offline/packages/mbd | 25 | 2 | 0 | 4 | 0 | 0 | 0 + 4 draft | 4 | not done, 8 blind spots |
| offline/packages/metadata | 6 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | not done, 8 blind spots |
| offline/packages/micromegas | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/mvtx | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/particleflow | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/rawtodst | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/tpc | 26 | 0 | 0 | 6 | 0 | 0 | 0 + 6 draft | 6 | not done, 8 blind spots |
| offline/packages/tpccalib | 11 | 0 | 0 | 3 | 0 | 0 | 0 + 3 draft | 3 | not done, 8 blind spots |
| offline/packages/tpctrackreco | 24 | 0 | 0 | 19 | 0 | 0 | 0 + 19 draft | 19 | not done, 8 blind spots |
| offline/packages/trackbase | 82 | 0 | 1 | 20 | 0 | 0 | 0 + 5 draft | 20 | not done, 8 blind spots |
| offline/packages/trackbase_historic | 49 | 0 | 0 | 28 | 0 | 0 | 0 + 28 draft | 28 | not done, 8 blind spots |
| offline/packages/trackreco | 68 | 0 | 4 | 16 | 0 | 0 | 0 + 12 draft | 16 | not done, 8 blind spots |
| offline/packages/trigger | 20 | 0 | 0 | 1 | 0 | 0 | 0 + 1 draft | 1 | not done, 8 blind spots |
| offline/packages/uspin | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| offline/packages/zdcinfo | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4bbc | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4calo | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4centrality | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4chimney | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4decayer | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4detectors | 111 | 0 | 0 | 32 | 0 | 0 + 2 draft | 0 + 14 draft | 32 | not done, 8 blind spots |
| simulation/g4simulation/g4epd | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4eval | 36 | 0 | 2 | 9 | 0 | 0 | 0 + 9 draft | 9 | not done, 8 blind spots |
| simulation/g4simulation/g4gdml | 8 | 0 | 0 | 4 | 0 | 0 | 0 + 2 draft | 4 | not done, 8 blind spots |
| simulation/g4simulation/g4histos | 18 | 0 | 0 | 2 | 0 + 1 draft | 0 | 0 | 2 | not done, 8 blind spots |
| simulation/g4simulation/g4ihcal | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4intt | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4jets | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4main | 68 | 0 | 1 | 95 | 0 | 0 | 0 + 12 draft | 95 | not done, 8 blind spots |
| simulation/g4simulation/g4micromegas | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4mvtx | 11 | 0 | 0 | 8 | 0 | 0 | 0 + 3 draft | 8 | not done, 8 blind spots |
| simulation/g4simulation/g4ohcal | 5 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | not done, 8 blind spots |
| simulation/g4simulation/g4tpc | 18 | 0 | 0 | 16 | 0 | 0 | 0 + 7 draft | 16 | not done, 8 blind spots |
| simulation/g4simulation/g4trackfastsim | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4tracking | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4vertex | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |
| simulation/g4simulation/g4waveformsim | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | done, 8 blind spots |

0 packages never run

## calibrations/calorimeter/calo_cdb

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:28:02+00:00

## calibrations/calorimeter/calo_emc_noisy_tower

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:28:14+00:00

## calibrations/calorimeter/calo_emc_pi0_tbt

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:28:35+00:00

## calibrations/calorimeter/calo_tower_slope

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:29:19+00:00

## calibrations/centrality

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:29:33+00:00

## calibrations/framework/fun4cal

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:30:35+00:00

## calibrations/intt/inttcalib

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:30:55+00:00

## calibrations/localpol/monitoring

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:30:58+00:00

## calibrations/mbd

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:31:10+00:00

## calibrations/mvtx/MvtxHotPixel

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:31:26+00:00

## calibrations/sepd/sepd_eventplanecalib

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:31:55+00:00

## calibrations/tpc/TPCPedestalCalibration

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:32:06+00:00

## calibrations/tpc/TpcDVCalib

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:32:39+00:00

## calibrations/tpc/TpcForwardTransport

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:33:02+00:00

## calibrations/tpc/dEdx

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:33:36+00:00

## calibrations/tpc/fillDigitalCurrentMaps

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:33:48+00:00

## calibrations/tpc/fillSpaceChargeMaps

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:34:01+00:00

### needs a verdict

- `calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:42:39` `clang-analyzer-cplusplus.StringChecker`: The parameter must not be null
  - draft by Claude (draft): real: Shifter.cc:42 builds std::string(getenv("CALIBRATIONROOT")) unchecked; if the env var is unset and correctionfilename is non-empty (:38), std::string(nullptr) is UB. (Claude (draft), 2026-12-13)

  ```
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:18:7: note: Assuming the condition is false
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:18:3: note: Taking false branch
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:32:7: note: Assuming field 'hX' is null
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:32:10: note: Left side of '&&' is false
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:38:7: note: Assuming the condition is true
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:38:3: note: Taking true branch
      calibrations/tpc/fillSpaceChargeMaps/Shifter.cc:42:39: note: The parameter must not be null
  ```


## calibrations/tpc/generator

not done: 15 hits without a verdict

15 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:35:06+00:00

### needs a verdict

- `calibrations/tpc/generator/AnnularFieldSim.cc:2838:14`, `calibrations/tpc/generator/AnnularFieldSim.cc:2859:14`, `calibrations/tpc/generator/AnnularFieldSim.cc:2921:39`, `calibrations/tpc/generator/AnnularFieldSim.cc:2947:14`, `calibrations/tpc/generator/AnnularFieldSim.cc:2951:12` `clang-analyzer-core.NullDereference`: Dereference of null pointer (loaded from variable 'success')
  - draft by Claude (draft): real: swimToInSteps (:2791-2793) passes success=nullptr (goodToStep may be null too); out-of-bounds zdest with no twin hits unguarded *goodToStep/*success at :2837-2838. (Claude (draft), 2026-12-13)

  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: Assuming 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: Assuming 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2838:14: note: Dereference of null pointer (loaded from variable 'success')
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: Assuming 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:7: note: Assuming 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2859:14: note: Dereference of null pointer (loaded from variable 'success')
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: Assuming 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:7: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:19: note: Assuming 'i' is < 'integernumbersteps'
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:3: note: Loop condition is true.  Entering loop body
      calibrations/tpc/generator/AnnularFieldSim.cc:2914:9: note: Assuming the condition is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2914:67: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2919:13: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2919:7: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2921:39: note: Dereference of null pointer (loaded from variable 'success')
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: Assuming 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:7: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:19: note: Assuming 'i' is >= 'integernumbersteps'
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:3: note: Loop condition is false. Execution continues on line 2944
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:7: note: Assuming the condition is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:65: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2947:14: note: Dereference of null pointer (loaded from variable 'success')
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: Assuming 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: 'zBound' is equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:9: note: Assuming field 'hasTwin' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2817:5: note: Taking true branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:11: note: 'zBound' is equal to InBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2820:30: note: Left side of '||' is true
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:87: note: Passing null pointer value via 6th parameter 'success'
      calibrations/tpc/generator/AnnularFieldSim.cc:2823:16: note: Calling 'AnnularFieldSim::GetTotalDistortion'
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:7: note: 'success' is null
      calibrations/tpc/generator/AnnularFieldSim.cc:2811:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2815:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2841:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:7: note: Assuming 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2847:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:7: note: Assuming 'zBound' is not equal to OnLowEdge
      calibrations/tpc/generator/AnnularFieldSim.cc:2862:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:7: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2875:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:19: note: Assuming 'i' is >= 'integernumbersteps'
      calibrations/tpc/generator/AnnularFieldSim.cc:2912:3: note: Loop condition is false. Execution continues on line 2944
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:7: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:7: note: Left side of '||' is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:68: note: Assuming the condition is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:7: note: Left side of '||' is false
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:145: note: 'zBound' is not equal to OutOfBounds
      calibrations/tpc/generator/AnnularFieldSim.cc:2944:3: note: Taking false branch
      calibrations/tpc/generator/AnnularFieldSim.cc:2951:12: note: Dereference of null pointer (loaded from variable 'success')
  ```


## calibrations/tpc/tpcchannelmasking

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:35:21+00:00

## calibrations/tracking/NNScaleMap

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:35:38+00:00

## calibrations/xingshift

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:35:58+00:00

## generators/FermiMotionAfterburner

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:36:03+00:00

## generators/HIJINGFlipAfterburner

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:36:07+00:00

## generators/Herwig/HepMCTrigger

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:36:17+00:00

## generators/PHHerwig7

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:36:47+00:00

## generators/PHJewel

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:37:06+00:00

## generators/PHPythia8

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:37:35+00:00

## generators/ReactionPlaneAfterburner

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:37:41+00:00

## generators/flowAfterburner

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:37:55+00:00

## generators/phhepmc

not done: 3 hits without a verdict

3 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:38:26+00:00

## generators/sHijing

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:38:40+00:00

## generators/sphstarlight

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:38:49+00:00

## offline/QA/Calorimeters

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:39:22+00:00

## offline/QA/Calorimeters/caloTreeGen

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:39:32+00:00

## offline/QA/EventDisplay

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:39:51+00:00

## offline/QA/Global

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:40:22+00:00

## offline/QA/Intt

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:40:56+00:00

### needs a verdict

- `offline/QA/Intt/InttMixupQA.cc:353:9`, `offline/QA/Intt/InttMixupQA.cc:417:7` `clang-analyzer-core.uninitialized.Assign`: The expression is an uninitialized value. The computed value will also be garbage
  - draft by Claude (draft): unsure: nhit_fx is zero-initialized (:318), so the claim is wrong; but fnum=get_packetid()-3001 (:330) is never range-checked before nhit_fx[fnum]++ (:353), out of bounds if the packet id is outside 3001-3008. (Claude (draft), 2026-12-13)

  ```
      offline/QA/Intt/InttMixupQA.cc:252:7: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:252:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:279:8: note: 'inttcont' is non-null
      offline/QA/Intt/InttMixupQA.cc:279:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:289:34: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:289:33: note: '?' condition is false
      offline/QA/Intt/InttMixupQA.cc:297:7: note: Assuming field 'ievent_' is not equal to 1
      offline/QA/Intt/InttMixupQA.cc:297:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:306:8: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:306:27: note: Left side of '&&' is false
      offline/QA/Intt/InttMixupQA.cc:306:49: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:306:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:312:7: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:312:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:326:19: note: Assuming 'i' is < 'nhits'
      offline/QA/Intt/InttMixupQA.cc:326:3: note: Loop condition is true.  Entering loop body
      offline/QA/Intt/InttMixupQA.cc:330:5: note: 'fnum' initialized to 2147480646
      offline/QA/Intt/InttMixupQA.cc:341:5: note: Taking true branch
      offline/QA/Intt/InttMixupQA.cc:344:11: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:344:7: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:353:9: note: The expression is an uninitialized value. The computed value will also be garbage
  ```


  ```
      offline/QA/Intt/InttMixupQA.cc:252:7: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:252:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:279:8: note: 'inttcont' is non-null
      offline/QA/Intt/InttMixupQA.cc:279:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:289:34: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:289:33: note: '?' condition is false
      offline/QA/Intt/InttMixupQA.cc:297:7: note: Assuming field 'ievent_' is not equal to 1
      offline/QA/Intt/InttMixupQA.cc:297:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:306:8: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:306:27: note: Left side of '&&' is false
      offline/QA/Intt/InttMixupQA.cc:306:49: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:306:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:312:7: note: Assuming the condition is false
      offline/QA/Intt/InttMixupQA.cc:312:3: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:326:19: note: Assuming 'i' is < 'nhits'
      offline/QA/Intt/InttMixupQA.cc:326:3: note: Loop condition is true.  Entering loop body
      offline/QA/Intt/InttMixupQA.cc:330:5: note: 'fnum' initialized to 2147480646
      offline/QA/Intt/InttMixupQA.cc:341:5: note: Taking false branch
      offline/QA/Intt/InttMixupQA.cc:417:7: note: The expression is an uninitialized value. The computed value will also be garbage
  ```


## offline/QA/Jet

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:41:41+00:00

## offline/QA/KFParticle

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:42:04+00:00

## offline/QA/Mvtx

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:42:19+00:00

## offline/QA/MvtxMatchingEfficiencyWithShapes

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:42:54+00:00

## offline/QA/SimulationModules

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:43:57+00:00

## offline/QA/Tpc

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:44:20+00:00

## offline/QA/Tracking

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:45:19+00:00

## offline/QA/Trigger

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:45:33+00:00

## offline/database/PHParameter

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:46:00+00:00

## offline/database/cdbobjects

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:46:38+00:00

## offline/database/pdbcal/base

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:46:50+00:00

## offline/database/rundb

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:47:02+00:00

## offline/database/sphenixnpc

not done: 1 built files failed to compile

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:47:11+00:00
failed to compile: `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/nopayloadclient/curlwrapper.hpp`

## offline/database/sphenixodbc

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:47:25+00:00

## offline/framework/ffamodules

not done: 1 built files failed to compile

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:47:35+00:00
failed to compile: `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/nopayloadclient/curlwrapper.hpp`

## offline/framework/ffaobjects

not done: 4 hits without a verdict

4 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:47:45+00:00

## offline/framework/ffarawmodules

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:48:02+00:00

## offline/framework/ffarawobjects

not done: 29 hits without a verdict

29 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:48:28+00:00

## offline/framework/frog

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:48:39+00:00

## offline/framework/fun4all

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:49:42+00:00

## offline/framework/fun4allraw

not done: 4 hits without a verdict

4 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:51:10+00:00

## offline/framework/fun4allutils

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:51:16+00:00

## offline/framework/phool

not done: 7 hits without a verdict

7 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:51:54+00:00

## offline/framework/phoolraw

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:51:59+00:00

## offline/packages/CaloBase

not done: 17 hits without a verdict

17 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:52:30+00:00

### needs a verdict

- `offline/packages/CaloBase/RawTowerGeomContainerv1.cc:18:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawTowerGeomContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): unsure: RawTowerGeomContainer_Cylinderv1 override Reset: the call in RawTowerGeomContainerv1's destruction never reaches them (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerGeomContainerv1.cc:18:3: note: Call to virtual method 'RawTowerGeomContainerv1::Reset' during destruction bypasses virtual dispatch
  ```


## offline/packages/CaloEmbedding

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:52:46+00:00

## offline/packages/CaloReco

not done: 8 hits without a verdict

8 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:53:50+00:00

## offline/packages/ClusterIso

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:53:59+00:00

## offline/packages/HFTrackEfficiency

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:54:28+00:00

## offline/packages/KFParticle_sPHENIX

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:55:20+00:00

## offline/packages/NodeDump

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:56:30+00:00

## offline/packages/PHField

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:57:10+00:00

## offline/packages/PHGarfield

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:57:39+00:00

## offline/packages/PHGenFitPkg/GenFitExp

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:57:43+00:00

## offline/packages/PHGenFitPkg/PHGenFit

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:57:54+00:00

## offline/packages/PHGeometry

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:04+00:00

## offline/packages/QAUtils

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:10+00:00

## offline/packages/ResonanceJetTagging

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:26+00:00

## offline/packages/Skimmers/CaloPacket

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:39+00:00

## offline/packages/Skimmers/CaloStatusSkimmer

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:48+00:00

## offline/packages/Skimmers/Jets

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:58:56+00:00

## offline/packages/Skimmers/Trigger

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:59:01+00:00

## offline/packages/TPCHitTrackDisplay

not done: 7 hits without a verdict

7 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:59:18+00:00

## offline/packages/TpcConditions

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:59:32+00:00

## offline/packages/TpcLineLaserDiode

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T22:59:43+00:00

## offline/packages/TrackerMillepedeAlignment

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:00:33+00:00

## offline/packages/TrackingDiagnostics

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:01:42+00:00

## offline/packages/TruthNeutralMesonFinder

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:01:57+00:00

## offline/packages/bcolumicount

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:02:11+00:00

## offline/packages/caloTreeGen

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:02:21+00:00

## offline/packages/calovtxreco

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:02:42+00:00

## offline/packages/centrality

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:02:55+00:00

## offline/packages/compressor

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:03:01+00:00

## offline/packages/decayfinder

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:03:34+00:00

## offline/packages/epd

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:03:47+00:00

## offline/packages/eventplaneinfo

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:04:03+00:00

## offline/packages/globalvertex

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:04:26+00:00

## offline/packages/intt

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:05:03+00:00

## offline/packages/jetbackground

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:05:26+00:00

## offline/packages/jetbase

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:06:04+00:00
not built: `offline/packages/jetbase/SubjetIndices.cc`, `offline/packages/jetbase/SubjetIndicesv1.cc`

## offline/packages/mbd

not done: 2 built files failed to compile; 4 hits without a verdict

4 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:06:37+00:00
failed to compile: `offline/packages/mbd/MbdEvent.cc`, `offline/packages/mbd/MbdReco.cc`

## offline/packages/metadata

not done: 1 built files failed to compile

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:06:51+00:00
failed to compile: `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/nopayloadclient/curlwrapper.hpp`

## offline/packages/micromegas

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:07:11+00:00

## offline/packages/mvtx

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:07:39+00:00

## offline/packages/particleflow

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:07:50+00:00

## offline/packages/rawtodst

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:08:00+00:00

## offline/packages/tpc

not done: 6 hits without a verdict

6 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:16:04+00:00

## offline/packages/tpccalib

not done: 3 hits without a verdict

3 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:16:59+00:00

## offline/packages/tpctrackreco

not done: 19 hits without a verdict

19 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:17:51+00:00

## offline/packages/trackbase

not done: 20 hits without a verdict

20 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:20:06+00:00
not built: `offline/packages/trackbase/TrackFittingAlgorithmFunctionsGsf.cc`
failed to compile: `offline/packages/trackbase/ActsGsfTrackFittingAlgorithm.h`, `offline/packages/trackbase/TrackFittingAlgorithmFunctionsGsf.cc`

## offline/packages/trackbase_historic

not done: 28 hits without a verdict

28 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:21:26+00:00

## offline/packages/trackreco

not done: 16 hits without a verdict

16 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:26:42+00:00
not built: `offline/packages/trackreco/AssocInfoContainer.cc`, `offline/packages/trackreco/AssocInfoContainerv1.cc`, `offline/packages/trackreco/PHActsGSF.cc`, `offline/packages/trackreco/PHTrackSetCopyMerging.cc`
failed to compile: `offline/packages/trackbase/ActsGsfTrackFittingAlgorithm.h`

## offline/packages/trigger

not done: 1 hits without a verdict

1 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:27:20+00:00

## offline/packages/uspin

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:27:53+00:00

## offline/packages/zdcinfo

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:28:08+00:00

## simulation/g4simulation/g4bbc

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:28:17+00:00

## simulation/g4simulation/g4calo

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:28:46+00:00

## simulation/g4simulation/g4centrality

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:29:14+00:00

## simulation/g4simulation/g4chimney

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:29:43+00:00

## simulation/g4simulation/g4decayer

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:30:21+00:00

## simulation/g4simulation/g4detectors

not done: 32 hits without a verdict

32 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:33:29+00:00

### needs a verdict

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv1.cc:23:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv1::SetDefault' during construction bypasses virtual dispatch
  - draft by rule (draft): unsure: PHG4CylinderGeom_Spacalv2, PHG4CylinderGeom_Spacalv3 override SetDefault: the call in PHG4CylinderGeom_Spacalv1's construction never reaches them (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv1.cc:23:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv1::SetDefault' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv2.cc:25:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv2::SetDefault' during construction bypasses virtual dispatch
  - draft by rule (draft): unsure: PHG4CylinderGeom_Spacalv3 override SetDefault: the call in PHG4CylinderGeom_Spacalv2's construction never reaches them (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv2.cc:25:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv2::SetDefault' during construction bypasses virtual dispatch
  ```


## simulation/g4simulation/g4epd

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:33:43+00:00

## simulation/g4simulation/g4eval

not done: 9 hits without a verdict

9 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:36:13+00:00
not built: `simulation/g4simulation/g4eval/FillTruthRecoMatchTree.cc`, `simulation/g4simulation/g4eval/g4evaltools.cc`

## simulation/g4simulation/g4gdml

not done: 4 hits without a verdict

4 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:36:34+00:00

## simulation/g4simulation/g4histos

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:36:51+00:00

### needs a verdict

- `simulation/g4simulation/g4histos/G4CellNtuple.cc:97:17`, `simulation/g4simulation/g4histos/G4CellNtuple.cc:104:17` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): real: cellgeom = GetLayerCellGeom(layer) (:90) returns nullptr for a layer missing from the container (PHG4TpcCylinderGeomContainer.cc:58-59); :97 derefs it unchecked. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4histos/G4CellNtuple.cc:57:46: note: Calling 'getClass<PHG4TpcCylinderGeomContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:30:7: note: Taking true branch
      offline/framework/phool/getClass.h:32:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      simulation/g4simulation/g4histos/G4CellNtuple.cc:57:46: note: Returning from 'getClass<PHG4TpcCylinderGeomContainer>'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:58:10: note: 'cellgeos' is non-null
      simulation/g4simulation/g4histos/G4CellNtuple.cc:58:5: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:63:32: note: Calling 'getClass<PHG4CellContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:30:7: note: Taking true branch
      offline/framework/phool/getClass.h:32:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      simulation/g4simulation/g4histos/G4CellNtuple.cc:63:32: note: Returning from 'getClass<PHG4CellContainer>'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:64:9: note: 'cells' is non-null
      simulation/g4simulation/g4histos/G4CellNtuple.cc:64:5: note: Taking true branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:67:7: note: 'cellgeom' initialized to a null pointer value
      simulation/g4simulation/g4histos/G4CellNtuple.cc:73:7: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4histos/G4CellNtuple.cc:77:13: note: Assuming the condition is false
      simulation/g4simulation/g4histos/G4CellNtuple.cc:77:9: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:88:13: note: Assuming 'layer' is equal to 'previouslayer'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:88:9: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:93:13: note: Assuming the condition is true
      simulation/g4simulation/g4histos/G4CellNtuple.cc:93:9: note: Taking true branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:97:17: note: Called C++ object pointer is null
  ```


  ```
      simulation/g4simulation/g4histos/G4CellNtuple.cc:57:46: note: Calling 'getClass<PHG4TpcCylinderGeomContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is null
      offline/framework/phool/getClass.h:30:7: note: Taking false branch
      offline/framework/phool/getClass.h:42:9: note: 'IONode' is non-null
      offline/framework/phool/getClass.h:42:5: note: Taking true branch
      offline/framework/phool/getClass.h:45:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:45:7: note: Taking false branch
      offline/framework/phool/getClass.h:51:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      simulation/g4simulation/g4histos/G4CellNtuple.cc:57:46: note: Returning from 'getClass<PHG4TpcCylinderGeomContainer>'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:58:10: note: 'cellgeos' is non-null
      simulation/g4simulation/g4histos/G4CellNtuple.cc:58:5: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:63:32: note: Calling 'getClass<PHG4CellContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:30:7: note: Taking true branch
      offline/framework/phool/getClass.h:32:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      simulation/g4simulation/g4histos/G4CellNtuple.cc:63:32: note: Returning from 'getClass<PHG4CellContainer>'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:64:9: note: 'cells' is non-null
      simulation/g4simulation/g4histos/G4CellNtuple.cc:64:5: note: Taking true branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:67:7: note: 'cellgeom' initialized to a null pointer value
      simulation/g4simulation/g4histos/G4CellNtuple.cc:73:7: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4histos/G4CellNtuple.cc:77:13: note: Assuming the condition is false
      simulation/g4simulation/g4histos/G4CellNtuple.cc:77:9: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:88:13: note: Assuming 'layer' is equal to 'previouslayer'
      simulation/g4simulation/g4histos/G4CellNtuple.cc:88:9: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:93:13: note: Assuming the condition is false
      simulation/g4simulation/g4histos/G4CellNtuple.cc:93:9: note: Taking false branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:100:18: note: Assuming the condition is true
      simulation/g4simulation/g4histos/G4CellNtuple.cc:100:14: note: Taking true branch
      simulation/g4simulation/g4histos/G4CellNtuple.cc:104:17: note: Called C++ object pointer is null
  ```


## simulation/g4simulation/g4ihcal

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:37:08+00:00

## simulation/g4simulation/g4intt

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:37:36+00:00

## simulation/g4simulation/g4jets

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:37:52+00:00

## simulation/g4simulation/g4main

not done: 95 hits without a verdict

95 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:39:21+00:00
not built: `simulation/g4simulation/g4main/ReadEICFiles.cc`

## simulation/g4simulation/g4micromegas

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:39:41+00:00

## simulation/g4simulation/g4mvtx

not done: 8 hits without a verdict

8 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:40:15+00:00

## simulation/g4simulation/g4ohcal

not done: 2 hits without a verdict

2 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:40:33+00:00

## simulation/g4simulation/g4tpc

not done: 16 hits without a verdict

16 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:41:22+00:00

## simulation/g4simulation/g4trackfastsim

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:41:46+00:00

## simulation/g4simulation/g4tracking

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:42:02+00:00

## simulation/g4simulation/g4vertex

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:42:11+00:00

## simulation/g4simulation/g4waveformsim

done

0 hits; 8 blind spots (see Blind spots); run 2026-12-13T23:42:27+00:00

## Outside coresoftware

Hits in release headers, per package: no verdict until plan A.

### calibrations/framework/fun4cal

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/include/odbc++/types.h:729:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Timestamp::setTime' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      calibrations/framework/fun4cal/Fun4CalServer.cc:1738:19: note: Calling constructor for 'Timestamp'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/include/odbc++/types.h:729:7: note: Call to virtual method 'Timestamp::setTime' during construction bypasses virtual dispatch
  ```


### generators/Herwig/HepMCTrigger

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:34:7: note: Assuming the condition is false
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:34:3: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:43:8: note: 'phg' is non-null
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:43:3: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:47:3: note: Loop condition is true.  Entering loop body
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:50:9: note: Assuming 'hepev' is non-null
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:50:5: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:55:9: note: Assuming 'ev' is non-null
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:55:5: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:59:29: note: Calling 'HepMCJetTrigger::isGoodEvent'
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:75:7: note: Assuming field 'threshold' is not equal to 0
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:75:3: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:79:48: note: Calling 'HepMCJetTrigger::findAllJets'
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:94:3: note: Loop condition is false. Execution continues on line 109
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:109:7: note: Assuming the condition is false
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:109:3: note: Taking false branch
      generators/Herwig/HepMCTrigger/HepMCJetTrigger.cc:113:34: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### generators/PHHerwig7

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      generators/PHHerwig7/PHHerwig7JetTrigger.cc:33:7: note: Assuming the condition is false
      generators/PHHerwig7/PHHerwig7JetTrigger.cc:33:3: note: Taking false branch
      generators/PHHerwig7/PHHerwig7JetTrigger.cc:41:3: note: Loop condition is false. Execution continues on line 74
      generators/PHHerwig7/PHHerwig7JetTrigger.cc:75:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### generators/PHJewel

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      generators/PHJewel/PHJewelJetTrigger.cc:25:3: note: Loop condition is false. Execution continues on line 41
      generators/PHJewel/PHJewelJetTrigger.cc:41:7: note: Assuming the condition is true
      generators/PHJewel/PHJewelJetTrigger.cc:41:3: note: Taking true branch
      generators/PHJewel/PHJewelJetTrigger.cc:44:30: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### generators/PHPythia8

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      generators/PHPythia8/PHPy8JetTrigger.cc:39:7: note: Assuming the condition is false
      generators/PHPythia8/PHPy8JetTrigger.cc:39:3: note: Taking false branch
      generators/PHPythia8/PHPy8JetTrigger.cc:47:19: note: Assuming the condition is false
      generators/PHPythia8/PHPy8JetTrigger.cc:47:3: note: Loop condition is false. Execution continues on line 85
      generators/PHPythia8/PHPy8JetTrigger.cc:86:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### offline/framework/phool

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:137:25`, `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:141:17` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential memory leak
  - outside coresoftware, waits for plan A

  ```
    path 1 of 2:
      offline/framework/phool/PHNodeIterator.cc:98:7: note: Assuming the condition is false
      offline/framework/phool/PHNodeIterator.cc:98:3: note: Taking false branch
      offline/framework/phool/PHNodeIterator.cc:108:5: note: Calling 'split<std::vector<std::basic_string<char>>, const std::basic_string<char> &, boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Calling 'token_finder<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:20: note: Calling constructor for 'token_finderF<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/finder.hpp:554:25: note: Calling copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:116:21: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:125:44: note: Memory is allocated
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/finder.hpp:554:25: note: Returning from copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:20: note: Returning from constructor for 'token_finderF<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Returned allocated memory
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:51: note: Calling '~is_any_ofF'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:137:25: note: Potential memory leak
    path 2 of 2:
      offline/framework/phool/PHNodeIOManager.cc:612:7: note: Assuming the condition is false
      offline/framework/phool/PHNodeIOManager.cc:612:3: note: Taking false branch
      offline/framework/phool/PHNodeIOManager.cc:620:5: note: Calling 'split<std::vector<std::basic_string<char>>, const std::basic_string<char> &, boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Calling 'token_finder<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:20: note: Calling constructor for 'token_finderF<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/finder.hpp:554:25: note: Calling copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:116:21: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:125:44: note: Memory is allocated
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/finder.hpp:554:25: note: Returning from copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:20: note: Returning from constructor for 'token_finderF<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Returned allocated memory
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:51: note: Calling '~is_any_ofF'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:137:25: note: Potential memory leak
  ```


  ```
    path 1 of 2:
      offline/framework/phool/PHNodeIterator.cc:98:7: note: Assuming the condition is false
      offline/framework/phool/PHNodeIterator.cc:98:3: note: Taking false branch
      offline/framework/phool/PHNodeIterator.cc:108:5: note: Calling 'split<std::vector<std::basic_string<char>>, const std::basic_string<char> &, boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Calling 'token_finder<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Calling copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:116:21: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:125:44: note: Memory is allocated
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Returning from copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Calling '~is_any_ofF'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:137:51: note: Left side of '&&' is false
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:141:17: note: Potential memory leak
    path 2 of 2:
      offline/framework/phool/PHNodeIOManager.cc:612:7: note: Assuming the condition is false
      offline/framework/phool/PHNodeIOManager.cc:612:3: note: Taking false branch
      offline/framework/phool/PHNodeIOManager.cc:620:5: note: Calling 'split<std::vector<std::basic_string<char>>, const std::basic_string<char> &, boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/split.hpp:161:17: note: Calling 'token_finder<boost::algorithm::detail::is_any_ofF<char>>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Calling copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:116:21: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:125:44: note: Memory is allocated
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Returning from copy constructor for 'is_any_ofF<char>'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/finder.hpp:219:55: note: Calling '~is_any_ofF'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:137:51: note: Left side of '&&' is false
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/boost/algorithm/string/detail/classification.hpp:141:17: note: Potential memory leak
  ```


### offline/packages/ResonanceJetTagging

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:168:6: note: Assuming field 'm_nDaughters' is not equal to 0
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:168:3: note: Taking false branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:174:3: note: Control jumps to 'case JPSI:'  at line 187
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:188:14: note: Calling 'ResonanceJetTagging::tagHFHadronic'
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:215:6: note: Assuming field 'm_dorec' is true
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:215:3: note: Taking true branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:218:9: note: 'kfContainer' is non-null
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:218:5: note: Taking false branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:227:30: note: Assuming the condition is true
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:227:5: note: Loop condition is true.  Entering loop body
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:230:11: note: Assuming the condition is true
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:230:7: note: Taking true branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:242:9: note: Calling 'ResonanceJetTagging::findTaggedJets'
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:272:7: note: Assuming field 'm_add_particleflow' is false
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:272:3: note: Taking false branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:277:7: note: Assuming field 'm_add_tracks' is false
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:277:3: note: Taking false branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:282:7: note: Assuming field 'm_add_EMCal_clusters' is false
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:282:7: note: Left side of '||' is false
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:282:31: note: Assuming field 'm_add_HCal_clusters' is false
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:282:3: note: Taking false branch
      offline/packages/ResonanceJetTagging/ResonanceJetTagging.cc:287:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### offline/packages/jetbackground

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
    path 1 of 3:
      offline/packages/jetbackground/FastJetAlgoSub.cc:63:7: note: Assuming field 'verbosity' is <= 1
      offline/packages/jetbackground/FastJetAlgoSub.cc:63:3: note: Taking false branch
      offline/packages/jetbackground/FastJetAlgoSub.cc:70:32: note: Assuming the condition is false
      offline/packages/jetbackground/FastJetAlgoSub.cc:70:3: note: Loop condition is false. Execution continues on line 108
      offline/packages/jetbackground/FastJetAlgoSub.cc:109:7: note: Assuming field 'algo' is equal to ANTIKT
      offline/packages/jetbackground/FastJetAlgoSub.cc:109:3: note: Taking true branch
      offline/packages/jetbackground/FastJetAlgoSub.cc:126:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
    path 2 of 3:
      offline/packages/jetbackground/DetermineTowerRho.cc:85:7: note: Assuming the condition is false
      offline/packages/jetbackground/DetermineTowerRho.cc:85:3: note: Taking false branch
      offline/packages/jetbackground/DetermineTowerRho.cc:102:32: note: Assuming the condition is false
      offline/packages/jetbackground/DetermineTowerRho.cc:102:3: note: Loop condition is false. Execution continues on line 135
      offline/packages/jetbackground/DetermineTowerRho.cc:137:7: note: Assuming field 'm_bkgd_jet_algo' is not equal to ANTIKT
      offline/packages/jetbackground/DetermineTowerRho.cc:137:3: note: Taking false branch
      offline/packages/jetbackground/DetermineTowerRho.cc:141:12: note: Assuming field 'm_bkgd_jet_algo' is equal to KT
      offline/packages/jetbackground/DetermineTowerRho.cc:141:8: note: Taking true branch
      offline/packages/jetbackground/DetermineTowerRho.cc:154:31: note: Assuming the condition is true
      offline/packages/jetbackground/DetermineTowerRho.cc:154:3: note: Loop condition is true.  Entering loop body
      offline/packages/jetbackground/DetermineTowerRho.cc:161:10: note: 'm_eventbackground' is non-null
      offline/packages/jetbackground/DetermineTowerRho.cc:161:5: note: Taking false branch
      offline/packages/jetbackground/DetermineTowerRho.cc:167:10: note: 'm_jet_def' is non-null
      offline/packages/jetbackground/DetermineTowerRho.cc:167:5: note: Taking false branch
      offline/packages/jetbackground/DetermineTowerRho.cc:173:9: note: Assuming 'rho_method' is not equal to AREA
      offline/packages/jetbackground/DetermineTowerRho.cc:173:5: note: Taking false branch
      offline/packages/jetbackground/DetermineTowerRho.cc:255:14: note: Assuming 'rho_method' is equal to MULT
      offline/packages/jetbackground/DetermineTowerRho.cc:255:10: note: Taking true branch
      offline/packages/jetbackground/DetermineTowerRho.cc:258:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
    path 3 of 3:
      offline/packages/jetbackground/DetermineEventRho.cc:83:7: note: Assuming the condition is false
      offline/packages/jetbackground/DetermineEventRho.cc:83:3: note: Taking false branch
      offline/packages/jetbackground/DetermineEventRho.cc:100:32: note: Assuming the condition is false
      offline/packages/jetbackground/DetermineEventRho.cc:100:3: note: Loop condition is false. Execution continues on line 133
      offline/packages/jetbackground/DetermineEventRho.cc:135:7: note: Assuming field 'm_bkgd_jet_algo' is not equal to ANTIKT
      offline/packages/jetbackground/DetermineEventRho.cc:135:3: note: Taking false branch
      offline/packages/jetbackground/DetermineEventRho.cc:139:12: note: Assuming field 'm_bkgd_jet_algo' is equal to KT
      offline/packages/jetbackground/DetermineEventRho.cc:139:8: note: Taking true branch
      offline/packages/jetbackground/DetermineEventRho.cc:152:31: note: Assuming the condition is true
      offline/packages/jetbackground/DetermineEventRho.cc:152:3: note: Loop condition is true.  Entering loop body
      offline/packages/jetbackground/DetermineEventRho.cc:159:10: note: 'm_eventbackground' is non-null
      offline/packages/jetbackground/DetermineEventRho.cc:159:5: note: Taking false branch
      offline/packages/jetbackground/DetermineEventRho.cc:165:10: note: 'm_jet_def' is non-null
      offline/packages/jetbackground/DetermineEventRho.cc:165:5: note: Taking false branch
      offline/packages/jetbackground/DetermineEventRho.cc:171:9: note: Assuming 'rho_method' is not equal to AREA
      offline/packages/jetbackground/DetermineEventRho.cc:171:5: note: Taking false branch
      offline/packages/jetbackground/DetermineEventRho.cc:253:14: note: Assuming 'rho_method' is equal to MULT
      offline/packages/jetbackground/DetermineEventRho.cc:253:10: note: Taking true branch
      offline/packages/jetbackground/DetermineEventRho.cc:256:28: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### offline/packages/jetbase

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  - outside coresoftware, waits for plan A

  ```
      offline/packages/jetbase/FastJetAlgo.cc:443:19: note: Calling 'FastJetAlgo::cluster_jets'
      offline/packages/jetbase/FastJetAlgo.cc:123:18: note: Calling constructor for 'ClusterSequence'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequence.hh:1018:29: note: Calling constructor for 'ClusterSequenceStructure'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/fastjet/ClusterSequenceStructure.hh:71:5: note: Call to virtual method 'ClusterSequenceStructure::set_associated_cs' during construction bypasses virtual dispatch
  ```


### offline/packages/trackbase

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '10' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:382:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '10' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '12' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:382:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '12' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '13' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:9: note: Assuming field 'use_OF' is false
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:5: note: Taking false branch
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:194:12: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:621:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:382:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '13' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '14' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:382:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '14' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '18' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:9: note: Assuming field 'use_OF' is false
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:5: note: Taking false branch
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:194:12: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:621:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:385:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '18' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '20' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:385:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '20' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '24' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:385:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '24' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '26' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:9: note: Assuming field 'use_OF' is false
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:5: note: Taking false branch
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:194:12: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:621:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:385:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '26' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '28' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:384:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:385:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '28' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '3' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:376:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '3' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '5' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:379:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '5' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '6' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:379:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '6' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '7' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:150:14: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:652:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:9: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:379:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '7' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '9' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:28:13: note: enum declared here
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:9: note: Assuming field 'use_OF' is false
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:189:5: note: Taking false branch
      offline/packages/trackbase/TrackFittingAlgorithmFunctionsKalman.cc:194:12: note: Calling 'KalmanFitter::fit'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:621:12: note: Calling 'KalmanFitter::fit_impl'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:797:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/TrackFitting/KalmanFitter.hpp:812:5: note: Calling 'TrackStateProxy::shareFrom'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:12: note: Left side of '&&' is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:471:5: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxy.hpp:474:27: note: Calling 'TrackStateProxyCommon::getMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/Helpers.hpp:22:39: note: expanded from macro 'ACTS_CHECK_BIT'
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:372:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:375:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:378:5: note: Taking false branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:381:5: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStateProxyCommon.hpp:382:7: note: Calling 'operator|='
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:38:11: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/TrackStatePropMask.hpp:39:1: note: The value '9' provided to the cast expression is not in the valid range of values for 'TrackStatePropMask'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```


### offline/packages/trackreco

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '49152' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:43:12: note: enum declared here
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:7: note: Assuming field 'm_nIteration' is <= 0
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:7: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:215:3: note: Calling 'PHActsSiliconSeeding::runSeeder'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:39: note: Assuming 'strobe' is < field 'm_highStrobeIndex'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:9: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:9: note: Field 'm_seedAnalysis' is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:5: note: Loop condition is false. Execution continues on line 284
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:5: note: Loop condition is false. Execution continues on line 295
      offline/packages/trackreco/PHActsSiliconSeeding.cc:294:9: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1: note: The value '49152' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '49280' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:43:12: note: enum declared here
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:7: note: Assuming field 'm_nIteration' is <= 0
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:7: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:215:3: note: Calling 'PHActsSiliconSeeding::runSeeder'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:39: note: Assuming 'strobe' is < field 'm_highStrobeIndex'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:9: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:9: note: Field 'm_seedAnalysis' is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:5: note: Loop condition is false. Execution continues on line 284
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:5: note: Loop condition is false. Execution continues on line 295
      offline/packages/trackreco/PHActsSiliconSeeding.cc:294:9: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1: note: The value '49280' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '49536' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
  - outside coresoftware, waits for plan A

  ```
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:43:12: note: enum declared here
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:7: note: Assuming field 'm_nIteration' is <= 0
      offline/packages/trackreco/PHActsSiliconSeeding.cc:195:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:7: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:210:3: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:215:3: note: Calling 'PHActsSiliconSeeding::runSeeder'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:39: note: Assuming 'strobe' is < field 'm_highStrobeIndex'
      offline/packages/trackreco/PHActsSiliconSeeding.cc:250:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:9: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:252:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:9: note: Field 'm_seedAnalysis' is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:261:5: note: Taking false branch
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:272:5: note: Loop condition is false. Execution continues on line 284
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:29: note: Assuming the condition is false
      offline/packages/trackreco/PHActsSiliconSeeding.cc:284:5: note: Loop condition is false. Execution continues on line 295
      offline/packages/trackreco/PHActsSiliconSeeding.cc:294:9: note: Calling 'operator|'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1: note: The value '49536' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/Utilities/EnumBitwiseOperators.hpp:15:12: note: expanded from macro 'ACTS_DEFINE_ENUM_BITWISE_OPERATORS'
  ```


### simulation/g4simulation/g4detectors

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:10` `clang-analyzer-cplusplus.NewDelete`: Attempt to delete released memory
  - outside coresoftware, waits for plan A

  ```
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:8: note: Assuming field 'm_doG4Hit' is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:7: note: Left side of '&&' is true
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:24: note: Assuming field 'm_IsBlackHoleFlag' is 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:3: note: Taking true branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:277:12: note: Calling 'PHG4OuterHcalSteppingAction::NoHitSteppingAction'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:172:7: note: Assuming 'whichactive' is not equal to 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:172:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:176:7: note: Assuming field 'm_EnableFieldCheckerFlag' is not equal to 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:176:3: note: Taking true branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:178:5: note: Calling 'PHG4OuterHcalSteppingAction::FieldChecker'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:605:3: note: Assuming 'se' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:605:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:609:7: note: Assuming the condition is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:609:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:621:3: note: Assuming 'h' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:621:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:623:10: note: 'aStep' is non-null
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:623:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:625:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:628:3: note: Assuming 'volume' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:628:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:643:7: note: Assuming the condition is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:643:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:674:1: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:3: note: Memory is released
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Returning from '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Returning; memory was released
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:674:1: note: Returning from '~G4ReferenceCountedHandle'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:178:5: note: Returning; memory was released
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:182:7: note: Assuming 'whichactive' is <= 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:182:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:193:12: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:10: note: Attempt to delete released memory
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:3` `clang-analyzer-cplusplus.NewDelete`: Use of memory after it is freed
  - outside coresoftware, waits for plan A

  ```
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:8: note: Assuming field 'm_doG4Hit' is true
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:275:20: note: Left side of '&&' is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:292:7: note: Assuming 'whichactive' is not equal to 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:292:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:297:7: note: Assuming field 'm_EnableFieldCheckerFlag' is not equal to 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:297:3: note: Taking true branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:299:5: note: Calling 'PHG4OuterHcalSteppingAction::FieldChecker'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:605:3: note: Assuming 'se' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:605:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:609:7: note: Assuming the condition is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:609:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:621:3: note: Assuming 'h' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:621:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:623:10: note: 'aStep' is non-null
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:623:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:625:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:628:3: note: Assuming 'volume' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:628:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:643:7: note: Assuming the condition is false
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:643:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:674:1: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:3: note: Memory is released
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Returning from '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Returning; memory was released
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:674:1: note: Returning from '~G4ReferenceCountedHandle'
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:299:5: note: Returning; memory was released
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:304:7: note: Assuming 'whichactive' is <= 0
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:304:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4OuterHcalSteppingAction.cc:312:16: note: Calling 'G4ReferenceCountedHandle::operator->'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:11: note: '?' condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:3: note: Use of memory after it is freed
  ```


### simulation/g4simulation/g4ohcal

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:10` `clang-analyzer-cplusplus.NewDelete`: Attempt to delete released memory
  - outside coresoftware, waits for plan A

  ```
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:8: note: Assuming field 'm_doG4Hit' is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:7: note: Left side of '&&' is true
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:24: note: Assuming field 'm_IsBlackHoleFlag' is 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:3: note: Taking true branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:327:12: note: Calling 'PHG4OHCalSteppingAction::NoHitSteppingAction'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:206:7: note: Assuming 'whichactive' is not equal to 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:206:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:210:7: note: Assuming field 'm_EnableFieldCheckerFlag' is not equal to 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:210:3: note: Taking true branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:212:5: note: Calling 'PHG4OHCalSteppingAction::FieldChecker'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:664:3: note: Assuming 'se' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:664:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:668:7: note: Assuming the condition is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:668:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:680:3: note: Assuming 'h' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:680:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:682:10: note: 'aStep' is non-null
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:682:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:684:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:687:3: note: Assuming 'volume' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:687:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:702:7: note: Assuming the condition is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:702:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:733:1: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:3: note: Memory is released
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Returning from '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Returning; memory was released
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:733:1: note: Returning from '~G4ReferenceCountedHandle'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:212:5: note: Returning; memory was released
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:217:7: note: Assuming 'whichactive' is <= 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:217:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:229:12: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:10: note: Attempt to delete released memory
  ```

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:3` `clang-analyzer-cplusplus.NewDelete`: Use of memory after it is freed
  - outside coresoftware, waits for plan A

  ```
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:8: note: Assuming field 'm_doG4Hit' is true
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:325:20: note: Left side of '&&' is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:343:7: note: Assuming 'whichactive' is not equal to 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:343:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:348:7: note: Assuming field 'm_EnableFieldCheckerFlag' is not equal to 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:348:3: note: Taking true branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:350:5: note: Calling 'PHG4OHCalSteppingAction::FieldChecker'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:664:3: note: Assuming 'se' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:664:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:668:7: note: Assuming the condition is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:668:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:680:3: note: Assuming 'h' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:680:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:682:10: note: 'aStep' is non-null
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:682:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:684:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:687:3: note: Assuming 'volume' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:687:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:702:7: note: Assuming the condition is false
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:702:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:733:1: note: Calling '~G4ReferenceCountedHandle'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:214:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Calling 'G4CountedObject::Release'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:6: note: Assuming the condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:176:3: note: Taking true branch
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Calling '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:3: note: Memory is released
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:177:5: note: Returning from '~G4CountedObject'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:215:5: note: Returning; memory was released
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:733:1: note: Returning from '~G4ReferenceCountedHandle'
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:350:5: note: Returning; memory was released
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:356:7: note: Assuming 'whichactive' is <= 0
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:356:3: note: Taking false branch
      simulation/g4simulation/g4ohcal/PHG4OHCalSteppingAction.cc:365:16: note: Calling 'G4ReferenceCountedHandle::operator->'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:11: note: '?' condition is true
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:250:3: note: Use of memory after it is freed
  ```


## False alarms

Drafted and confirmed false alarms, per package (drafts still need a verdict).

### calibrations/calorimeter/calo_emc_noisy_tower

- `calibrations/calorimeter/calo_emc_noisy_tower/emcNoisyTowerFinder.cc:214:11` `clang-analyzer-deadcode.DeadStores`: Value stored to 'mean' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      calibrations/calorimeter/calo_emc_noisy_tower/emcNoisyTowerFinder.cc:214:11: note: Value stored to 'mean' during its initialization is never read
  ```

- `calibrations/calorimeter/calo_emc_noisy_tower/emcNoisyTowerFinder.cc:215:11` `clang-analyzer-deadcode.DeadStores`: Value stored to 'std' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      calibrations/calorimeter/calo_emc_noisy_tower/emcNoisyTowerFinder.cc:215:11: note: Value stored to 'std' during its initialization is never read
  ```


### calibrations/tpc/fillDigitalCurrentMaps

- `calibrations/tpc/fillDigitalCurrentMaps/readDigitalCurrents.cc:500:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'w_ibf' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      calibrations/tpc/fillDigitalCurrentMaps/readDigitalCurrents.cc:500:9: note: Value stored to 'w_ibf' is never read
  ```


### calibrations/tpc/generator

- `calibrations/tpc/generator/AnnularFieldSim.cc:3569:5`, `calibrations/tpc/generator/AnnularFieldSim.cc:3571:3`, `calibrations/tpc/generator/AnnularFieldSim.cc:3633:5`, `calibrations/tpc/generator/AnnularFieldSim.cc:3635:3`, `calibrations/tpc/generator/AnnularFieldSim.cc:4101:5`, `calibrations/tpc/generator/AnnularFieldSim.cc:4103:3`, `calibrations/tpc/generator/AnnularFieldSim.cc:4159:5`, `calibrations/tpc/generator/AnnularFieldSim.cc:4161:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'texpos' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:3569:5: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:3571:3: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:3633:5: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:3635:3: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:4101:5: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:4103:3: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:4159:5: note: Value stored to 'texpos' is never read
  ```


  ```
      calibrations/tpc/generator/AnnularFieldSim.cc:4161:3: note: Value stored to 'texpos' is never read
  ```

- `calibrations/tpc/generator/Rossegger.cc:166:9`, `calibrations/tpc/generator/Rossegger.cc:234:7` `clang-analyzer-security.FloatLoopCounter`: Variable 'r' with floating point type 'double' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      calibrations/tpc/generator/Rossegger.cc:166:9: note: Variable 'r' with floating point type 'double' should not be used as a loop counter
  ```


  ```
      calibrations/tpc/generator/Rossegger.cc:234:7: note: Variable 'r' with floating point type 'double' should not be used as a loop counter
  ```


### generators/phhepmc

- `generators/phhepmc/Fun4AllHepMCInputManager.cc:68:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Fun4AllHepMCInputManager::fileclose' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below Fun4AllHepMCInputManager (Fun4AllHepMCPileupInputManager) don't override fileclose: the call runs Fun4AllHepMCInputManager::fileclose (rule (draft), 2026-12-13)

  ```
      generators/phhepmc/Fun4AllHepMCInputManager.cc:68:3: note: Call to virtual method 'Fun4AllHepMCInputManager::fileclose' during destruction bypasses virtual dispatch
  ```

- `generators/phhepmc/Fun4AllOscarInputManager.cc:79:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Fun4AllOscarInputManager::fileclose' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Fun4AllOscarInputManager: the call in its destruction runs Fun4AllOscarInputManager::fileclose, as intended (rule (draft), 2026-12-13)

  ```
      generators/phhepmc/Fun4AllOscarInputManager.cc:79:3: note: Call to virtual method 'Fun4AllOscarInputManager::fileclose' during destruction bypasses virtual dispatch
  ```

- `generators/phhepmc/PHHepMCGenEventMap.cc:33:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHHepMCGenEventMap::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHHepMCGenEventMap: the call in its destruction runs PHHepMCGenEventMap::Reset, as intended (rule (draft), 2026-12-13)

  ```
      generators/phhepmc/PHHepMCGenEventMap.cc:33:3: note: Call to virtual method 'PHHepMCGenEventMap::Reset' during destruction bypasses virtual dispatch
  ```


### offline/QA/KFParticle

- `offline/QA/KFParticle/QAKFParticle.cc:75:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'lower' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/QA/KFParticle/QAKFParticle.cc:75:9: note: Value stored to 'lower' is never read
  ```


### offline/QA/SimulationModules

- `offline/QA/SimulationModules/QAG4SimulationVertex.cc:373:15` `clang-analyzer-deadcode.DeadStores`: Value stored to 'found_id' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/QA/SimulationModules/QAG4SimulationVertex.cc:373:15: note: Value stored to 'found_id' is never read
  ```

- `offline/QA/SimulationModules/QAG4SimulationVertex.cc:336:13` `clang-analyzer-deadcode.DeadStores`: Value stored to 'gntracks' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/QA/SimulationModules/QAG4SimulationVertex.cc:336:13: note: Value stored to 'gntracks' during its initialization is never read
  ```


### offline/framework/ffaobjects

- `offline/framework/ffaobjects/SyncObjectv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SyncObjectv1::EventCounter' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SyncObjectv1: the call in its construction runs SyncObjectv1::EventCounter, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffaobjects/SyncObjectv1.cc:5:3: note: Call to virtual method 'SyncObjectv1::EventCounter' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffaobjects/SyncObjectv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SyncObjectv1::EventNumber' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SyncObjectv1: the call in its construction runs SyncObjectv1::EventNumber, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffaobjects/SyncObjectv1.cc:6:3: note: Call to virtual method 'SyncObjectv1::EventNumber' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffaobjects/SyncObjectv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SyncObjectv1::RunNumber' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SyncObjectv1: the call in its construction runs SyncObjectv1::RunNumber, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffaobjects/SyncObjectv1.cc:7:3: note: Call to virtual method 'SyncObjectv1::RunNumber' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffaobjects/SyncObjectv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SyncObjectv1::SegmentNumber' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SyncObjectv1: the call in its construction runs SyncObjectv1::SegmentNumber, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffaobjects/SyncObjectv1.cc:8:3: note: Call to virtual method 'SyncObjectv1::SegmentNumber' during construction bypasses virtual dispatch
  ```


### offline/framework/ffarawobjects

- `offline/framework/ffarawobjects/Gl1RawHitv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Gl1RawHitv1::set_bco' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below Gl1RawHitv1 (Gl1RawHitv2) don't override set_bco: the call runs Gl1RawHitv1::set_bco (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/Gl1RawHitv1.cc:5:3: note: Call to virtual method 'Gl1RawHitv1::set_bco' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/Gl1RawHitv2.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Gl1RawHitv2::setEvtSequence' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Gl1RawHitv2: the call in its construction runs Gl1RawHitv2::setEvtSequence, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/Gl1RawHitv2.cc:6:3: note: Call to virtual method 'Gl1RawHitv2::setEvtSequence' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:12:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_FPHX_BCO' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_FPHX_BCO: the call runs InttRawHitv1::set_FPHX_BCO (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:12:3: note: Call to virtual method 'InttRawHitv1::set_FPHX_BCO' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_adc' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_adc: the call runs InttRawHitv1::set_adc (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:11:3: note: Call to virtual method 'InttRawHitv1::set_adc' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:15:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_amplitude' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_amplitude: the call runs InttRawHitv1::set_amplitude (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:15:3: note: Call to virtual method 'InttRawHitv1::set_amplitude' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_bco' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_bco: the call runs InttRawHitv1::set_bco (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:5:3: note: Call to virtual method 'InttRawHitv1::set_bco' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:9:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_channel_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_channel_id: the call runs InttRawHitv1::set_channel_id (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:9:3: note: Call to virtual method 'InttRawHitv1::set_channel_id' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:10:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_chip_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_chip_id: the call runs InttRawHitv1::set_chip_id (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:10:3: note: Call to virtual method 'InttRawHitv1::set_chip_id' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_fee' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_fee: the call runs InttRawHitv1::set_fee (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:8:3: note: Call to virtual method 'InttRawHitv1::set_fee' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:13:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_full_FPHX' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_full_FPHX: the call runs InttRawHitv1::set_full_FPHX (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:13:3: note: Call to virtual method 'InttRawHitv1::set_full_FPHX' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:14:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_full_ROC' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_full_ROC: the call runs InttRawHitv1::set_full_ROC (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:14:3: note: Call to virtual method 'InttRawHitv1::set_full_ROC' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_packetid' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_packetid: the call runs InttRawHitv1::set_packetid (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:6:3: note: Call to virtual method 'InttRawHitv1::set_packetid' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/InttRawHitv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'InttRawHitv1::set_word' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below InttRawHitv1 (InttRawHitv2) don't override set_word: the call runs InttRawHitv1::set_word (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/InttRawHitv1.cc:7:3: note: Call to virtual method 'InttRawHitv1::set_word' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxFeeIdInfov1::set_bco' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxFeeIdInfov1: the call in its construction runs MvtxFeeIdInfov1::set_bco, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:7:3: note: Call to virtual method 'MvtxFeeIdInfov1::set_bco' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxFeeIdInfov1::set_detField' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxFeeIdInfov1: the call in its construction runs MvtxFeeIdInfov1::set_detField, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:6:3: note: Call to virtual method 'MvtxFeeIdInfov1::set_detField' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxFeeIdInfov1::set_feeId' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxFeeIdInfov1: the call in its construction runs MvtxFeeIdInfov1::set_feeId, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxFeeIdInfov1.cc:5:3: note: Call to virtual method 'MvtxFeeIdInfov1::set_feeId' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_bco' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_bco, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:5:3: note: Call to virtual method 'MvtxRawHitv1::set_bco' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_chip_bc' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_chip_bc, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:7:3: note: Call to virtual method 'MvtxRawHitv1::set_chip_bc' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:10:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_chip_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_chip_id, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:10:3: note: Call to virtual method 'MvtxRawHitv1::set_chip_id' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:12:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_col' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_col, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:12:3: note: Call to virtual method 'MvtxRawHitv1::set_col' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_layer_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_layer_id, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:8:3: note: Call to virtual method 'MvtxRawHitv1::set_layer_id' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_row' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_row, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:11:3: note: Call to virtual method 'MvtxRawHitv1::set_row' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:9:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_stave_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_stave_id, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:9:3: note: Call to virtual method 'MvtxRawHitv1::set_stave_id' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/MvtxRawHitv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'MvtxRawHitv1::set_strobe_bc' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from MvtxRawHitv1: the call in its construction runs MvtxRawHitv1::set_strobe_bc, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/MvtxRawHitv1.cc:6:3: note: Call to virtual method 'MvtxRawHitv1::set_strobe_bc' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/OfflinePacketv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'OfflinePacketv1::setBCO' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below OfflinePacketv1 (CaloPacket, CaloPacketv1, Gl1Packet, Gl1Packetv1, Gl1Packetv2, Gl1Packetv3, LL1Packet, LL1Packetv1) don't override setBCO: the call runs OfflinePacketv1::setBCO (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/OfflinePacketv1.cc:8:3: note: Call to virtual method 'OfflinePacketv1::setBCO' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/OfflinePacketv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'OfflinePacketv1::setEvtSequence' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below OfflinePacketv1 (CaloPacket, CaloPacketv1, Gl1Packet, Gl1Packetv1, Gl1Packetv2, Gl1Packetv3, LL1Packet, LL1Packetv1) don't override setEvtSequence: the call runs OfflinePacketv1::setEvtSequence (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/OfflinePacketv1.cc:5:3: note: Call to virtual method 'OfflinePacketv1::setEvtSequence' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/OfflinePacketv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'OfflinePacketv1::setHitFormat' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below OfflinePacketv1 (CaloPacket, CaloPacketv1, Gl1Packet, Gl1Packetv1, Gl1Packetv2, Gl1Packetv3, LL1Packet, LL1Packetv1) don't override setHitFormat: the call runs OfflinePacketv1::setHitFormat (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/OfflinePacketv1.cc:7:3: note: Call to virtual method 'OfflinePacketv1::setHitFormat' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/OfflinePacketv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'OfflinePacketv1::setIdentifier' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below OfflinePacketv1 (CaloPacket, CaloPacketv1, Gl1Packet, Gl1Packetv1, Gl1Packetv2, Gl1Packetv3, LL1Packet, LL1Packetv1) don't override setIdentifier: the call runs OfflinePacketv1::setIdentifier (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/OfflinePacketv1.cc:6:3: note: Call to virtual method 'OfflinePacketv1::setIdentifier' during construction bypasses virtual dispatch
  ```

- `offline/framework/ffarawobjects/OfflinePacketv1.cc:9:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'OfflinePacketv1::setStatus' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below OfflinePacketv1 (CaloPacket, CaloPacketv1, Gl1Packet, Gl1Packetv1, Gl1Packetv2, Gl1Packetv3, LL1Packet, LL1Packetv1) don't override setStatus: the call runs OfflinePacketv1::setStatus (rule (draft), 2026-12-13)

  ```
      offline/framework/ffarawobjects/OfflinePacketv1.cc:9:3: note: Call to virtual method 'OfflinePacketv1::setStatus' during construction bypasses virtual dispatch
  ```


### offline/framework/fun4all

- `offline/framework/fun4all/Fun4AllServer.cc:647:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'eventbad' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/framework/fun4all/Fun4AllServer.cc:647:9: note: Value stored to 'eventbad' is never read
  ```


### offline/framework/fun4allraw

- `offline/framework/fun4allraw/Fun4AllPrdfInputManager.cc:52:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Fun4AllPrdfInputManager::fileclose' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Fun4AllPrdfInputManager: the call in its destruction runs Fun4AllPrdfInputManager::fileclose, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/fun4allraw/Fun4AllPrdfInputManager.cc:50:7: note: Assuming the condition is true
      offline/framework/fun4allraw/Fun4AllPrdfInputManager.cc:50:3: note: Taking true branch
      offline/framework/fun4allraw/Fun4AllPrdfInputManager.cc:52:5: note: Call to virtual method 'Fun4AllPrdfInputManager::fileclose' during destruction bypasses virtual dispatch
  ```

- `offline/framework/fun4allraw/Fun4AllStreamingInputManager.cc:67:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Fun4AllStreamingInputManager::fileclose' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Fun4AllStreamingInputManager: the call in its destruction runs Fun4AllStreamingInputManager::fileclose, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/fun4allraw/Fun4AllStreamingInputManager.cc:65:7: note: Assuming the condition is true
      offline/framework/fun4allraw/Fun4AllStreamingInputManager.cc:65:3: note: Taking true branch
      offline/framework/fun4allraw/Fun4AllStreamingInputManager.cc:67:5: note: Call to virtual method 'Fun4AllStreamingInputManager::fileclose' during destruction bypasses virtual dispatch
  ```

- `offline/framework/fun4allraw/Fun4AllTriggeredInputManager.cc:47:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Fun4AllTriggeredInputManager::fileclose' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Fun4AllTriggeredInputManager: the call in its destruction runs Fun4AllTriggeredInputManager::fileclose, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/fun4allraw/Fun4AllTriggeredInputManager.cc:45:7: note: Assuming the condition is true
      offline/framework/fun4allraw/Fun4AllTriggeredInputManager.cc:45:3: note: Taking true branch
      offline/framework/fun4allraw/Fun4AllTriggeredInputManager.cc:47:5: note: Call to virtual method 'Fun4AllTriggeredInputManager::fileclose' during destruction bypasses virtual dispatch
  ```

- `offline/framework/fun4allraw/SingleGl1PoolInput.cc:39:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SingleGl1PoolInput::CleanupUsedPackets' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SingleGl1PoolInput: the call in its destruction runs SingleGl1PoolInput::CleanupUsedPackets, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/fun4allraw/SingleGl1PoolInput.cc:39:3: note: Call to virtual method 'SingleGl1PoolInput::CleanupUsedPackets' during destruction bypasses virtual dispatch
  ```


### offline/framework/phool

- `offline/framework/phool/PHNodeIOManager.cc:85:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHNodeIOManager::closeFile' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHNodeIOManager: the call in its construction runs PHNodeIOManager::closeFile, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/phool/PHNodeIOManager.cc:42:22: note: Calling 'PHNodeIOManager::setFile'
      offline/framework/phool/PHNodeIOManager.cc:81:7: note: Assuming field 'file' is non-null
      offline/framework/phool/PHNodeIOManager.cc:81:3: note: Taking true branch
      offline/framework/phool/PHNodeIOManager.cc:83:9: note: Assuming the condition is true
      offline/framework/phool/PHNodeIOManager.cc:83:5: note: Taking true branch
      offline/framework/phool/PHNodeIOManager.cc:85:7: note: Call to virtual method 'PHNodeIOManager::closeFile' during construction bypasses virtual dispatch
  ```

- `offline/framework/phool/PHNodeIOManager.cc:60:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHNodeIOManager::closeFile' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHNodeIOManager: the call in its destruction runs PHNodeIOManager::closeFile, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/phool/PHNodeIOManager.cc:60:3: note: Call to virtual method 'PHNodeIOManager::closeFile' during destruction bypasses virtual dispatch
  ```

- `offline/framework/phool/PHTimeStamp.cc:184:5`, `offline/framework/phool/PHTimeStamp.cc:185:5` `clang-analyzer-security.insecureAPI.strcpy`: Call to function 'strcat' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcat'. CWE-119
  - draft by Claude (draft): false-alarm: PHTimeStamp.cc:169-186: source is ctime truncated to 24 chars (:172); output is at most 24 chars plus NUL, which fits line[25] (:173). (Claude (draft), 2026-12-13)

  ```
      offline/framework/phool/PHTimeStamp.cc:184:5: note: Call to function 'strcat' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcat'. CWE-119
  ```


  ```
      offline/framework/phool/PHTimeStamp.cc:185:5: note: Call to function 'strcat' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcat'. CWE-119
  ```

- `offline/framework/phool/PHTimeStamp.cc:179:5` `clang-analyzer-security.insecureAPI.strcpy`: Call to function 'strcpy' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcpy'. CWE-119
  - draft by Claude (draft): false-alarm: PHTimeStamp.cc:170-179: tokens come from timeString (<=24 chars, NUL at :171) and line is new char[25], so strcpy/strcat of its pieces fit. (Claude (draft), 2026-12-13)

  ```
      offline/framework/phool/PHTimeStamp.cc:179:5: note: Call to function 'strcpy' is insecure as it does not provide bounding of the memory buffer. Replace unbounded copy functions with analogous functions that support length arguments such as 'strlcpy'. CWE-119
  ```


### offline/framework/phoolraw

- `offline/framework/phoolraw/PHRawOManager.cc:75:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHRawOManager::closeFile' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHRawOManager: the call in its construction runs PHRawOManager::closeFile, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/phoolraw/PHRawOManager.cc:29:8: note: Calling 'PHRawOManager::setFile'
      offline/framework/phoolraw/PHRawOManager.cc:64:7: note: Assuming the condition is false
      offline/framework/phoolraw/PHRawOManager.cc:64:3: note: Taking false branch
      offline/framework/phoolraw/PHRawOManager.cc:73:7: note: Assuming field 'filedesc' is >= 0
      offline/framework/phoolraw/PHRawOManager.cc:73:3: note: Taking true branch
      offline/framework/phoolraw/PHRawOManager.cc:75:5: note: Call to virtual method 'PHRawOManager::closeFile' during construction bypasses virtual dispatch
  ```

- `offline/framework/phoolraw/PHRawOManager.cc:41:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHRawOManager::closeFile' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHRawOManager: the call in its destruction runs PHRawOManager::closeFile, as intended (rule (draft), 2026-12-13)

  ```
      offline/framework/phoolraw/PHRawOManager.cc:41:3: note: Call to virtual method 'PHRawOManager::closeFile' during destruction bypasses virtual dispatch
  ```


### offline/packages/CaloBase

- `offline/packages/CaloBase/RawClusterv1.cc:22:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::addTower' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override addTower: the call runs RawClusterv1::addTower (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:22:5: note: Call to virtual method 'RawClusterv1::addTower' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:15:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_energy' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_energy: the call runs RawClusterv1::set_energy (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:15:3: note: Call to virtual method 'RawClusterv1::set_energy' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:14:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_id: the call runs RawClusterv1::set_id (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:14:3: note: Call to virtual method 'RawClusterv1::set_id' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:17:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_phi' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_phi: the call runs RawClusterv1::set_phi (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:17:3: note: Call to virtual method 'RawClusterv1::set_phi' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:67:5`, `offline/packages/CaloBase/RawClusterv1.cc:70:5`, `offline/packages/CaloBase/RawClusterv1.cc:73:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_property' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_property: the call runs RawClusterv1::set_property (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:52:5: note: Calling 'RawClusterv1::copy_property_from_cluster'
      offline/packages/CaloBase/RawClusterv1.cc:58:7: note: Assuming the condition is false
      offline/packages/CaloBase/RawClusterv1.cc:58:3: note: Taking false branch
      offline/packages/CaloBase/RawClusterv1.cc:64:3: note: Control jumps to 'case type_int:'  at line 66
      offline/packages/CaloBase/RawClusterv1.cc:67:5: note: Call to virtual method 'RawClusterv1::set_property' during construction bypasses virtual dispatch
  ```


  ```
      offline/packages/CaloBase/RawClusterv1.cc:52:5: note: Calling 'RawClusterv1::copy_property_from_cluster'
      offline/packages/CaloBase/RawClusterv1.cc:58:7: note: Assuming the condition is false
      offline/packages/CaloBase/RawClusterv1.cc:58:3: note: Taking false branch
      offline/packages/CaloBase/RawClusterv1.cc:64:3: note: Control jumps to 'case type_uint:'  at line 69
      offline/packages/CaloBase/RawClusterv1.cc:70:5: note: Call to virtual method 'RawClusterv1::set_property' during construction bypasses virtual dispatch
  ```


  ```
      offline/packages/CaloBase/RawClusterv1.cc:52:5: note: Calling 'RawClusterv1::copy_property_from_cluster'
      offline/packages/CaloBase/RawClusterv1.cc:58:7: note: Assuming the condition is false
      offline/packages/CaloBase/RawClusterv1.cc:58:3: note: Taking false branch
      offline/packages/CaloBase/RawClusterv1.cc:64:3: note: Control jumps to 'case type_float:'  at line 72
      offline/packages/CaloBase/RawClusterv1.cc:73:5: note: Call to virtual method 'RawClusterv1::set_property' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:16:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_r' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_r: the call runs RawClusterv1::set_r (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:16:3: note: Call to virtual method 'RawClusterv1::set_r' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawClusterv1.cc:18:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawClusterv1::set_z' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawClusterv1 (PhotonClusterv1) don't override set_z: the call runs RawClusterv1::set_z (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawClusterv1.cc:18:3: note: Call to virtual method 'RawClusterv1::set_z' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawTowerGeomContainer_Cylinderv1.cc:106:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'min_deta' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerGeomContainer_Cylinderv1.cc:106:7: note: Value stored to 'min_deta' is never read
  ```

- `offline/packages/CaloBase/RawTowerGeomContainer_Cylinderv1.cc:149:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'min_dphi' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerGeomContainer_Cylinderv1.cc:149:7: note: Value stored to 'min_dphi' is never read
  ```

- `offline/packages/CaloBase/RawTowerv1.cc:15:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawTowerv1::add_ecell' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawTowerv1 (RawTowerv2) don't override add_ecell: the call runs RawTowerv1::add_ecell (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerv1.cc:12:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv1.cc:15:5: note: Call to virtual method 'RawTowerv1::add_ecell' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawTowerv1.cc:23:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawTowerv1::add_eshower' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below RawTowerv1 (RawTowerv2) don't override add_eshower: the call runs RawTowerv1::add_eshower (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerv1.cc:12:3: note: Loop condition is false. Execution continues on line 18
      offline/packages/CaloBase/RawTowerv1.cc:20:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv1.cc:23:5: note: Call to virtual method 'RawTowerv1::add_eshower' during construction bypasses virtual dispatch
  ```

- `offline/packages/CaloBase/RawTowerv2.cc:16:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - draft by Claude (draft): false-alarm: PROPERTY (RawTower.h:167) is an unscoped enum with no fixed type, enumerators up to 255, so its value range is 0..255 and casting 0 is defined. (Claude (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTower.h:167:8: note: enum declared here
      offline/packages/CaloBase/RawTowerv2.cc:14:8: note: 'ic' initialized to 0
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:16:24: note: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  ```

- `offline/packages/CaloBase/RawTowerv2.cc:16:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '3' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - draft by Claude (draft): false-alarm: Unscoped enum with no fixed type; its enumerators go up to prop_MAX_NUMBER=255 (RawTower.h:167-176), so 0..254 casts are in range; the checker only sees the enumerator gaps. (Claude (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTower.h:167:8: note: enum declared here
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:17:9: note: Assuming the condition is false
      offline/packages/CaloBase/RawTowerv2.cc:17:5: note: Taking false branch
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:17:9: note: Assuming the condition is false
      offline/packages/CaloBase/RawTowerv2.cc:17:5: note: Taking false branch
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:17:9: note: Assuming the condition is false
      offline/packages/CaloBase/RawTowerv2.cc:17:5: note: Taking false branch
      offline/packages/CaloBase/RawTowerv2.cc:14:77: note: The value 3 is assigned to 'ic'
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:16:24: note: The value '3' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  ```

- `offline/packages/CaloBase/RawTowerv2.cc:19:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'RawTowerv2::set_property' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from RawTowerv2: the call in its construction runs RawTowerv2::set_property, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloBase/RawTowerv2.cc:14:3: note: Loop condition is true.  Entering loop body
      offline/packages/CaloBase/RawTowerv2.cc:17:9: note: Assuming the condition is true
      offline/packages/CaloBase/RawTowerv2.cc:17:5: note: Taking true branch
      offline/packages/CaloBase/RawTowerv2.cc:19:7: note: Call to virtual method 'RawTowerv2::set_property' during construction bypasses virtual dispatch
  ```


### offline/packages/CaloEmbedding

- `offline/packages/CaloEmbedding/CopyIODataNodes.cc:525:15` `clang-analyzer-deadcode.DeadStores`: Value stored to 'to_syncobject' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloEmbedding/CopyIODataNodes.cc:525:15: note: Value stored to 'to_syncobject' during its initialization is never read
  ```


### offline/packages/CaloReco

- `offline/packages/CaloReco/BEmcCluster.cc:758:11` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dx' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/BEmcCluster.cc:758:11: note: Value stored to 'dx' is never read
  ```

- `offline/packages/CaloReco/BEmcCluster.cc:759:11` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dy' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/BEmcCluster.cc:759:11: note: Value stored to 'dy' is never read
  ```

- `offline/packages/CaloReco/CaloRecoUtility.cc:30:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'zC' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/CaloRecoUtility.cc:30:9: note: Value stored to 'zC' during its initialization is never read
  ```

- `offline/packages/CaloReco/CaloWaveformFitting.cc:513:5`, `offline/packages/CaloReco/CaloWaveformFitting.cc:547:5` `clang-analyzer-security.FloatLoopCounter`: Variable 'i' with floating point type 'float' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/CaloWaveformFitting.cc:513:5: note: Variable 'i' with floating point type 'float' should not be used as a loop counter
  ```


  ```
      offline/packages/CaloReco/CaloWaveformFitting.cc:547:5: note: Variable 'i' with floating point type 'float' should not be used as a loop counter
  ```

- `offline/packages/CaloReco/DeadHotMapLoader.cc:118:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'etabins' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/DeadHotMapLoader.cc:118:7: note: Value stored to 'etabins' is never read
  ```

- `offline/packages/CaloReco/DeadHotMapLoader.cc:119:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'phibins' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/DeadHotMapLoader.cc:119:7: note: Value stored to 'phibins' is never read
  ```

- `offline/packages/CaloReco/RawClusterBuilderTemplate.cc:493:47` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): false-alarm: towers is set and null-checked with early return at :356-366 under m_UseTowerInfo<1; :490 uses the same condition, and nothing in between changes the field. (Claude (draft), 2026-12-13)

  ```
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:349:7: note: Assuming the condition is false
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:349:3: note: Taking false branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:355:3: note: 'towers' initialized to a null pointer value
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:356:7: note: Assuming field 'm_UseTowerInfo' is >= 1
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:356:3: note: Taking false branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:372:38: note: Calling 'getClass<RawTowerGeomContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is null
      offline/framework/phool/getClass.h:30:7: note: Taking false branch
      offline/framework/phool/getClass.h:42:9: note: 'IONode' is non-null
      offline/framework/phool/getClass.h:42:5: note: Taking true branch
      offline/framework/phool/getClass.h:45:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:45:7: note: Taking false branch
      offline/framework/phool/getClass.h:51:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:372:38: note: Returning from 'getClass<RawTowerGeomContainer>'
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:373:8: note: 'towergeom' is non-null
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:373:3: note: Taking false branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:379:7: note: Assuming field 'm_UseTowerInfo' is <= 0
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:379:3: note: Taking false branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:404:7: note: 'vertexmap' is null
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:404:17: note: Left side of '&&' is false
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:434:7: note: 'mbdmap' is null
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:434:14: note: Left side of '&&' is false
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:449:7: note: Assuming field 'm_UseAltZVertex' is not equal to 3
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:449:3: note: Taking false branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:490:7: note: Field 'm_UseTowerInfo' is < 1
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:490:3: note: Taking true branch
      offline/packages/CaloReco/RawClusterBuilderTemplate.cc:493:47: note: Called C++ object pointer is null
  ```


### offline/packages/KFParticle_sPHENIX

- `offline/packages/KFParticle_sPHENIX/KFParticle_Container.cc:44:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'KFParticle_Container::Reset' during destruction bypasses virtual dispatch
  - draft by Claude (draft): false-alarm: no class derives from KFParticle_Container, so the destructor's Reset() is the class's own, as intended (Claude (draft), 2026-12-13)

  ```
      offline/packages/KFParticle_sPHENIX/KFParticle_Container.cc:44:3: note: Call to virtual method 'KFParticle_Container::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:201:30` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): false-alarm: the null track comes only from a null map entry, which cannot happen: the map is filled with live pointers (Claude (draft), 2026-12-13)

  ```
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:183:5: note: 'track' initialized here
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:185:9: note: Assuming field 'bunchCrossingZeroOnly' is false
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:185:40: note: Left side of '&&' is false
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:199:9: note: Assuming 'v5_track' is null
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:199:5: note: Taking true branch
      offline/packages/KFParticle_sPHENIX/KFParticle_candidateSelection.cc:201:30: note: Called C++ object pointer is null
  ```


### offline/packages/PHGarfield

- `offline/packages/PHGarfield/PHGarfieldRossegger.cc:607:5` `clang-analyzer-deadcode.DeadStores`: Value stored to 'left_k' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/PHGarfield/PHGarfieldRossegger.cc:607:5: note: Value stored to 'left_k' is never read
  ```

- `offline/packages/PHGarfield/PHGarfieldRossegger.cc:735:3` `clang-analyzer-security.FloatLoopCounter`: Variable 'edge_cm' with floating point type 'double' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/PHGarfield/PHGarfieldRossegger.cc:735:3: note: Variable 'edge_cm' with floating point type 'double' should not be used as a loop counter
  ```


### offline/packages/TPCHitTrackDisplay

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:334:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'c' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:334:3: note: Value stored to 'c' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:339:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'px' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:339:3: note: Value stored to 'px' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:340:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'py' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:340:3: note: Value stored to 'py' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:341:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'pz' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:341:3: note: Value stored to 'pz' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:336:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'x' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:336:3: note: Value stored to 'x' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:337:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'y' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:337:3: note: Value stored to 'y' is never read
  ```

- `offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:338:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'z' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/TPCHitTrackDisplay/TPCHitTrackDisplay.cc:338:3: note: Value stored to 'z' is never read
  ```


### offline/packages/decayfinder

- `offline/packages/decayfinder/DecayFinderContainer_v1.cc:38:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'DecayFinderContainer_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from DecayFinderContainer_v1: the call in its destruction runs DecayFinderContainer_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/decayfinder/DecayFinderContainer_v1.cc:38:3: note: Call to virtual method 'DecayFinderContainer_v1::Reset' during destruction bypasses virtual dispatch
  ```


### offline/packages/globalvertex

- `offline/packages/globalvertex/GlobalVertexMapv1.cc:10:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'GlobalVertexMapv1::clear' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from GlobalVertexMapv1: the call in its destruction runs GlobalVertexMapv1::clear, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/globalvertex/GlobalVertexMapv1.cc:10:3: note: Call to virtual method 'GlobalVertexMapv1::clear' during destruction bypasses virtual dispatch
  ```

- `offline/packages/globalvertex/TruthVertexMap_v1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TruthVertexMap_v1::clear' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TruthVertexMap_v1: the call in its destruction runs TruthVertexMap_v1::clear, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/globalvertex/TruthVertexMap_v1.cc:5:3: note: Call to virtual method 'TruthVertexMap_v1::clear' during destruction bypasses virtual dispatch
  ```


### offline/packages/jetbase

- `offline/packages/jetbase/TowerJetInput.cc:553:47` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): false-alarm: Path needs m_input==HCALOUT_TOWERINFO_SUB1 (:424) and also CEMC_TOWER_RETOWER (:469), and m_use_towerinfo false after being set true at :426; non-towerinfo branches check !towers. (Claude (draft), 2026-12-13)

  ```
      offline/packages/jetbase/TowerJetInput.cc:64:7: note: Assuming the condition is false
      offline/packages/jetbase/TowerJetInput.cc:64:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:71:7: note: Assuming field 'm_use_vertextype' is false
      offline/packages/jetbase/TowerJetInput.cc:71:24: note: Left side of '&&' is false
      offline/packages/jetbase/TowerJetInput.cc:79:32: note: Calling 'getClass<GlobalVertexMap>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:30:7: note: Taking true branch
      offline/framework/phool/getClass.h:32:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      offline/packages/jetbase/TowerJetInput.cc:79:32: note: Returning from 'getClass<GlobalVertexMap>'
      offline/packages/jetbase/TowerJetInput.cc:80:8: note: 'vertexmap' is non-null
      offline/packages/jetbase/TowerJetInput.cc:80:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:87:7: note: Assuming the condition is false
      offline/packages/jetbase/TowerJetInput.cc:87:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:96:8: note: Field 'm_use_vertextype' is false
      offline/packages/jetbase/TowerJetInput.cc:96:5: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:125:6: note: Assuming 'vtx' is null
      offline/packages/jetbase/TowerJetInput.cc:125:2: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:132:7: note: Assuming the condition is false
      offline/packages/jetbase/TowerJetInput.cc:132:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:144:7: note: Assuming the condition is false
      offline/packages/jetbase/TowerJetInput.cc:144:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:183:3: note: 'towers' initialized to a null pointer value
      offline/packages/jetbase/TowerJetInput.cc:189:7: note: Assuming field 'm_input' is not equal to CEMC_TOWER
      offline/packages/jetbase/TowerJetInput.cc:189:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:198:12: note: Assuming field 'm_input' is not equal to CEMC_TOWERINFO
      offline/packages/jetbase/TowerJetInput.cc:198:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:210:12: note: Assuming field 'm_input' is not equal to CEMC_TOWERINFO_EMBED
      offline/packages/jetbase/TowerJetInput.cc:210:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:222:12: note: Assuming field 'm_input' is not equal to CEMC_TOWERINFO_SIM
      offline/packages/jetbase/TowerJetInput.cc:222:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:234:12: note: Assuming field 'm_input' is not equal to EEMC_TOWER
      offline/packages/jetbase/TowerJetInput.cc:234:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:243:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWER
      offline/packages/jetbase/TowerJetInput.cc:243:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:252:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWERINFO
      offline/packages/jetbase/TowerJetInput.cc:252:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:264:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWERINFO_EMBED
      offline/packages/jetbase/TowerJetInput.cc:264:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:276:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWERINFO_SIM
      offline/packages/jetbase/TowerJetInput.cc:276:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:288:12: note: Assuming field 'm_input' is not equal to HCALOUT_TOWER
      offline/packages/jetbase/TowerJetInput.cc:288:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:297:12: note: Assuming field 'm_input' is not equal to HCALOUT_TOWERINFO
      offline/packages/jetbase/TowerJetInput.cc:297:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:309:12: note: Assuming field 'm_input' is not equal to HCALOUT_TOWERINFO_EMBED
      offline/packages/jetbase/TowerJetInput.cc:309:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:321:12: note: Assuming field 'm_input' is not equal to HCALOUT_TOWERINFO_SIM
      offline/packages/jetbase/TowerJetInput.cc:321:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:334:12: note: Assuming field 'm_input' is not equal to FEMC_TOWER
      offline/packages/jetbase/TowerJetInput.cc:334:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:343:12: note: Assuming field 'm_input' is not equal to FHCAL_TOWER
      offline/packages/jetbase/TowerJetInput.cc:343:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:352:12: note: Assuming field 'm_input' is not equal to CEMC_TOWER_RETOWER
      offline/packages/jetbase/TowerJetInput.cc:352:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:361:12: note: Assuming field 'm_input' is not equal to CEMC_TOWERINFO_RETOWER
      offline/packages/jetbase/TowerJetInput.cc:361:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:373:12: note: Assuming field 'm_input' is not equal to CEMC_TOWER_SUB1
      offline/packages/jetbase/TowerJetInput.cc:373:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:382:12: note: Assuming field 'm_input' is not equal to CEMC_TOWERINFO_SUB1
      offline/packages/jetbase/TowerJetInput.cc:382:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:394:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWER_SUB1
      offline/packages/jetbase/TowerJetInput.cc:394:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:403:12: note: Assuming field 'm_input' is not equal to HCALIN_TOWERINFO_SUB1
      offline/packages/jetbase/TowerJetInput.cc:403:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:415:12: note: Assuming field 'm_input' is not equal to HCALOUT_TOWER_SUB1
      offline/packages/jetbase/TowerJetInput.cc:415:8: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:424:12: note: Assuming field 'm_input' is equal to HCALOUT_TOWERINFO_SUB1
      offline/packages/jetbase/TowerJetInput.cc:424:8: note: Taking true branch
      offline/packages/jetbase/TowerJetInput.cc:428:18: note: Calling 'getClass<TowerInfoContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is null
      offline/framework/phool/getClass.h:30:7: note: Taking false branch
      offline/framework/phool/getClass.h:42:9: note: 'IONode' is non-null
      offline/framework/phool/getClass.h:42:5: note: Taking true branch
      offline/framework/phool/getClass.h:45:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:45:7: note: Taking false branch
      offline/framework/phool/getClass.h:51:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      offline/packages/jetbase/TowerJetInput.cc:428:18: note: Returning from 'getClass<TowerInfoContainer>'
      offline/packages/jetbase/TowerJetInput.cc:430:12: note: Calling 'getClass<RawTowerGeomContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is null
      offline/framework/phool/getClass.h:30:7: note: Taking false branch
      offline/framework/phool/getClass.h:42:9: note: 'IONode' is non-null
      offline/framework/phool/getClass.h:42:5: note: Taking true branch
      offline/framework/phool/getClass.h:45:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:45:7: note: Taking false branch
      offline/framework/phool/getClass.h:51:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      offline/packages/jetbase/TowerJetInput.cc:430:12: note: Returning from 'getClass<RawTowerGeomContainer>'
      offline/packages/jetbase/TowerJetInput.cc:431:11: note: 'towerinfos' is non-null
      offline/packages/jetbase/TowerJetInput.cc:431:9: note: Left side of '||' is false
      offline/packages/jetbase/TowerJetInput.cc:431:27: note: 'geom' is non-null
      offline/packages/jetbase/TowerJetInput.cc:431:5: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:469:7: note: Assuming field 'm_input' is equal to CEMC_TOWER_RETOWER
      offline/packages/jetbase/TowerJetInput.cc:469:42: note: Left side of '||' is true
      offline/packages/jetbase/TowerJetInput.cc:471:18: note: Calling 'getClass<RawTowerGeomContainer>'
      offline/framework/phool/getClass.h:21:9: note: Assuming 'FoundNode' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:21:5: note: Taking false branch
      offline/framework/phool/getClass.h:27:9: note: 'DNode' is non-null
      offline/framework/phool/getClass.h:27:5: note: Taking true branch
      offline/framework/phool/getClass.h:30:11: note: Assuming 'object' is non-null, which participates in a condition later
      offline/framework/phool/getClass.h:30:7: note: Taking true branch
      offline/framework/phool/getClass.h:32:9: note: Returning pointer (loaded from 'object'), which participates in a condition later
      offline/packages/jetbase/TowerJetInput.cc:471:18: note: Returning from 'getClass<RawTowerGeomContainer>'
      offline/packages/jetbase/TowerJetInput.cc:472:10: note: 'EMCal_geom' is non-null
      offline/packages/jetbase/TowerJetInput.cc:472:5: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:482:7: note: Assuming field 'm_use_towerinfo' is false
      offline/packages/jetbase/TowerJetInput.cc:482:3: note: Taking false branch
      offline/packages/jetbase/TowerJetInput.cc:553:47: note: Called C++ object pointer is null
  ```


### offline/packages/mbd

- `offline/packages/mbd/MbdSig.cc:699:10` `clang-analyzer-deadcode.DeadStores`: Value stored to 'mean' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/mbd/MbdSig.cc:699:10: note: Value stored to 'mean' during its initialization is never read
  ```

- `offline/packages/mbd/MbdSig.cc:768:14` `clang-analyzer-deadcode.DeadStores`: Value stored to 'ped_meanerr' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/mbd/MbdSig.cc:768:14: note: Value stored to 'ped_meanerr' during its initialization is never read
  ```

- `offline/packages/mbd/MbdSig.cc:513:3` `clang-analyzer-security.FloatLoopCounter`: Variable 'ix' with floating point type 'double' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/mbd/MbdSig.cc:513:3: note: Variable 'ix' with floating point type 'double' should not be used as a loop counter
  ```

- `offline/packages/mbd/MbdSig.cc:1633:3` `clang-analyzer-security.FloatLoopCounter`: Variable 'samp' with floating point type 'double' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/mbd/MbdSig.cc:1633:3: note: Variable 'samp' with floating point type 'double' should not be used as a loop counter
  ```


### offline/packages/tpc

- `offline/packages/tpc/TpcDistortionCorrection.cc:77:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dphi' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:77:8: note: Value stored to 'dphi' during its initialization is never read
  ```

- `offline/packages/tpc/TpcDistortionCorrection.cc:78:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dr' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:78:8: note: Value stored to 'dr' during its initialization is never read
  ```

- `offline/packages/tpc/TpcDistortionCorrection.cc:79:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dz' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:79:8: note: Value stored to 'dz' during its initialization is never read
  ```

- `offline/packages/tpc/TpcDistortionCorrection.cc:62:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'phi_new' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:62:8: note: Value stored to 'phi_new' during its initialization is never read
  ```

- `offline/packages/tpc/TpcDistortionCorrection.cc:63:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'r_new' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:63:8: note: Value stored to 'r_new' during its initialization is never read
  ```

- `offline/packages/tpc/TpcDistortionCorrection.cc:64:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'z_new' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpc/TpcDistortionCorrection.cc:64:8: note: Value stored to 'z_new' during its initialization is never read
  ```


### offline/packages/tpccalib

- `offline/framework/phool/PHPointerList.h:90:16` `clang-analyzer-core.NullDereference`: Array access (via field 'items') results in a null pointer dereference
  - draft by Claude (draft): false-alarm: PHPointerList.h:79-87 nulls items only when l.maxNItems==0, but then nItems==0 (nItems<=maxNItems), so the :88 loop never runs. (Claude (draft), 2026-12-13)

  ```
      offline/packages/tpccalib/SiliconDriftEvaluator.cc:83:7: note: Assuming 'dstNode' is non-null
      offline/packages/tpccalib/SiliconDriftEvaluator.cc:83:3: note: Taking false branch
      offline/packages/tpccalib/SiliconDriftEvaluator.cc:90:3: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      offline/packages/tpccalib/SiliconDriftEvaluator.cc:90:3: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
  ```

- `offline/packages/tpccalib/TpcDirectLaserReconstruction.cc:1608:10` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'GEM_Mod_ID' is used in the enclosing expression, the value is never actually read from 'GEM_Mod_ID'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpccalib/TpcDirectLaserReconstruction.cc:1608:10: note: Although the value stored to 'GEM_Mod_ID' is used in the enclosing expression, the value is never actually read from 'GEM_Mod_ID'
  ```

- `offline/packages/tpccalib/TpcLaminationFitting.cc:858:5` `clang-analyzer-deadcode.DeadStores`: Value stored to 'meanB' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/tpccalib/TpcLaminationFitting.cc:858:5: note: Value stored to 'meanB' is never read
  ```


### offline/packages/tpctrackreco

- `offline/packages/tpctrackreco/TpcCrossingDecisionContainerv1.cc:9:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TpcCrossingDecisionContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TpcCrossingDecisionContainerv1: the call in its construction runs TpcCrossingDecisionContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/TpcCrossingDecisionContainerv1.cc:39:46: note: Calling default constructor for 'TpcCrossingDecisionContainerv1'
      offline/packages/tpctrackreco/TpcCrossingDecisionContainerv1.cc:9:3: note: Call to virtual method 'TpcCrossingDecisionContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/TpcCrossingDecisionContainerv1.cc:14:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TpcCrossingDecisionContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TpcCrossingDecisionContainerv1: the call in its destruction runs TpcCrossingDecisionContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/TpcCrossingDecisionContainerv1.cc:14:3: note: Call to virtual method 'TpcCrossingDecisionContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/TpcCrossingDecisionv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TpcCrossingDecisionv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TpcCrossingDecisionv1: the call in its construction runs TpcCrossingDecisionv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/TpcCrossingDecisionv1.cc:8:3: note: Call to virtual method 'TpcCrossingDecisionv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_AssembledTrackContainerv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_AssembledTrackContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_AssembledTrackContainerv1: the call in its construction runs Tpc_AssembledTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_AssembledTrackContainerv1.cc:38:45: note: Calling default constructor for 'Tpc_AssembledTrackContainerv1'
      offline/packages/tpctrackreco/Tpc_AssembledTrackContainerv1.cc:6:3: note: Call to virtual method 'Tpc_AssembledTrackContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_AssembledTrackContainerv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_AssembledTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_AssembledTrackContainerv1: the call in its destruction runs Tpc_AssembledTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_AssembledTrackContainerv1.cc:11:3: note: Call to virtual method 'Tpc_AssembledTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_AssembledTrackv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_AssembledTrackv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_AssembledTrackv1: the call in its construction runs Tpc_AssembledTrackv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_AssembledTrackv1.cc:5:3: note: Call to virtual method 'Tpc_AssembledTrackv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_ModuleTrackContainerv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_ModuleTrackContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_ModuleTrackContainerv1: the call in its construction runs Tpc_ModuleTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_ModuleTrackContainerv1.cc:39:20: note: Calling default constructor for 'Tpc_ModuleTrackContainerv1'
      offline/packages/tpctrackreco/Tpc_ModuleTrackContainerv1.cc:6:3: note: Call to virtual method 'Tpc_ModuleTrackContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_ModuleTrackContainerv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_ModuleTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_ModuleTrackContainerv1: the call in its destruction runs Tpc_ModuleTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_ModuleTrackContainerv1.cc:11:3: note: Call to virtual method 'Tpc_ModuleTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_ModuleTrackv1.cc:5:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_ModuleTrackv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_ModuleTrackv1: the call in its construction runs Tpc_ModuleTrackv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_ModuleTrackv1.cc:5:3: note: Call to virtual method 'Tpc_ModuleTrackv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyClusterContainerv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyClusterContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyClusterContainerv1: the call in its construction runs Tpc_PolyClusterContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyClusterContainerv1.cc:35:42: note: Calling default constructor for 'Tpc_PolyClusterContainerv1'
      offline/packages/tpctrackreco/Tpc_PolyClusterContainerv1.cc:6:3: note: Call to virtual method 'Tpc_PolyClusterContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyClusterContainerv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyClusterContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyClusterContainerv1: the call in its destruction runs Tpc_PolyClusterContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyClusterContainerv1.cc:11:3: note: Call to virtual method 'Tpc_PolyClusterContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyClusterv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyClusterv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyClusterv1: the call in its construction runs Tpc_PolyClusterv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyClusterv1.cc:7:3: note: Call to virtual method 'Tpc_PolyClusterv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackContainerv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackContainerv1: the call in its construction runs Tpc_PolyTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackContainerv1.cc:35:40: note: Calling default constructor for 'Tpc_PolyTrackContainerv1'
      offline/packages/tpctrackreco/Tpc_PolyTrackContainerv1.cc:6:3: note: Call to virtual method 'Tpc_PolyTrackContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackContainerv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackContainerv1: the call in its destruction runs Tpc_PolyTrackContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackContainerv1.cc:11:3: note: Call to virtual method 'Tpc_PolyTrackContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:6:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackVertexContainerv1: the call in its construction runs Tpc_PolyTrackVertexContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:39:46: note: Calling default constructor for 'Tpc_PolyTrackVertexContainerv1'
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:6:3: note: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:11:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackVertexContainerv1: the call in its destruction runs Tpc_PolyTrackVertexContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:11:3: note: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:29:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::clear_collision_vertices' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackVertexContainerv1: the call in its construction runs Tpc_PolyTrackVertexContainerv1::clear_collision_vertices, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:39:46: note: Calling default constructor for 'Tpc_PolyTrackVertexContainerv1'
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:6:3: note: Calling 'Tpc_PolyTrackVertexContainerv1::Reset'
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexContainerv1.cc:29:3: note: Call to virtual method 'Tpc_PolyTrackVertexContainerv1::clear_collision_vertices' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackVertexv1.cc:7:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackVertexv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackVertexv1: the call in its construction runs Tpc_PolyTrackVertexv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackVertexv1.cc:7:3: note: Call to virtual method 'Tpc_PolyTrackVertexv1::Reset' during construction bypasses virtual dispatch
  ```

- `offline/packages/tpctrackreco/Tpc_PolyTrackv1.cc:8:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'Tpc_PolyTrackv1::Reset' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from Tpc_PolyTrackv1: the call in its construction runs Tpc_PolyTrackv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/tpctrackreco/Tpc_PolyTrackv1.cc:8:3: note: Call to virtual method 'Tpc_PolyTrackv1::Reset' during construction bypasses virtual dispatch
  ```


### offline/packages/trackbase

- `offline/packages/trackbase/ClusterErrorPara.cc:1099:3`, `offline/packages/trackbase/ClusterErrorPara.cc:1144:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'phierror' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase/ClusterErrorPara.cc:1099:3: note: Value stored to 'phierror' is never read
  ```


  ```
      offline/packages/trackbase/ClusterErrorPara.cc:1144:3: note: Value stored to 'phierror' is never read
  ```

- `offline/packages/trackbase/TrackFitUtils.cc:545:15` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dca' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase/TrackFitUtils.cc:545:15: note: Value stored to 'dca' during its initialization is never read
  ```

- `offline/packages/trackbase/TrackFitUtils.cc:1040:3` `clang-analyzer-deadcode.DeadStores`: Value stored to 'z' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase/TrackFitUtils.cc:1040:3: note: Value stored to 'z' is never read
  ```

- `offline/packages/trackbase/TrkrClusterv1.cc:62:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TrkrClusterv1::setError' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TrkrClusterv1: the call in its construction runs TrkrClusterv1::setError, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase/TrkrClusterv1.cc:57:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase/TrkrClusterv1.cc:59:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase/TrkrClusterv1.cc:62:7: note: Call to virtual method 'TrkrClusterv1::setError' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase/TrkrClusterv1.cc:61:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TrkrClusterv1::setSize' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TrkrClusterv1: the call in its construction runs TrkrClusterv1::setSize, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase/TrkrClusterv1.cc:57:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase/TrkrClusterv1.cc:59:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase/TrkrClusterv1.cc:61:7: note: Call to virtual method 'TrkrClusterv1::setSize' during construction bypasses virtual dispatch
  ```


### offline/packages/trackbase_historic

- `offline/packages/trackbase_historic/PHG4ParticleSvtxMap_v1.cc:33:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4ParticleSvtxMap_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4ParticleSvtxMap_v1: the call in its destruction runs PHG4ParticleSvtxMap_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/PHG4ParticleSvtxMap_v1.cc:33:3: note: Call to virtual method 'PHG4ParticleSvtxMap_v1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxAlignmentStateMap_v1.cc:14:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxAlignmentStateMap_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxAlignmentStateMap_v1: the call in its destruction runs SvtxAlignmentStateMap_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxAlignmentStateMap_v1.cc:14:3: note: Call to virtual method 'SvtxAlignmentStateMap_v1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxPHG4ParticleMap_v1.cc:33:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxPHG4ParticleMap_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxPHG4ParticleMap_v1: the call in its destruction runs SvtxPHG4ParticleMap_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxPHG4ParticleMap_v1.cc:33:3: note: Call to virtual method 'SvtxPHG4ParticleMap_v1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackCaloClusterMap_v1.cc:42:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackCaloClusterMap_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackCaloClusterMap_v1: the call in its destruction runs SvtxTrackCaloClusterMap_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackCaloClusterMap_v1.cc:42:3: note: Call to virtual method 'SvtxTrackCaloClusterMap_v1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackMap_v1.cc:42:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackMap_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackMap_v1: the call in its destruction runs SvtxTrackMap_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackMap_v1.cc:42:3: note: Call to virtual method 'SvtxTrackMap_v1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackMap_v2.cc:46:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackMap_v2::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackMap_v2: the call in its destruction runs SvtxTrackMap_v2::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackMap_v2.cc:46:3: note: Call to virtual method 'SvtxTrackMap_v2::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackState_v1.cc:45:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackState_v1::set_error' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackState_v1: the call in its construction runs SvtxTrackState_v1::set_error, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackState_v1.cc:41:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v1.cc:43:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v1.cc:45:7: note: Call to virtual method 'SvtxTrackState_v1::set_error' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackState_v2.cc:45:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackState_v2::set_error' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackState_v2: the call in its construction runs SvtxTrackState_v2::set_error, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackState_v2.cc:41:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v2.cc:43:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v2.cc:45:7: note: Call to virtual method 'SvtxTrackState_v2::set_error' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrackState_v3.cc:49:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrackState_v3::set_error' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrackState_v3: the call in its construction runs SvtxTrackState_v3::set_error, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrackState_v3.cc:45:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v3.cc:47:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrackState_v3.cc:49:7: note: Call to virtual method 'SvtxTrackState_v3::set_error' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:73:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::clear_states' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override clear_states: the call runs SvtxTrack_v1::clear_states (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:73:3: note: Call to virtual method 'SvtxTrack_v1::clear_states' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:44:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::clear_states' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override clear_states: the call runs SvtxTrack_v1::clear_states (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:44:3: note: Call to virtual method 'SvtxTrack_v1::clear_states' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:124:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_e' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_cluster_e: the call runs SvtxTrack_v1::set_cal_cluster_e (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:118:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:118:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:122:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:122:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:124:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_e' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:116:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_id' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_cluster_id: the call runs SvtxTrack_v1::set_cal_cluster_id (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:116:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_id' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:120:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_key' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_cluster_key: the call runs SvtxTrack_v1::set_cal_cluster_key (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:114:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:118:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:118:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:120:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_cluster_key' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:104:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_deta' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_deta: the call runs SvtxTrack_v1::set_cal_deta (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:104:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_deta' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:100:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_dphi' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_dphi: the call runs SvtxTrack_v1::set_cal_dphi (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:100:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_dphi' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:108:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_energy_3x3' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_energy_3x3: the call runs SvtxTrack_v1::set_cal_energy_3x3 (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:108:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_energy_3x3' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v1.cc:112:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v1::set_cal_energy_5x5' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v1 (SvtxTrack_FastSim, SvtxTrack_FastSim_v1) don't override set_cal_energy_5x5: the call runs SvtxTrack_v1::set_cal_energy_5x5 (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:21:3: note: Calling 'SvtxTrack_v1::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:74:3: note: Loop condition is false. Execution continues on line 80
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:96:25: note: Assuming '__begin1' is not equal to '__end1'
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:98:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:102:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:9: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:106:5: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:9: note: Assuming the condition is true
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:110:5: note: Taking true branch
      offline/packages/trackbase_historic/SvtxTrack_v1.cc:112:7: note: Call to virtual method 'SvtxTrack_v1::set_cal_energy_5x5' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v2.cc:52:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v2::clear_states' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v2 (SvtxTrack_FastSim_v2) don't override clear_states: the call runs SvtxTrack_v2::clear_states (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:52:3: note: Call to virtual method 'SvtxTrack_v2::clear_states' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v2.cc:71:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v2::set_acts_covariance' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v2 (SvtxTrack_FastSim_v2) don't override set_acts_covariance: the call runs SvtxTrack_v2::set_acts_covariance (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:29:3: note: Calling 'SvtxTrack_v2::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:58:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:58:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:67:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:69:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrack_v2.cc:71:7: note: Call to virtual method 'SvtxTrack_v2::set_acts_covariance' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v3.cc:52:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v3::clear_states' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v3 (SvtxTrack_FastSim_v3) don't override clear_states: the call runs SvtxTrack_v3::clear_states (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:52:3: note: Call to virtual method 'SvtxTrack_v3::clear_states' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v3.cc:71:7` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v3::set_acts_covariance' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: classes below SvtxTrack_v3 (SvtxTrack_FastSim_v3) don't override set_acts_covariance: the call runs SvtxTrack_v3::set_acts_covariance (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:29:3: note: Calling 'SvtxTrack_v3::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:58:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:58:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:67:3: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:69:5: note: Loop condition is true.  Entering loop body
      offline/packages/trackbase_historic/SvtxTrack_v3.cc:71:7: note: Call to virtual method 'SvtxTrack_v3::set_acts_covariance' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v4.cc:67:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v4::clear_states' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrack_v4: the call in its construction runs SvtxTrack_v4::clear_states, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v4.cc:21:3: note: Calling 'SvtxTrack_v4::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v4.cc:50:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v4.cc:50:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v4.cc:67:3: note: Call to virtual method 'SvtxTrack_v4::clear_states' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v4.cc:44:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v4::clear_states' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrack_v4: the call in its destruction runs SvtxTrack_v4::clear_states, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v4.cc:44:3: note: Call to virtual method 'SvtxTrack_v4::clear_states' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v5.cc:115:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v5::clear_states' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrack_v5: the call in its construction runs SvtxTrack_v5::clear_states, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:69:3: note: Calling 'SvtxTrack_v5::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:98:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:98:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:108:40: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:108:39: note: '?' condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:115:3: note: Call to virtual method 'SvtxTrack_v5::clear_states' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v5.cc:92:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v5::clear_states' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrack_v5: the call in its destruction runs SvtxTrack_v5::clear_states, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:92:3: note: Call to virtual method 'SvtxTrack_v5::clear_states' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/SvtxTrack_v5.cc:110:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'SvtxTrack_v5::set_ndf' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from SvtxTrack_v5: the call in its construction runs SvtxTrack_v5::set_ndf, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:69:3: note: Calling 'SvtxTrack_v5::CopyFrom'
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:98:7: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:98:3: note: Taking false branch
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:108:40: note: Assuming the condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:108:39: note: '?' condition is false
      offline/packages/trackbase_historic/SvtxTrack_v5.cc:110:3: note: Call to virtual method 'SvtxTrack_v5::set_ndf' during construction bypasses virtual dispatch
  ```

- `offline/packages/trackbase_historic/TrackSeedContainer_v1.cc:50:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TrackSeedContainer_v1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TrackSeedContainer_v1: the call in its destruction runs TrackSeedContainer_v1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackbase_historic/TrackSeedContainer_v1.cc:50:3: note: Call to virtual method 'TrackSeedContainer_v1::Reset' during destruction bypasses virtual dispatch
  ```


### offline/packages/trackreco

- `offline/framework/phool/PHPointerList.h:90:16` `clang-analyzer-core.NullDereference`: Array access (via field 'items') results in a null pointer dereference
  - draft by Claude (draft): false-alarm: Loop at :88 needs nItems>0 with maxNItems==0; items are only added via append (:150-158) that grows, so nItems<=maxNItems always. (Claude (draft), 2026-12-13)

  ```
      offline/packages/trackreco/DSTClusterPruning.cc:54:7: note: Assuming 'dstNode' is non-null
      offline/packages/trackreco/DSTClusterPruning.cc:54:3: note: Taking false branch
      offline/packages/trackreco/DSTClusterPruning.cc:61:3: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      offline/packages/trackreco/DSTClusterPruning.cc:61:3: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
  ```

- `offline/packages/trackreco/AssocInfoContainerv1.cc:8:49` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'AssocInfoContainerv1::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from AssocInfoContainerv1: the call in its destruction runs AssocInfoContainerv1::Reset, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/AssocInfoContainerv1.cc:8:49: note: Call to virtual method 'AssocInfoContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackreco/PHActsSiliconSeeding.cc:574:12` `clang-analyzer-deadcode.DeadStores`: Value stored to 'z' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHActsSiliconSeeding.cc:574:12: note: Value stored to 'z' during its initialization is never read
  ```

- `offline/packages/trackreco/PHActsTrkFitter.cc:543:15` `clang-analyzer-deadcode.DeadStores`: Value stored to 'this_crossing' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHActsTrkFitter.cc:543:15: note: Value stored to 'this_crossing' during its initialization is never read
  ```

- `offline/packages/trackreco/PHCASeeding.cc:144:30`, `offline/packages/trackreco/PHCASeeding.cc:145:30` `clang-analyzer-deadcode.DeadStores`: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHCASeeding.cc:144:30: note: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  ```


  ```
      offline/packages/trackreco/PHCASeeding.cc:145:30: note: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  ```

- `offline/packages/trackreco/PHCosmicSiliconPropagator.cc:216:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'nClusters' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHCosmicSiliconPropagator.cc:216:7: note: Value stored to 'nClusters' is never read
  ```

- `offline/packages/trackreco/PHGenFitTrkFitter.cc:882:10` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dv2' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHGenFitTrkFitter.cc:882:10: note: Value stored to 'dv2' during its initialization is never read
  ```

- `offline/packages/trackreco/PHGenFitTrkFitter.cc:879:10` `clang-analyzer-deadcode.DeadStores`: Value stored to 'v' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHGenFitTrkFitter.cc:879:10: note: Value stored to 'v' during its initialization is never read
  ```

- `offline/packages/trackreco/PHStreakFinder.cc:348:3` `clang-analyzer-security.FloatLoopCounter`: Variable 'ix' with floating point type 'float' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHStreakFinder.cc:348:3: note: Variable 'ix' with floating point type 'float' should not be used as a loop counter
  ```

- `offline/packages/trackreco/PHStreakFinder.cc:349:5` `clang-analyzer-security.FloatLoopCounter`: Variable 'iy' with floating point type 'float' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHStreakFinder.cc:349:5: note: Variable 'iy' with floating point type 'float' should not be used as a loop counter
  ```

- `offline/packages/trackreco/PHTruthClustering.cc:655:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'gr' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHTruthClustering.cc:655:8: note: Value stored to 'gr' is never read
  ```

- `offline/packages/trackreco/PHTruthSiliconAssociation.cc:643:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'newphi' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      offline/packages/trackreco/PHTruthSiliconAssociation.cc:643:9: note: Value stored to 'newphi' is never read
  ```


### offline/packages/trigger

- `offline/packages/trigger/TriggerPrimitiveContainerv1.cc:61:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'TriggerPrimitiveContainerv1::add_primitive' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from TriggerPrimitiveContainerv1: the call in its construction runs TriggerPrimitiveContainerv1::add_primitive, as intended (rule (draft), 2026-12-13)

  ```
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:18:7: note: Assuming 'tid' is not equal to noneTId
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:18:3: note: Taking false branch
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:31:12: note: Assuming 'tid' is not equal to jetTId
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:31:12: note: Left side of '||' is false
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:31:42: note: Assuming 'tid' is not equal to photonTId
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:31:8: note: Taking false branch
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:38:12: note: Assuming 'tid' is equal to pairTId
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:38:8: note: Taking true branch
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:51:3: note: Loop condition is true.  Entering loop body
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:55:5: note: Loop condition is true.  Entering loop body
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:55:5: note: Loop condition is true.  Entering loop body
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:55:5: note: Loop condition is true.  Entering loop body
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:55:5: note: Loop condition is false. Execution continues on line 61
      offline/packages/trigger/TriggerPrimitiveContainerv1.cc:61:5: note: Call to virtual method 'TriggerPrimitiveContainerv1::add_primitive' during construction bypasses virtual dispatch
  ```


### simulation/g4simulation/g4detectors

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:47`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:61` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:47: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:61: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:451:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:452:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:453:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:454:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:455:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:456:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:457:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:458:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:459:79` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:451:78: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:452:79: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:453:78: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:454:79: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:455:78: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:456:79: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:457:78: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:458:78: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:459:79: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:167:72`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:168:71`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:169:71`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:170:71` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:167:72: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:168:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:169:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:170:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:74`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:88` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:74: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:88: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```

- `simulation/g4simulation/g4detectors/PHG4BlockCellReco.cc:47:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4BlockCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4BlockCellReco: the call in its construction runs PHG4BlockCellReco::SetDefaultParameters, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4BlockCellReco.cc:47:3: note: Call to virtual method 'PHG4BlockCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:74:51`, `simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:90:51` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:74:51: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:90:51: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```

- `simulation/g4simulation/g4detectors/PHG4Cell.cc:17:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - draft by Claude (draft): false-alarm: PROPERTY (PHG4Cell.h:112-139) has no fixed underlying type; max enumerator UCHAR_MAX gives value range 0..255, so casting 0..254 (PHG4Cell.cc:15-17) is defined. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4Cell.h:112:8: note: enum declared here
      simulation/g4simulation/g4detectors/PHG4Cell.cc:13:3: note: Assuming 'g4cell' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4Cell.cc:13:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4detectors/PHG4Cell.cc:15:8: note: 'ic' initialized to 0
      simulation/g4simulation/g4detectors/PHG4Cell.cc:15:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4detectors/PHG4Cell.cc:17:24: note: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  ```

- `simulation/g4simulation/g4detectors/PHG4ConeSubsystem.cc:91:51` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'cone_hits' is used in the enclosing expression, the value is never actually read from 'cone_hits'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4ConeSubsystem.cc:91:51: note: Although the value stored to 'cone_hits' is used in the enclosing expression, the value is never actually read from 'cone_hits'
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderCellReco.cc:42:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4CylinderCellReco: the call in its construction runs PHG4CylinderCellReco::SetDefaultParameters, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderCellReco.cc:42:3: note: Call to virtual method 'PHG4CylinderCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv3.cc:31:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv3::SetDefault' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4CylinderGeom_Spacalv3: the call in its construction runs PHG4CylinderGeom_Spacalv3::SetDefault, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv3.cc:31:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv3::SetDefault' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:135:1` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'gdml_phys'
  - draft by Claude (draft): false-alarm: G4PVPlacement (:123-127) registers itself in Geant4's G4PhysicalVolumeStore and is owned by it; intentional Geant4 idiom. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:84:7: note: Assuming the condition is false
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:84:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:106:7: note: Assuming 'vol' is non-null
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:106:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:124:7: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:130:7: note: Assuming field 'm_skipDSTGeometryExport' is 0
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:130:3: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:135:1: note: Potential leak of memory pointed to by 'gdml_phys'
  ```

- `simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:230:7` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'box_logic'
  - draft by Claude (draft): false-alarm: G4LogicalVolume registers itself in the G4LogicalVolumeStore and is owned by Geant4; box_logic is also passed to G4PVPlacement at :224. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:205:32: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:216:19: note: Assuming 'i' is >= field '_sciNum'
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:216:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:230:7: note: Potential leak of memory pointed to by 'box_logic'
  ```

- `simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:106:3` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'pstof_log_vol'
  - draft by Claude (draft): false-alarm: G4LogicalVolume (:57) registers in G4LogicalVolumeStore, which owns it; the analyzer's nrows==0 path also skips the placement loop (:64). (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:57:36: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:22: note: Assuming 'irow' is >= field 'nrows'
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:106:3: note: Potential leak of memory pointed to by 'pstof_log_vol'
  ```

- `simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:69:37` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'vol'
  - draft by Claude (draft): false-alarm: G4PVPlacement (:97) registers itself with the mother logical volume and G4PhysicalVolumeStore, which owns it; standard Geant4 idiom. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:22: note: Assuming 'irow' is < field 'nrows'
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:69:24: note: Assuming 'imod' is < field 'nmod'
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:69:5: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:74:11: note: 'rowtype' is equal to 0
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:74:7: note: Taking true branch
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:97:32: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:98:11: note: Assuming field 'IsActive' is 0
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:98:7: note: Taking false branch
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:69:37: note: Potential leak of memory pointed to by 'vol'
  ```


### simulation/g4simulation/g4eval

- `offline/framework/phool/PHPointerList.h:90:16` `clang-analyzer-core.NullDereference`: Array access (via field 'items') results in a null pointer dereference
  - draft by Claude (draft): false-alarm: Loop at :88 needs nItems>0 but items=nullptr only when maxNItems==0 (:79-85); invariant nItems<=maxNItems (ctor :61-63) makes that impossible. (Claude (draft), 2026-12-13)

  ```
    path 1 of 3:
      simulation/g4simulation/g4eval/TrackEvaluation.cc:372:7: note: Assuming 'dstNode' is non-null
      simulation/g4simulation/g4eval/TrackEvaluation.cc:372:3: note: Taking false branch
      simulation/g4simulation/g4eval/TrackEvaluation.cc:379:3: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      simulation/g4simulation/g4eval/TrackEvaluation.cc:379:3: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
    path 2 of 3:
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:29:7: note: Assuming the condition is false
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:29:3: note: Taking false branch
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:36:7: note: Assuming 'dstNode' is non-null
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:36:3: note: Taking false branch
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:43:3: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      simulation/g4simulation/g4eval/DSTTrackInfoWriter.cc:43:3: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
    path 3 of 3:
      simulation/g4simulation/g4eval/DSTEmulator.cc:477:7: note: Assuming 'dstNode' is non-null
      simulation/g4simulation/g4eval/DSTEmulator.cc:477:3: note: Taking false branch
      simulation/g4simulation/g4eval/DSTEmulator.cc:484:3: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      simulation/g4simulation/g4eval/DSTEmulator.cc:484:3: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
  ```

- `simulation/g4simulation/g4eval/MomentumEvaluator.cc:405:60` `clang-analyzer-core.BitwiseShift`: Left shift by '4294967263' overflows the capacity of 'unsigned int'
  - draft by Claude (draft): false-alarm: Path needs get_layer() to return >=32 at :399 yet negative at :405; it's a plain getter, same value, so (layer-32U) is in 0..31 given :403 (<64). (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:368:3: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:378:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:384:9: note: Assuming 'layer' is >= field 'n_inner_layers'
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:384:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:388:9: note: Assuming the condition is false
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:388:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:394:9: note: Assuming the condition is false
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:394:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:399:9: note: Assuming the condition is false
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:399:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:403:14: note: Assuming the condition is true
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:403:10: note: Taking true branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:405:60: note: The result of left shift is undefined because the right operand '4294967263' is not smaller than 32, the capacity of 'unsigned int'
  ```

- `simulation/g4simulation/g4eval/MomentumEvaluator.cc:401:58` `clang-analyzer-core.BitwiseShift`: Left shift by '4294967295' overflows the capacity of 'unsigned int'
  - draft by Claude (draft): false-alarm: Max value comes only from base PHG4Hit::get_layer default (PHG4Hit.h:42); real hits override it, and the shift at :401 is guarded by get_layer()<32 at :399. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:368:3: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:378:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:384:9: note: Assuming 'layer' is >= field 'n_inner_layers'
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:384:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:388:9: note: Assuming the condition is false
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:388:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:394:9: note: Assuming the condition is false
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:394:5: note: Taking false branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:399:9: note: Assuming the condition is true
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:399:5: note: Taking true branch
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:401:62: note: Calling 'PHG4Hit::get_layer'
      simulation/g4simulation/g4main/PHG4Hit.h:42:51: note: Calling 'numeric_limits::max'
      /cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/gcc/14.2.0-2f0a0/x86_64-el9/lib/gcc/x86_64-pc-linux-gnu/14.2.0/../../../../include/c++/14.2.0/limits:1135:37: note: Returning the value 4294967295
      simulation/g4simulation/g4main/PHG4Hit.h:42:51: note: Returning from 'numeric_limits::max'
      simulation/g4simulation/g4main/PHG4Hit.h:42:44: note: Returning the value 4294967295
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:401:62: note: Returning from 'PHG4Hit::get_layer'
      simulation/g4simulation/g4eval/MomentumEvaluator.cc:401:58: note: The result of left shift is undefined because the right operand '4294967295' is not smaller than 32, the capacity of 'unsigned int'
  ```

- `simulation/g4simulation/g4eval/SvtxEvaluator.cc:484:22` `clang-analyzer-deadcode.DeadStores`: Value stored to 'clustereval' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxEvaluator.cc:484:22: note: Value stored to 'clustereval' during its initialization is never read
  ```

- `simulation/g4simulation/g4eval/SvtxEvaluator.cc:2012:17` `clang-analyzer-deadcode.DeadStores`: Value stored to 'e' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxEvaluator.cc:2012:17: note: Value stored to 'e' during its initialization is never read
  ```

- `simulation/g4simulation/g4eval/SvtxEvaluator.cc:3222:17` `clang-analyzer-deadcode.DeadStores`: Value stored to 'eta' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxEvaluator.cc:3222:17: note: Value stored to 'eta' is never read
  ```

- `simulation/g4simulation/g4eval/SvtxEvaluator.cc:3221:17` `clang-analyzer-deadcode.DeadStores`: Value stored to 'phi' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxEvaluator.cc:3221:17: note: Value stored to 'phi' is never read
  ```

- `simulation/g4simulation/g4eval/SvtxEvaluator.cc:483:20` `clang-analyzer-deadcode.DeadStores`: Value stored to 'trackeval' during its initialization is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxEvaluator.cc:483:20: note: Value stored to 'trackeval' during its initialization is never read
  ```

- `simulation/g4simulation/g4eval/SvtxTruthEval.cc:662:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'gr' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4eval/SvtxTruthEval.cc:662:9: note: Value stored to 'gr' is never read
  ```


### simulation/g4simulation/g4gdml

- `simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:166:46`, `simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:226:43`, `simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:1030:12` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): false-alarm: Only caller PHG4GDMLWriteSolids.cc:1026-1028 passes booleanPtr from an if-initialized dynamic_cast, so it is non-null inside the if. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:7: note: Assuming 'boolean' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:157:52: note: 'boolean' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:157:8: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:161:46: note: 'boolean' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:161:8: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:166:46: note: Called C++ object pointer is null
  ```


  ```
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:7: note: Assuming 'boolean' is non-null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:3: note: Taking true branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:166:3: note: 'firstPtr' initialized here
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:176:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:178:9: note: 'displaced' is <= 8
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:178:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:188:27: note: Assuming 'disp' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:188:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:196:5: note:  Execution continues on line 198
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:199:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:201:9: note: 'displaced' is <= 'maxTransforms'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:201:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:211:27: note: Assuming 'disp' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:211:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:219:5: note:  Execution continues on line 222
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:226:43: note: Called C++ object pointer is null
  ```


  ```
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:7: note: Assuming 'boolean' is non-null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:153:3: note: Taking true branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:176:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:178:9: note: 'displaced' is <= 8
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:178:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:188:27: note: Assuming 'disp' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:188:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:196:5: note:  Execution continues on line 198
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:199:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:201:9: note: 'displaced' is <= 'maxTransforms'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:201:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:211:27: note: Assuming 'disp' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:211:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:219:5: note:  Execution continues on line 222
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:222:3: note: Calling 'PHG4GDMLWriteSolids::AddSolid'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:1024:3: note: Value assigned to 'solidPtr'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:1026:35: note: Assuming 'booleanPtr' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:1026:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteSolids.cc:1030:12: note: Called C++ object pointer is null
  ```

- `simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:512:42` `clang-analyzer-core.CallAndMessage`: Called C++ object pointer is null
  - draft by Claude (draft): false-alarm: solidPtr comes from volumePtr->GetSolid() (:454); a G4LogicalVolume always holds a solid, so null needs an invalid volume tree. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:442:7: note: Assuming the condition is false
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:442:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:448:3: note: Assuming field 'config' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:448:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:449:7: note: Assuming the condition is false
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:449:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:454:3: note: 'solidPtr' initialized here
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:461:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:463:9: note: 'trans' is <= 'maxTransforms'
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:463:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:470:27: note: Assuming 'refl' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:470:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:478:27: note: 'disp' is null
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:478:5: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:487:5: note:  Execution continues on line 491
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:493:7: note: Assuming the condition is false
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:493:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:504:7: note: 'trans' is <= 0
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:504:3: note: Taking false branch
      simulation/g4simulation/g4gdml/PHG4GDMLWriteStructure.cc:512:42: note: Called C++ object pointer is null
  ```


### simulation/g4simulation/g4main

- `simulation/g4simulation/g4main/EicEventHeader.cc:20:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - draft by Claude (draft): false-alarm: PROPERTY (EicEventHeader.h:47) is an unscoped enum without a fixed type, so 0 lies inside the bit-width value range (highest enumerator not read). (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/EicEventHeader.h:47:8: note: enum declared here
      simulation/g4simulation/g4main/EicEventHeader.cc:14:3: note: Assuming 'evthead' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4main/EicEventHeader.cc:14:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4main/EicEventHeader.cc:18:8: note: 'ic' initialized to 0
      simulation/g4simulation/g4main/EicEventHeader.cc:18:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4main/EicEventHeader.cc:20:24: note: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  ```

- `simulation/g4simulation/g4main/PHG4Hit.cc:28:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - draft by Claude (draft): false-alarm: Unscoped non-fixed enum whose largest enumerator is prop_MAX_NUMBER=255 (PHG4Hit.h:177), so the value range is 0..255 and ic (0..254) at PHG4Hit.cc:26-28 is valid. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Hit.h:102:8: note: enum declared here
      simulation/g4simulation/g4main/PHG4Hit.cc:11:3: note: Assuming 'g4hit' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4main/PHG4Hit.cc:11:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4main/PHG4Hit.cc:12:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4main/PHG4Hit.cc:12:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4main/PHG4Hit.cc:12:3: note: Loop condition is false. Execution continues on line 19
      simulation/g4simulation/g4main/PHG4Hit.cc:26:8: note: 'ic' initialized to 0
      simulation/g4simulation/g4main/PHG4Hit.cc:26:3: note: Loop condition is true.  Entering loop body
      simulation/g4simulation/g4main/PHG4Hit.cc:28:24: note: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  ```

- `simulation/g4simulation/g4main/PHG4HitEval.cc:21:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4HitEval::CopyFrom' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4HitEval: the call in its construction runs PHG4HitEval::CopyFrom, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4HitEval.cc:21:3: note: Call to virtual method 'PHG4HitEval::CopyFrom' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:551:32` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'theScintillationProcess'
  - draft by Claude (draft): false-alarm: G4Scintillation registers in G4ProcessTable on construction and is owned by Geant4; also handed to pmanager->AddProcess at PHG4Reco.cc:542. Created once at init. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:333:7: note: 'InitRunDone' is 0
      simulation/g4simulation/g4main/PHG4Reco.cc:333:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:338:7: note: Assuming the condition is false
      simulation/g4simulation/g4main/PHG4Reco.cc:338:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:360:7: note: 'field_ret' is equal to EVENT_OK
      simulation/g4simulation/g4main/PHG4Reco.cc:360:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:379:7: note: Assuming the condition is false
      simulation/g4simulation/g4main/PHG4Reco.cc:379:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:400:7: note: Assuming field 'm_disableUserActions' is false
      simulation/g4simulation/g4main/PHG4Reco.cc:400:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:420:7: note: Assuming field 'm_disableUserActions' is true
      simulation/g4simulation/g4main/PHG4Reco.cc:420:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:440:7: note: Assuming field 'm_disableUserActions' is true
      simulation/g4simulation/g4main/PHG4Reco.cc:440:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:461:7: note: Assuming field 'm_disableUserActions' is true
      simulation/g4simulation/g4main/PHG4Reco.cc:461:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:483:7: note: Assuming field 'm_disableUserActions' is true
      simulation/g4simulation/g4main/PHG4Reco.cc:483:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:493:7: note: Assuming 'emSaturation' is non-null
      simulation/g4simulation/g4main/PHG4Reco.cc:493:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4Reco.cc:503:46: note: Memory is allocated
      simulation/g4simulation/g4main/PHG4Reco.cc:530:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4main/PHG4Reco.cc:551:32: note: Potential leak of memory pointed to by 'theScintillationProcess'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:1006:78` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'a' is used in the enclosing expression, the value is never actually read from 'a'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1006:78: note: Although the value stored to 'a' is used in the enclosing expression, the value is never actually read from 'a'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:801:49`, `simulation/g4simulation/g4main/PHG4Reco.cc:806:55`, `simulation/g4simulation/g4main/PHG4Reco.cc:817:69`, `simulation/g4simulation/g4main/PHG4Reco.cc:822:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:830:69`, `simulation/g4simulation/g4main/PHG4Reco.cc:838:45`, `simulation/g4simulation/g4main/PHG4Reco.cc:843:41`, `simulation/g4simulation/g4main/PHG4Reco.cc:846:59`, `simulation/g4simulation/g4main/PHG4Reco.cc:851:56`, `simulation/g4simulation/g4main/PHG4Reco.cc:861:47`, `simulation/g4simulation/g4main/PHG4Reco.cc:872:47`, `simulation/g4simulation/g4main/PHG4Reco.cc:883:47`, `simulation/g4simulation/g4main/PHG4Reco.cc:891:49`, `simulation/g4simulation/g4main/PHG4Reco.cc:899:57`, `simulation/g4simulation/g4main/PHG4Reco.cc:904:49`, `simulation/g4simulation/g4main/PHG4Reco.cc:910:49`, `simulation/g4simulation/g4main/PHG4Reco.cc:916:53`, `simulation/g4simulation/g4main/PHG4Reco.cc:935:51`, `simulation/g4simulation/g4main/PHG4Reco.cc:969:40`, `simulation/g4simulation/g4main/PHG4Reco.cc:979:30`, `simulation/g4simulation/g4main/PHG4Reco.cc:989:29`, `simulation/g4simulation/g4main/PHG4Reco.cc:996:29`, `simulation/g4simulation/g4main/PHG4Reco.cc:1002:31`, `simulation/g4simulation/g4main/PHG4Reco.cc:1008:36`, `simulation/g4simulation/g4main/PHG4Reco.cc:1016:77`, `simulation/g4simulation/g4main/PHG4Reco.cc:1022:29` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:801:49: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:806:55: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:817:69: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:822:71: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:830:69: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:838:45: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:843:41: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:846:59: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:851:56: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:861:47: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:872:47: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:883:47: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:891:49: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:899:57: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:904:49: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:910:49: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:916:53: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:935:51: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:969:40: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:979:30: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:989:29: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:996:29: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1002:31: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1008:36: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1016:77: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1022:29: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:818:50`, `simulation/g4simulation/g4main/PHG4Reco.cc:819:93`, `simulation/g4simulation/g4main/PHG4Reco.cc:847:32`, `simulation/g4simulation/g4main/PHG4Reco.cc:848:34`, `simulation/g4simulation/g4main/PHG4Reco.cc:936:80`, `simulation/g4simulation/g4main/PHG4Reco.cc:937:90`, `simulation/g4simulation/g4main/PHG4Reco.cc:949:28`, `simulation/g4simulation/g4main/PHG4Reco.cc:950:27`, `simulation/g4simulation/g4main/PHG4Reco.cc:986:104`, `simulation/g4simulation/g4main/PHG4Reco.cc:1017:44`, `simulation/g4simulation/g4main/PHG4Reco.cc:1018:94`, `simulation/g4simulation/g4main/PHG4Reco.cc:1023:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:1024:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:1025:71` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:818:50: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:819:93: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:847:32: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:848:34: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:936:80: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:937:90: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:949:28: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:950:27: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:986:104: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1017:44: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1018:94: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1023:72: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1024:71: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1025:71: note: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:943:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:944:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:958:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:959:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:960:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:961:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:990:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:991:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:992:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:993:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:997:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:998:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:1003:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:1004:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:1011:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:1012:25`, `simulation/g4simulation/g4main/PHG4Reco.cc:1013:71` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:943:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:944:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:958:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:959:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:960:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:961:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:990:72: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:991:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:992:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:993:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:997:72: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:998:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1003:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1004:73: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1011:72: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1012:25: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1013:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:801:76`, `simulation/g4simulation/g4main/PHG4Reco.cc:806:81`, `simulation/g4simulation/g4main/PHG4Reco.cc:817:118`, `simulation/g4simulation/g4main/PHG4Reco.cc:822:98`, `simulation/g4simulation/g4main/PHG4Reco.cc:830:96`, `simulation/g4simulation/g4main/PHG4Reco.cc:838:71`, `simulation/g4simulation/g4main/PHG4Reco.cc:843:67`, `simulation/g4simulation/g4main/PHG4Reco.cc:846:106`, `simulation/g4simulation/g4main/PHG4Reco.cc:851:81`, `simulation/g4simulation/g4main/PHG4Reco.cc:861:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:872:72`, `simulation/g4simulation/g4main/PHG4Reco.cc:883:73`, `simulation/g4simulation/g4main/PHG4Reco.cc:891:75`, `simulation/g4simulation/g4main/PHG4Reco.cc:899:84`, `simulation/g4simulation/g4main/PHG4Reco.cc:904:75`, `simulation/g4simulation/g4main/PHG4Reco.cc:910:75`, `simulation/g4simulation/g4main/PHG4Reco.cc:916:79`, `simulation/g4simulation/g4main/PHG4Reco.cc:935:77`, `simulation/g4simulation/g4main/PHG4Reco.cc:942:62`, `simulation/g4simulation/g4main/PHG4Reco.cc:948:52`, `simulation/g4simulation/g4main/PHG4Reco.cc:957:56`, `simulation/g4simulation/g4main/PHG4Reco.cc:969:67`, `simulation/g4simulation/g4main/PHG4Reco.cc:979:56`, `simulation/g4simulation/g4main/PHG4Reco.cc:985:95`, `simulation/g4simulation/g4main/PHG4Reco.cc:989:56`, `simulation/g4simulation/g4main/PHG4Reco.cc:996:56`, `simulation/g4simulation/g4main/PHG4Reco.cc:1002:60`, `simulation/g4simulation/g4main/PHG4Reco.cc:1009:36`, `simulation/g4simulation/g4main/PHG4Reco.cc:1016:102`, `simulation/g4simulation/g4main/PHG4Reco.cc:1022:56` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:801:76: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:806:81: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:817:118: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:822:98: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:830:96: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:838:71: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:843:67: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:846:106: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:851:81: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:861:72: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:872:72: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:883:73: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:891:75: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:899:84: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:904:75: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:910:75: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:916:79: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:935:77: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:942:62: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:948:52: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:957:56: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:969:67: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:979:56: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:985:95: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:989:56: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:996:56: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1002:60: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1009:36: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1016:102: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1022:56: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```

- `simulation/g4simulation/g4main/PHG4Reco.cc:1006:69` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'z' is used in the enclosing expression, the value is never actually read from 'z'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4Reco.cc:1006:69: note: Although the value stored to 'z' is used in the enclosing expression, the value is never actually read from 'z'
  ```

- `simulation/g4simulation/g4main/PHG4TruthInfoContainer.cc:13:53` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4TruthInfoContainer::Reset' during destruction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4TruthInfoContainer: the call in its destruction runs PHG4TruthInfoContainer::Reset, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4TruthInfoContainer.cc:13:53: note: Call to virtual method 'PHG4TruthInfoContainer::Reset' during destruction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4main/PHG4VtxPointv2.h:30:5` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4VtxPointv2::set_process' during construction bypasses virtual dispatch
  - draft by rule (draft): false-alarm: no class derives from PHG4VtxPointv2: the call in its construction runs PHG4VtxPointv2::set_process, as intended (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:41:22: note: Calling 'PHG4TruthTrackingAction::AddParticle'
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:264:7: note: Assuming the condition is false
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:264:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:285:7: note: Assuming the condition is false
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:285:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:308:23: note: Calling 'PHG4TruthTrackingAction::AddVertex'
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:352:19: note: '?' condition is true
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:361:7: note: Assuming the condition is false
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:361:3: note: Taking false branch
      simulation/g4simulation/g4main/PHG4TruthTrackingAction.cc:367:29: note: Calling constructor for 'PHG4VtxPointv2'
      simulation/g4simulation/g4main/PHG4VtxPointv2.h:30:5: note: Call to virtual method 'PHG4VtxPointv2::set_process' during construction bypasses virtual dispatch
  ```


### simulation/g4simulation/g4mvtx

- `simulation/g4simulation/g4mvtx/PHG4EICMvtxSubsystem.cc:130:51`, `simulation/g4simulation/g4mvtx/PHG4EICMvtxSubsystem.cc:151:53` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4mvtx/PHG4EICMvtxSubsystem.cc:130:51: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```


  ```
      simulation/g4simulation/g4mvtx/PHG4EICMvtxSubsystem.cc:151:53: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```

- `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:93:46`, `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:101:49`, `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:111:46` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:93:46: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:101:49: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:111:46: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```

- `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:94:35`, `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:101:75`, `simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:112:35` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:94:35: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:101:75: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4mvtx/PHG4MvtxSupport.cc:112:35: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


### simulation/g4simulation/g4tpc

- `offline/framework/phool/PHPointerList.h:90:16` `clang-analyzer-core.NullDereference`: Array access (via field 'items') results in a null pointer dereference
  - draft by Claude (draft): false-alarm: Copy-assign at PHPointerList.h:79-90 can only hit items==nullptr when maxNItems==0, so nItems==0 and the loop body is unreachable. (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:205:8: note: Field 'm_g4truthinfo' is non-null
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:205:3: note: Taking false branch
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:224:8: note: 'g4hit' is non-null
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:224:3: note: Taking false branch
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:233:8: note: Field 'm_track_map' is null
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:233:3: note: Taking true branch
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:238:9: note: Assuming 'dstNode' is non-null
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:238:5: note: Taking false branch
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:245:5: note: Calling implicit copy assignment operator for 'PHNodeIterator'
      simulation/g4simulation/g4tpc/PHG4TpcDirectLaser.cc:245:5: note: Calling copy assignment operator for 'PHPointerList<PHNode>'
      offline/framework/phool/PHPointerList.h:76:3: note: Taking true branch
      offline/framework/phool/PHPointerList.h:79:9: note: Assuming field 'maxNItems' is <= 0
      offline/framework/phool/PHPointerList.h:79:5: note: Taking false branch
      offline/framework/phool/PHPointerList.h:85:7: note: Null pointer value stored to 'iter.subNodeList.items'
      offline/framework/phool/PHPointerList.h:88:24: note: Assuming 'i' is < field 'nItems'
      offline/framework/phool/PHPointerList.h:88:5: note: Loop condition is true.  Entering loop body
      offline/framework/phool/PHPointerList.h:90:16: note: Array access (via field 'items') results in a null pointer dereference
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:164:43`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:168:41`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:173:55` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:164:43: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:168:41: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:173:55: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:165:71`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:166:71`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:169:70`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:174:77`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:175:77` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:165:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:166:71: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:169:70: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:174:77: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:175:77: note: Although the value stored to 'natoms' is used in the enclosing expression, the value is never actually read from 'natoms'
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:164:96`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:168:69`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:173:82`, `simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:191:88` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:164:96: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:168:69: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:173:82: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4tpc/PHG4TpcDetector.cc:191:88: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:223:3` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'composite'
  - draft by Claude (draft): false-alarm: new G4Material (:213) registers in Geant4's global G4Material table, which owns it; the pointer is intentionally dropped (:222-223). (Claude (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:83:3: note: Assuming field 'm_DisplayAction' is non-null
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:83:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:85:10: note: Assuming the condition is true
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:85:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:86:22: note: Calling 'PHG4TpcEndCapDetector::ConstructEndCapAssembly'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:146:7: note: Assuming the condition is true
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:146:3: note: Taking true branch
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:148:5: note: Calling 'PHG4TpcEndCapDetector::CreateCompositeMaterial'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:186:7: note: Assuming the condition is false
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:186:3: note: Taking false branch
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:193:10: note: Assuming the condition is true
      /usr/include/assert.h:138:27: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:193:3: note: '?' condition is true
      /usr/include/assert.h:138:7: note: expanded from macro 'assert'
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:198:46: note: Assuming the condition is false
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:198:3: note: Loop condition is false. Execution continues on line 212
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:213:27: note: Memory is allocated
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:216:46: note: Assuming the condition is false
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:216:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:223:3: note: Potential leak of memory pointed to by 'composite'
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:635:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'starting_electronics' is never read
  - draft by rule (draft): false-alarm: not a bug: a value stored and never read (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcEndCapDetector.cc:635:7: note: Value stored to 'starting_electronics' is never read
  ```

- `simulation/g4simulation/g4tpc/PHG4TpcPadPlaneReadout.cc:192:7` `clang-analyzer-security.FloatLoopCounter`: Variable 'i' with floating point type 'Double_t' should not be used as a loop counter
  - draft by rule (draft): false-alarm: not a bug: a float loop counter (style) (rule (draft), 2026-12-13)

  ```
      simulation/g4simulation/g4tpc/PHG4TpcPadPlaneReadout.cc:192:7: note: Variable 'i' with floating point type 'Double_t' should not be used as a loop counter
  ```
