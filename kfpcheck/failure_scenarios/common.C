// kfp_check failure scenarios: helpers for the scenario files.
// A scenario runs inside Fun4All_HF.C (same DST, conditions, geometry and track rescaling as the comparison
// jobs): Fun4All_HF.C loads the file named by KFPCHECK_SCENARIO and calls kfpcheck_scenario() just before the
// KFParticle modules are made, so a scenario only changes channel settings or adds modules of its own.
// Fun4AllServer::registerSubsystem runs Init at once, so settings must be made before a module is registered.

// Only the D0 -> K- pi+ channel (Kpi_reco) runs, as in the comparison jobs
void kfpcheck_only_kpi()
{
  using namespace HeavyFlavorReco;
  run_pipi_reco = run_KK_reco = run_ppi_reco = run_Kpipi_reco = run_KKpi_reco = run_pKpi_reco = false;
  run_Lambdapi_reco = run_ee_reco = false;
  run_Kpi_reco = true;
}

// A D0 -> K- pi+ module of the scenario's own; the caller breaks it, then registers it
KFParticle_sPHENIX *kfpcheck_module(const std::string &name)
{
  auto *kfp = new KFParticle_sPHENIX(name);
  kfp->setDecayDescriptor(HeavyFlavorReco::Kpi_decay_descriptor);
  kfp->saveOutput(false);
  return kfp;
}
