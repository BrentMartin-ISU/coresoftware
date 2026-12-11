#include "common.C"

// The Kpi channel next to two broken modules: one not registered (empty descriptor), one registered but off for
// the run (missing track map). The Kpi output must be the same as in 05a.
void kfpcheck_scenario()
{
  kfpcheck_only_kpi();
  auto *empty = kfpcheck_module("broken_empty");
  empty->setDecayDescriptor("");
  Fun4AllServer::instance()->registerSubsystem(empty);
  auto *offRun = kfpcheck_module("broken_off_run");
  offRun->setTrackMapNodeName("KFPCHECK_NO_SUCH_MAP");
  Fun4AllServer::instance()->registerSubsystem(offRun);
}
