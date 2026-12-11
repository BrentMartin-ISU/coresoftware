#include "common.C"

// The Kpi channel with a daughter that is not a particle: KFParticle is not registered, the job runs to the end
void kfpcheck_scenario()
{
  kfpcheck_only_kpi();
  HeavyFlavorReco::Kpi_decay_descriptor = "[D0 -> K^- notAParticle^+]cc";
}
