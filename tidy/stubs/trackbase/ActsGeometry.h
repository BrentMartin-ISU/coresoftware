// clang-tidy stand-in for <trackbase/ActsGeometry.h>: the real header needs ACTS + Eigen.
// Declares only what KFParticle_sPHENIX uses (getGlobalPosition returning something with x/y/z).
// Eigen::Vector3f is in stubs/Eigen/Dense.
#pragma once
#include <trackbase/TrkrDefs.h>
class TrkrCluster;
namespace Acts
{
  struct Vector3
  {
    double x() const;
    double y() const;
    double z() const;
  };
}  // namespace Acts
class ActsGeometry
{
 public:
  Acts::Vector3 getGlobalPosition(TrkrDefs::cluskey key, TrkrCluster* cluster, short int crossing = 0) const;
};

