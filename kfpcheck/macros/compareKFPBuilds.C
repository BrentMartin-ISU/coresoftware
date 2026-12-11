// compareKFPBuilds.C
//
// Candidate-by-candidate comparison of KFParticle nTuples from two builds (e.g. local vs server).
//
//   root -l -b -q 'compareKFPBuilds.C+("local/", "server/")'                         // every .root file in both dirs
//   root -l -b -q 'compareKFPBuilds.C+("local_files.txt", "server_files.txt")'       // one path per line
//   root -l -b -q 'compareKFPBuilds.C+("l/Kpi_reco.root,l/pipi_reco.root", "s/")'    // comma-separated
//   root -l -b -q 'compareKFPBuilds.C+("a.root", "b.root", "DecayTree", 30)'         // a single pair
//
// The "+" is required: it compiles the macro with gcc (ACLiC). Cling mis-resolves gcc 14's std::pair constructors,
// so the implementation is hidden from it (#ifndef __CLING__). Compiled is also much faster on large files.
//
// Each argument can be a directory (all *.root directly inside it), a text file with one path per line
// ('#' starts a comment), a comma-separated list, or a single .root file. Files are paired by file name;
// files present on only one side are listed and skipped. If each side resolves to exactly one file, the two
// are compared whatever their names.
//
// A candidate is identified by (runNumber, eventNumber, all *_track_ID in branch order). The order matters:
// it is the mass hypothesis (K pi vs pi K on the same two tracks are different candidates).
// A lightweight nTuple (no eventNumber or track IDs) is compared row by row in file order instead: both
// sides read the same input in the same order, so row i must match row i.
//
// kfp_check copy: the two sides are labelled (labelA, labelB; default local / server). Leaves present on
// one side only count as a difference. The run ends with one line per differing or failed file pair,
//   KFPCOMPARE_DIFF <file name>
// then
//   KFPCOMPARE pairs=<n> differing=<k> failed=<f> unpaired=<u> base_entries=<entries in the labelA files>
// and exits 1 if k+f+u > 0, else 0.
//
// Per file pair:
//  1. counts, keys that appear more than once, event-number range per run
//  2. every candidate found in only one file, sorted into
//       A  the other file has no candidate at all in that event (missing event, or everything cut there)
//       B  the other file has the same tracks in another order (other mass hypothesis survived)
//       C  the other file has other candidates in that event (event was processed: a selection difference)
//     with the first nPrint printed in full
//  3. matched candidates: every leaf that differs, with count, max |diff| and max relative diff,
//     and the differing leaves of the first nPrint changed candidates
// Then one summary line per file pair.

#include <TFile.h>
#include <TLeaf.h>
#include <TLeafElement.h>
#include <TObjArray.h>
#include <TString.h>
#include <TSystem.h>
#include <TTree.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

// Cling only sees this declaration; the code below is compiled by gcc through ACLiC (the "+").
// Cling's own parse of it fails on gcc 14's std::pair, so running without "+" is not supported.
void compareKFPBuilds(const char *localSpec, const char *serverSpec, const char *treeName = "DecayTree", int nPrint = 20,
                      const char *labelA = "local", const char *labelB = "server");

#ifndef __CLING__

namespace cmpcand
{
  using EventKey = std::pair<int, int>;                        // run, event
  using Key = std::tuple<int, int, std::vector<int>>;          // run, event, track IDs in branch order
  using TrackSetKey = std::tuple<int, int, std::vector<int>>;  // run, event, sorted track IDs

  struct Sample
  {
    std::string label;
    TFile *file = nullptr;
    TTree *tree = nullptr;
    TLeaf *run = nullptr;
    TLeaf *event = nullptr;
    std::vector<TLeaf *> trackIDs;
    std::vector<std::string> trackIDNames;
    std::multimap<Key, Long64_t> byKey;
    std::set<TrackSetKey> trackSets;
    std::map<EventKey, int> nPerEvent;

    ~Sample()
    {
      if (file)
      {
        file->Close();
        delete file;
      }
    }
  };

  struct OneSided
  {
    int a = 0;
    int b = 0;
    int c = 0;
    int total() const { return a + b + c; }
  };

  struct Summary
  {
    std::string name;
    bool ok = false;
    bool rowByRow = false;
    Long64_t nLocal = 0;
    Long64_t nServer = 0;
    long matched = 0;
    long changed = 0;
    int leavesOneSided = 0;
    OneSided localOnly;
    OneSided serverOnly;
    bool differs() const
    {
      return changed > 0 || leavesOneSided > 0 || nLocal != nServer || localOnly.total() > 0 || serverOnly.total() > 0;
    }
  };

  std::string labelA = "local";  // the two sides' names in the report
  std::string labelB = "server";

  bool endsWith(const std::string &s, const std::string &suffix)
  {
    return s.size() >= suffix.size() && s.compare(s.size() - suffix.size(), suffix.size(), suffix) == 0;
  }

  std::string trim(const std::string &s)
  {
    const auto first = s.find_first_not_of(" \t\r\n");
    if (first == std::string::npos)
    {
      return "";
    }
    const auto last = s.find_last_not_of(" \t\r\n");
    return s.substr(first, last - first + 1);
  }

  std::string baseName(const std::string &path)
  {
    const auto slash = path.find_last_of('/');
    return slash == std::string::npos ? path : path.substr(slash + 1);
  }

  // Directory, list file, comma-separated list or single file -> list of .root paths
  std::vector<std::string> resolve(const std::string &spec)
  {
    std::vector<std::string> out;
    if (spec.find(',') != std::string::npos)
    {
      std::stringstream ss(spec);
      std::string item;
      while (std::getline(ss, item, ','))
      {
        for (const auto &p : resolve(trim(item)))
        {
          out.push_back(p);
        }
      }
      return out;
    }

    const std::string path = trim(spec);
    if (path.empty())
    {
      return out;
    }

    if (void *dir = gSystem->OpenDirectory(path.c_str()))
    {
      while (const char *entry = gSystem->GetDirEntry(dir))
      {
        const std::string name = entry;
        if (endsWith(name, ".root"))
        {
          out.push_back(path + (endsWith(path, "/") ? "" : "/") + name);
        }
      }
      gSystem->FreeDirectory(dir);
      std::sort(out.begin(), out.end());
      return out;
    }

    if (endsWith(path, ".root"))
    {
      out.push_back(path);
      return out;
    }

    std::ifstream list(path);
    if (!list)
    {
      printf("ERROR: '%s' is not a directory, a .root file or a readable list file\n", path.c_str());
      return out;
    }
    std::string line;
    while (std::getline(list, line))
    {
      const auto hash = line.find('#');
      if (hash != std::string::npos)
      {
        line.erase(hash);
      }
      line = trim(line);
      if (!line.empty())
      {
        out.push_back(line);
      }
    }
    return out;
  }

  bool open(Sample &s, const std::string &path, const char *treeName, const char *label)
  {
    s.label = label;
    s.file = TFile::Open(path.c_str(), "READ");
    if (!s.file || s.file->IsZombie())
    {
      printf("ERROR: cannot open %s file %s\n", label, path.c_str());
      return false;
    }
    s.tree = dynamic_cast<TTree *>(s.file->Get(treeName));
    if (!s.tree)
    {
      printf("ERROR: no tree '%s' in %s\n", treeName, path.c_str());
      return false;
    }
    s.run = s.tree->GetLeaf("runNumber");
    s.event = s.tree->GetLeaf("eventNumber");
    TObjArray *leaves = s.tree->GetListOfLeaves();
    for (int i = 0; i < leaves->GetEntriesFast(); ++i)
    {
      auto *leaf = static_cast<TLeaf *>(leaves->At(i));
      if (endsWith(leaf->GetName(), "_track_ID"))
      {
        s.trackIDs.push_back(leaf);
        s.trackIDNames.push_back(std::string(leaf->GetName()));
      }
    }
    return true;
  }

  bool hasKeys(const Sample &s) { return s.run && s.event && !s.trackIDs.empty(); }

  // Key pass: read only the key branches
  void index(Sample &s)
  {
    s.tree->SetBranchStatus("*", false);
    s.tree->SetBranchStatus("runNumber", true);
    s.tree->SetBranchStatus("eventNumber", true);
    for (const auto &name : s.trackIDNames)
    {
      s.tree->SetBranchStatus(name.c_str(), true);
    }
    const Long64_t n = s.tree->GetEntries();
    for (Long64_t i = 0; i < n; ++i)
    {
      s.tree->GetEntry(i);
      const int run = static_cast<int>(s.run->GetValue());
      const int evt = static_cast<int>(s.event->GetValue());
      std::vector<int> ids;
      ids.reserve(s.trackIDs.size());
      for (auto *leaf : s.trackIDs)
      {
        ids.push_back(static_cast<int>(leaf->GetValue()));
      }
      std::vector<int> sorted = ids;
      std::sort(sorted.begin(), sorted.end());
      s.trackSets.insert(TrackSetKey(run, evt, sorted));
      s.byKey.insert(std::make_pair(Key(run, evt, ids), i));
      ++s.nPerEvent[{run, evt}];
    }
    s.tree->SetBranchStatus("*", true);
  }

  std::string keyString(const Key &k)
  {
    std::string out = Form("run %d  event %d  tracks", std::get<0>(k), std::get<1>(k));
    for (int id : std::get<2>(k))
    {
      out += Form(" %d", id);
    }
    return out;
  }

  // Numeric leaves present in both trees with the same length (vector<> branches are skipped)
  std::vector<std::pair<TLeaf *, TLeaf *>> commonLeaves(const Sample &a, const Sample &b)
  {
    std::vector<std::pair<TLeaf *, TLeaf *>> out;
    TObjArray *leaves = a.tree->GetListOfLeaves();
    for (int i = 0; i < leaves->GetEntriesFast(); ++i)
    {
      auto *la = static_cast<TLeaf *>(leaves->At(i));
      if (dynamic_cast<TLeafElement *>(la))
      {
        continue;
      }
      TLeaf *lb = b.tree->GetLeaf(la->GetName());
      if (!lb || dynamic_cast<TLeafElement *>(lb) || la->GetLen() != lb->GetLen())
      {
        continue;
      }
      out.push_back(std::make_pair(la, lb));
    }
    return out;
  }

  // Leaves of HAVE that OTHER lacks, or has with another length; each is printed
  int oneSidedLeaves(const Sample &have, const Sample &other)
  {
    int n = 0;
    TObjArray *leaves = have.tree->GetListOfLeaves();
    for (int i = 0; i < leaves->GetEntriesFast(); ++i)
    {
      auto *l = static_cast<TLeaf *>(leaves->At(i));
      TLeaf *o = other.tree->GetLeaf(l->GetName());
      if (!o || o->GetLenStatic() != l->GetLenStatic())
      {
        printf("  leaf %s: %s\n", l->GetName(), o ? "other length on the two sides" : ("only in " + have.label).c_str());
        ++n;
      }
    }
    return n;
  }

  struct Stat
  {
    long n = 0;
    double maxAbs = 0;
    double maxRel = 0;
  };

  // Compares the entries currently loaded in both trees. Adds to STATS; appends the differing leaves to DETAIL
  // if it is given. True if any leaf differs.
  bool diffEntry(const std::vector<std::pair<TLeaf *, TLeaf *>> &leaves, std::vector<Stat> &stats, std::string *detail)
  {
    bool any = false;
    for (size_t k = 0; k < leaves.size(); ++k)
    {
      TLeaf *la = leaves[k].first;
      TLeaf *lb = leaves[k].second;
      for (int j = 0; j < la->GetLen(); ++j)
      {
        const double a = la->GetValue(j);
        const double b = lb->GetValue(j);
        if (a == b || (std::isnan(a) && std::isnan(b)))
        {
          continue;
        }
        const double absd = std::fabs(a - b);
        const double scale = std::max(std::fabs(a), std::fabs(b));
        const double rel = scale > 0 ? absd / scale : 0;
        Stat &st = stats[k];
        ++st.n;
        st.maxAbs = std::max(st.maxAbs, std::isnan(absd) ? INFINITY : absd);
        st.maxRel = std::max(st.maxRel, std::isnan(rel) ? INFINITY : rel);
        any = true;
        if (detail)
        {
          *detail += la->GetLen() > 1 ? Form("      %s[%d]: %.9g vs %.9g\n", la->GetName(), j, a, b)
                                      : Form("      %s: %.9g vs %.9g\n", la->GetName(), a, b);
        }
      }
    }
    return any;
  }

  void printStats(const std::vector<std::pair<TLeaf *, TLeaf *>> &leaves, const std::vector<Stat> &stats)
  {
    printf("  %-45s %8s %14s %14s\n", "leaf", "n diff", "max |diff|", "max rel diff");
    for (size_t k = 0; k < leaves.size(); ++k)
    {
      if (stats[k].n > 0)
      {
        printf("  %-45s %8ld %14.6g %14.6g\n", leaves[k].first->GetName(), stats[k].n, stats[k].maxAbs, stats[k].maxRel);
      }
    }
  }

  // Lightweight nTuple: row i against row i, every common leaf
  void compareRows(Sample &a, Sample &b, Summary &sum, int nPrint)
  {
    sum.rowByRow = true;
    sum.nLocal = a.tree->GetEntries();
    sum.nServer = b.tree->GetEntries();
    printf("\n=== Lightweight nTuple (no eventNumber / track IDs): row by row in file order\n");
    printf("  %s: %lld rows,  %s: %lld rows\n", a.label.c_str(), sum.nLocal, b.label.c_str(), sum.nServer);
    if (sum.nLocal != sum.nServer)
    {
      printf("  row counts differ; rows beyond the shorter file are not compared\n");
    }
    const auto leaves = commonLeaves(a, b);
    std::vector<Stat> stats(leaves.size());
    const Long64_t n = std::min(sum.nLocal, sum.nServer);
    Long64_t first = -1;
    int printed = 0;
    for (Long64_t i = 0; i < n; ++i)
    {
      a.tree->GetEntry(i);
      b.tree->GetEntry(i);
      std::string detail;
      if (diffEntry(leaves, stats, printed < nPrint ? &detail : nullptr))
      {
        ++sum.changed;
        if (first < 0)
        {
          first = i;
        }
        if (printed < nPrint)
        {
          printf("  row %lld\n%s", i, detail.c_str());
          ++printed;
        }
      }
    }
    sum.matched = n;
    printf("  compared %lld rows, %ld differ\n", n, sum.changed);
    if (first >= 0)
    {
      printf("  first differing row %lld\n", first);
      printStats(leaves, stats);
    }
    sum.ok = true;
  }

  // A few leaves worth printing for one-sided candidates, if they exist
  void printContext(Sample &s, Long64_t entry, const std::string &massLeaf)
  {
    s.tree->GetEntry(entry);
    const char *names[] = {"nPrimaryVerticesOfBC", "primary_vertex_ID", "nTracksOfVertex", "nTracksOfBC"};
    if (TLeaf *m = s.tree->GetLeaf(massLeaf.c_str()))
    {
      printf("      %s = %.6g", massLeaf.c_str(), m->GetValue());
    }
    for (const char *name : names)
    {
      if (TLeaf *leaf = s.tree->GetLeaf(name))
      {
        printf("  %s = %g", name, leaf->GetValue());
      }
    }
    printf("\n");
  }

  OneSided reportOneSided(Sample &have, const Sample &other, int nPrint)
  {
    // first leaf named *_mass is the mother mass (it is booked first)
    std::string massLeaf;
    TObjArray *leaves = have.tree->GetListOfLeaves();
    for (int i = 0; i < leaves->GetEntriesFast() && massLeaf.empty(); ++i)
    {
      if (endsWith(leaves->At(i)->GetName(), "_mass"))
      {
        massLeaf = leaves->At(i)->GetName();
      }
    }

    OneSided result;
    int printed = 0;
    std::map<EventKey, int> onlyPerEventA;
    for (const auto &[key, entry] : have.byKey)
    {
      if (other.byKey.count(key))
      {
        continue;
      }
      const EventKey ev{std::get<0>(key), std::get<1>(key)};
      auto it = other.nPerEvent.find(ev);
      std::vector<int> sorted = std::get<2>(key);
      std::sort(sorted.begin(), sorted.end());
      char cat = 'C';
      if (it == other.nPerEvent.end())
      {
        cat = 'A';
        ++result.a;
        ++onlyPerEventA[ev];
      }
      else if (other.trackSets.count(TrackSetKey{ev.first, ev.second, sorted}))
      {
        cat = 'B';
        ++result.b;
      }
      else
      {
        ++result.c;
      }
      if (printed < nPrint)
      {
        printf("  [%c] %s   (%s: %d cands in event, %s: %d)\n", cat, keyString(key).c_str(), have.label.c_str(),
               have.nPerEvent.at(ev), other.label.c_str(), it == other.nPerEvent.end() ? 0 : it->second);
        printContext(have, entry, massLeaf);
        ++printed;
      }
    }
    printf("  %s-only total %d:  A (no %s candidate in event) %d,  B (same tracks, other order) %d,  C (event has other %s candidates) %d\n",
           have.label.c_str(), result.total(), other.label.c_str(), result.a, result.b, other.label.c_str(), result.c);
    if (result.a > 0)
    {
      int fullyMissing = 0;
      for (const auto &[ev, n] : onlyPerEventA)
      {
        if (n == have.nPerEvent.at(ev))
        {
          ++fullyMissing;
        }
      }
      printf("  A covers %zu events (%d of them with every %s candidate one-sided)\n", onlyPerEventA.size(), fullyMissing,
             have.label.c_str());
    }
    return result;
  }

  void printEventRange(const Sample &s)
  {
    std::map<int, std::pair<int, int>> range;
    for (const auto &[ev, n] : s.nPerEvent)
    {
      auto [it, inserted] = range.insert(std::make_pair(ev.first, std::make_pair(ev.second, ev.second)));
      if (!inserted)
      {
        it->second.first = std::min(it->second.first, ev.second);
        it->second.second = std::max(it->second.second, ev.second);
      }
    }
    for (const auto &[run, r] : range)
    {
      printf("    %-7s run %d: events with candidates %d..%d\n", s.label.c_str(), run, r.first, r.second);
    }
  }

  Summary compareOne(const std::string &localPath, const std::string &serverPath, const char *treeName, int nPrint)
  {
    Summary sum;
    sum.name = baseName(localPath);
    printf("\n################ %s\n  %s : %s\n  %s : %s\n", sum.name.c_str(), labelA.c_str(), localPath.c_str(),
           labelB.c_str(), serverPath.c_str());

    Sample local;
    Sample server;
    if (!open(local, localPath, treeName, labelA.c_str()) || !open(server, serverPath, treeName, labelB.c_str()))
    {
      return sum;
    }
    sum.leavesOneSided = oneSidedLeaves(local, server) + oneSidedLeaves(server, local);
    if (!hasKeys(local) && !hasKeys(server))
    {
      compareRows(local, server, sum, nPrint);
      return sum;
    }
    if (!hasKeys(local) || !hasKeys(server))
    {
      printf("ERROR: only one tree has runNumber / eventNumber / *_track_ID\n");
      return sum;
    }
    if (local.trackIDNames != server.trackIDNames)
    {
      printf("ERROR: the two trees have different *_track_ID branches; not the same decay?\n");
      return sum;
    }

    index(local);
    index(server);
    sum.nLocal = local.tree->GetEntries();
    sum.nServer = server.tree->GetEntries();

    // ---- 1. counts
    printf("\n=== 1. Counts\n");
    printf("  %s: %lld candidates in %zu events\n", labelA.c_str(), sum.nLocal, local.nPerEvent.size());
    printf("  %s: %lld candidates in %zu events\n", labelB.c_str(), sum.nServer, server.nPerEvent.size());
    for (Sample *s : {&local, &server})
    {
      long dup = 0;
      for (auto it = s->byKey.begin(); it != s->byKey.end(); it = s->byKey.upper_bound(it->first))
      {
        dup += static_cast<long>(s->byKey.count(it->first)) - 1;
      }
      if (dup > 0)
      {
        printf("  %s: %ld candidates share a key with another one (paired in entry order below)\n", s->label.c_str(), dup);
      }
    }
    printf("  event ranges:\n");
    printEventRange(local);
    printEventRange(server);

    // ---- 2. one-sided candidates
    printf("\n=== 2. Candidates in only one file\n");
    sum.localOnly = reportOneSided(local, server, nPrint);
    sum.serverOnly = reportOneSided(server, local, nPrint);

    // ---- 3. matched candidates
    printf("\n=== 3. Matched candidates: leaves that differ\n");
    const auto leaves = commonLeaves(local, server);
    std::vector<Stat> stats(leaves.size());
    int printed = 0;

    for (auto it = local.byKey.begin(); it != local.byKey.end(); it = local.byKey.upper_bound(it->first))
    {
      auto [l0, l1] = local.byKey.equal_range(it->first);
      auto [s0, s1] = server.byKey.equal_range(it->first);
      for (auto li = l0, si = s0; li != l1 && si != s1; ++li, ++si)
      {
        ++sum.matched;
        local.tree->GetEntry(li->second);
        server.tree->GetEntry(si->second);
        std::string detail;
        if (diffEntry(leaves, stats, printed < nPrint ? &detail : nullptr))
        {
          ++sum.changed;
          if (printed < nPrint)
          {
            printf("  %s  (%s entry %lld, %s entry %lld)\n%s", keyString(it->first).c_str(), labelA.c_str(), li->second,
                   labelB.c_str(), si->second, detail.c_str());
            ++printed;
          }
        }
      }
    }
    printf("  matched %ld, changed %ld\n", sum.matched, sum.changed);
    if (sum.changed > 0)
    {
      printStats(leaves, stats);
    }
    sum.ok = true;
    return sum;
  }
}  // namespace cmpcand

void compareKFPBuilds(const char *localSpec, const char *serverSpec, const char *treeName, int nPrint,
                      const char *labelA, const char *labelB)
{
  using namespace cmpcand;
  cmpcand::labelA = labelA;
  cmpcand::labelB = labelB;
  const std::vector<std::string> localFiles = resolve(localSpec);
  const std::vector<std::string> serverFiles = resolve(serverSpec);
  if (localFiles.empty() || serverFiles.empty())
  {
    printf("ERROR: no .root files found (%s %zu, %s %zu)\n", labelA, localFiles.size(), labelB, serverFiles.size());
    gSystem->Exit(2);
  }

  // Pair by file name; a single file on each side is paired whatever the names
  int unpaired = 0;
  std::vector<std::pair<std::string, std::string>> pairs;
  if (localFiles.size() == 1 && serverFiles.size() == 1)
  {
    pairs.push_back(std::make_pair(localFiles[0], serverFiles[0]));
  }
  else
  {
    std::map<std::string, std::string> serverByName;
    for (const auto &p : serverFiles)
    {
      if (!serverByName.insert(std::make_pair(baseName(p), p)).second)
      {
        printf("WARNING: server file name %s appears twice; using the first\n", baseName(p).c_str());
      }
    }
    std::set<std::string> used;
    for (const auto &p : localFiles)
    {
      auto it = serverByName.find(baseName(p));
      if (it == serverByName.end())
      {
        printf("WARNING: %s has no %s file of the same name; skipped\n", p.c_str(), labelB);
        ++unpaired;
        continue;
      }
      if (!used.insert(it->first).second)
      {
        printf("WARNING: %s file name %s appears twice; skipped %s\n", labelA, it->first.c_str(), p.c_str());
        ++unpaired;
        continue;
      }
      pairs.push_back(std::make_pair(p, it->second));
    }
    for (const auto &[name, p] : serverByName)
    {
      if (!used.count(name))
      {
        printf("WARNING: %s has no %s file of the same name; skipped\n", p.c_str(), labelA);
        ++unpaired;
      }
    }
  }

  std::vector<Summary> summaries;
  for (const auto &[l, s] : pairs)
  {
    summaries.push_back(compareOne(l, s, treeName, nPrint));
  }

  printf("\n################ Summary (%zu file pairs)\n", summaries.size());
  printf("  %-30s %10s %10s %10s %8s %16s %16s\n", "file", labelA, labelB, "matched", "changed",
         Form("%s-only A/B/C", labelA), Form("%s-only A/B/C", labelB));
  int differing = 0;
  int failed = 0;
  Long64_t baseEntries = 0;
  for (const auto &s : summaries)
  {
    if (!s.ok)
    {
      printf("  %-30s  (failed, see above)\n", s.name.c_str());
      ++failed;
      continue;
    }
    baseEntries += s.nLocal;
    differing += s.differs() ? 1 : 0;
    printf("  %-30s %10lld %10lld %10ld %8ld %16s %16s%s\n", s.name.c_str(), s.nLocal, s.nServer, s.matched, s.changed,
           s.rowByRow ? "-" : Form("%d/%d/%d", s.localOnly.a, s.localOnly.b, s.localOnly.c),
           s.rowByRow ? "-" : Form("%d/%d/%d", s.serverOnly.a, s.serverOnly.b, s.serverOnly.c),
           s.leavesOneSided ? Form("  (%d one-sided leaves)", s.leavesOneSided) : "");
  }
  for (const auto &s : summaries)
  {
    // a pair that could not be read is a failure of the comparison, never a difference
    if (!s.ok)
    {
      printf("KFPCOMPARE_FAILED %s\n", s.name.c_str());
    }
    else if (s.differs())
    {
      printf("KFPCOMPARE_DIFF %s\n", s.name.c_str());
    }
  }
  printf("KFPCOMPARE pairs=%zu differing=%d failed=%d unpaired=%d base_entries=%lld\n", summaries.size(), differing, failed,
         unpaired, baseEntries);
  gSystem->Exit(differing + failed + unpaired > 0 ? 1 : 0);
}

#endif  // __CLING__
