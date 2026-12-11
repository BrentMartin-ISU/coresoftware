#include "common.C"

// The Kpi channel with an empty decay descriptor: KFParticle is not registered, the job runs to the end
void kfpcheck_scenario()
{
  kfpcheck_only_kpi();
  HeavyFlavorReco::Kpi_decay_descriptor = "";
}
