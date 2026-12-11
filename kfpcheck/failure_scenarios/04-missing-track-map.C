#include "common.C"

// The Kpi channel reads a track map that does not exist: KFParticle is off for the run, every event is processed
void kfpcheck_scenario()
{
  kfpcheck_only_kpi();
  HeavyFlavorReco::momReweightTrackMap = "KFPCHECK_NO_SUCH_MAP";  // NNScaleMap is already registered with the real name
}
