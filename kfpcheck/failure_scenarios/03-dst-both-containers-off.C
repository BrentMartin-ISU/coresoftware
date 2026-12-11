#include "common.C"

// saveDST with both the track and the particle container switched off: not registered, the job runs to the end
void kfpcheck_scenario()
{
  kfpcheck_only_kpi();
  HeavyFlavorReco::run_Kpi_reco = false;  // only the module below
  auto *kfp = kfpcheck_module("dst_both_off");
  kfp->saveDST();
  kfp->saveTrackContainer(false);
  kfp->saveParticleContainer(false);
  Fun4AllServer::instance()->registerSubsystem(kfp);
}
