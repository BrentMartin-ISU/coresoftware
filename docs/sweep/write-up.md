# clang-analyzer sweep

cases: ok on ana.590, 2026-12-13T22:12:36+00:00

## Blind spots

What the sweep cannot see (the rebuilt-bug cases it misses, `tidy/cases/expected.toml`):

| case | why the sweep misses it |
|---|---|
| clone_leak | the allocation is in a virtual CloneMe() defined in another file, so the leak checker cannot see it |
| filter_rejects_valid | a logic bug: no checker knows that intermediates should skip the PID filter |
| null_after_check_cout | std::cout on the null branch hides the report: the analyzer inlines libstdc++ and loses the path (clang --analyze with c++-stdlib-inlining=false reports it) |
| null_return_unchecked | suppress-null-return-paths (analyzer default): a null that comes back from a called function is not reported |
| overflow_after_guard | no array-bounds check among the enabled analyzer checks |

## Packages

| package | files | built failures | not built | hits | real | unsure | false-alarm | without verdict | |
|---|---|---|---|---|---|---|---|---|---|
| offline/packages/KFParticle_sPHENIX | 11 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | not done |
| offline/packages/trackreco | 68 | 0 | 4 | 16 | 0 | 0 | 0 | 16 | not done |
| simulation/g4simulation/g4detectors | 111 | 0 | 0 | 32 | 0 | 0 | 0 | 32 | not done |

131 packages never run

## offline/packages/KFParticle_sPHENIX

not done: 2 hits without a verdict

2 hits; 5 blind spots (see Blind spots); run 2026-12-13T21:24:37+00:00

### needs a verdict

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


## offline/packages/trackreco

not done: 16 hits without a verdict

16 hits; 5 blind spots (see Blind spots); run 2026-12-13T21:37:43+00:00
not built: `offline/packages/trackreco/AssocInfoContainer.cc`, `offline/packages/trackreco/AssocInfoContainerv1.cc`, `offline/packages/trackreco/PHActsGSF.cc`, `offline/packages/trackreco/PHTrackSetCopyMerging.cc`
failed to compile: `offline/packages/trackbase/ActsGsfTrackFittingAlgorithm.h`

### needs a verdict

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/release/release_ana/ana.590/include/Acts/EventData/SpacePointContainer2.hpp:73:1` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '49152' provided to the cast expression is not in the valid range of values for 'SpacePointColumns'
  - no verdict yet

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
  - no verdict yet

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
  - no verdict yet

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

- `offline/framework/phool/PHPointerList.h:90:16` `clang-analyzer-core.NullDereference`: Array access (via field 'items') results in a null pointer dereference
  - no verdict yet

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
  - no verdict yet

  ```
      offline/packages/trackreco/AssocInfoContainerv1.cc:8:49: note: Call to virtual method 'AssocInfoContainerv1::Reset' during destruction bypasses virtual dispatch
  ```

- `offline/packages/trackreco/PHActsSiliconSeeding.cc:574:12` `clang-analyzer-deadcode.DeadStores`: Value stored to 'z' during its initialization is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHActsSiliconSeeding.cc:574:12: note: Value stored to 'z' during its initialization is never read
  ```

- `offline/packages/trackreco/PHActsTrkFitter.cc:543:15` `clang-analyzer-deadcode.DeadStores`: Value stored to 'this_crossing' during its initialization is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHActsTrkFitter.cc:543:15: note: Value stored to 'this_crossing' during its initialization is never read
  ```

- `offline/packages/trackreco/PHCASeeding.cc:144:30`, `offline/packages/trackreco/PHCASeeding.cc:145:30` `clang-analyzer-deadcode.DeadStores`: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  - no verdict yet

  ```
      offline/packages/trackreco/PHCASeeding.cc:144:30: note: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  ```


  ```
      offline/packages/trackreco/PHCASeeding.cc:145:30: note: Although the value stored to '_dphi' is used in the enclosing expression, the value is never actually read from '_dphi'
  ```

- `offline/packages/trackreco/PHCosmicSiliconPropagator.cc:216:7` `clang-analyzer-deadcode.DeadStores`: Value stored to 'nClusters' is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHCosmicSiliconPropagator.cc:216:7: note: Value stored to 'nClusters' is never read
  ```

- `offline/packages/trackreco/PHGenFitTrkFitter.cc:882:10` `clang-analyzer-deadcode.DeadStores`: Value stored to 'dv2' during its initialization is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHGenFitTrkFitter.cc:882:10: note: Value stored to 'dv2' during its initialization is never read
  ```

- `offline/packages/trackreco/PHGenFitTrkFitter.cc:879:10` `clang-analyzer-deadcode.DeadStores`: Value stored to 'v' during its initialization is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHGenFitTrkFitter.cc:879:10: note: Value stored to 'v' during its initialization is never read
  ```

- `offline/packages/trackreco/PHStreakFinder.cc:348:3` `clang-analyzer-security.FloatLoopCounter`: Variable 'ix' with floating point type 'float' should not be used as a loop counter
  - no verdict yet

  ```
      offline/packages/trackreco/PHStreakFinder.cc:348:3: note: Variable 'ix' with floating point type 'float' should not be used as a loop counter
  ```

- `offline/packages/trackreco/PHStreakFinder.cc:349:5` `clang-analyzer-security.FloatLoopCounter`: Variable 'iy' with floating point type 'float' should not be used as a loop counter
  - no verdict yet

  ```
      offline/packages/trackreco/PHStreakFinder.cc:349:5: note: Variable 'iy' with floating point type 'float' should not be used as a loop counter
  ```

- `offline/packages/trackreco/PHTruthClustering.cc:655:8` `clang-analyzer-deadcode.DeadStores`: Value stored to 'gr' is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHTruthClustering.cc:655:8: note: Value stored to 'gr' is never read
  ```

- `offline/packages/trackreco/PHTruthSiliconAssociation.cc:643:9` `clang-analyzer-deadcode.DeadStores`: Value stored to 'newphi' is never read
  - no verdict yet

  ```
      offline/packages/trackreco/PHTruthSiliconAssociation.cc:643:9: note: Value stored to 'newphi' is never read
  ```


## simulation/g4simulation/g4detectors

not done: 32 hits without a verdict

32 hits; 5 blind spots (see Blind spots); run 2026-12-13T21:40:39+00:00

### needs a verdict

- `/cvmfs/sphenix.sdcc.bnl.gov/alma9.2-gcc-14.2.0/opt/sphenix/core/geant4.10.07.p04/include/Geant4/G4ReferenceCountedHandle.hh:164:10` `clang-analyzer-cplusplus.NewDelete`: Attempt to delete released memory
  - no verdict yet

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
  - no verdict yet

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

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:47`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:61` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:47: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:61: note: Although the value stored to 'density' is used in the enclosing expression, the value is never actually read from 'density'
  ```

- `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:451:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:452:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:453:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:454:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:455:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:456:79`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:457:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:458:78`, `simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:459:79` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'fractionmass' is used in the enclosing expression, the value is never actually read from 'fractionmass'
  - no verdict yet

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
  - no verdict yet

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
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:165:74: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4BbcDetector.cc:450:88: note: Although the value stored to 'ncomponents' is used in the enclosing expression, the value is never actually read from 'ncomponents'
  ```

- `simulation/g4simulation/g4detectors/PHG4BlockCellReco.cc:47:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4BlockCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4BlockCellReco.cc:47:3: note: Call to virtual method 'PHG4BlockCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:74:51`, `simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:90:51` `clang-analyzer-deadcode.DeadStores`: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:74:51: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```


  ```
      simulation/g4simulation/g4detectors/PHG4CEmcTestBeamSubsystem.cc:90:51: note: Although the value stored to 'block_hits' is used in the enclosing expression, the value is never actually read from 'block_hits'
  ```

- `simulation/g4simulation/g4detectors/PHG4Cell.cc:17:24` `clang-analyzer-optin.core.EnumCastOutOfRange`: The value '0' provided to the cast expression is not in the valid range of values for 'PROPERTY'
  - no verdict yet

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
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4ConeSubsystem.cc:91:51: note: Although the value stored to 'cone_hits' is used in the enclosing expression, the value is never actually read from 'cone_hits'
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderCellReco.cc:42:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderCellReco.cc:42:3: note: Call to virtual method 'PHG4CylinderCellReco::SetDefaultParameters' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv1.cc:23:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv1::SetDefault' during construction bypasses virtual dispatch
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv1.cc:23:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv1::SetDefault' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv2.cc:25:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv2::SetDefault' during construction bypasses virtual dispatch
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv2.cc:25:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv2::SetDefault' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv3.cc:31:3` `clang-analyzer-optin.cplusplus.VirtualCall`: Call to virtual method 'PHG4CylinderGeom_Spacalv3::SetDefault' during construction bypasses virtual dispatch
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4CylinderGeom_Spacalv3.cc:31:3: note: Call to virtual method 'PHG4CylinderGeom_Spacalv3::SetDefault' during construction bypasses virtual dispatch
  ```

- `simulation/g4simulation/g4detectors/PHG4GDMLDetector.cc:135:1` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'gdml_phys'
  - no verdict yet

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
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:205:32: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:216:19: note: Assuming 'i' is >= field '_sciNum'
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:216:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4detectors/PHG4HcalDetector.cc:230:7: note: Potential leak of memory pointed to by 'box_logic'
  ```

- `simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:106:3` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'pstof_log_vol'
  - no verdict yet

  ```
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:57:36: note: Memory is allocated
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:22: note: Assuming 'irow' is >= field 'nrows'
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:64:3: note: Loop condition is false. Execution jumps to the end of the function
      simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:106:3: note: Potential leak of memory pointed to by 'pstof_log_vol'
  ```

- `simulation/g4simulation/g4detectors/PHG4PSTOFDetector.cc:69:37` `clang-analyzer-cplusplus.NewDeleteLeaks`: Potential leak of memory pointed to by 'vol'
  - no verdict yet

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
