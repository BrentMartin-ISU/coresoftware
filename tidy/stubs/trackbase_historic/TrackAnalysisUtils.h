// clang-tidy stand-in for <trackbase_historic/TrackAnalysisUtils.h>: the real header needs ACTS + Eigen.
// Same declarations as the real header for the two functions KFParticle_Tools.cc calls.
#pragma once
#include <trackbase/TrkrDefs.h>
class TrackSeed;
class TrkrClusterContainer;
class ActsGeometry;
namespace TrackAnalysisUtils
{
  float calc_dedx(TrackSeed* tpcseed, TrkrClusterContainer* clustermap, ActsGeometry* tgeometry,
                  const float thickness_per_region[4]);
  int get_cluster_count(const TrackSeed* seed, const TrkrDefs::TrkrId& trkrid);
}  // namespace TrackAnalysisUtils
