// Writes every CDB payload for one global tag and timestamp to a text file ("<key> <path>" per line),
// in the format CDBInterface::ReadCalibrationsFromFile reads back. Needs the CDB service (tunnel).
#include <ffamodules/CDBInterface.h>
#include <phool/recoConsts.h>

R__LOAD_LIBRARY(libffamodules.so)

void dump_conditions(const char *tag, unsigned long timestamp, const char *outFile)
{
  recoConsts *rc = recoConsts::instance();
  rc->set_StringFlag("CDB_GLOBALTAG", tag);
  rc->set_uint64Flag("TIMESTAMP", timestamp);
  CDBInterface::instance()->DumpCalibrations(outFile);
}
