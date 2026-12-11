// kfp_check physics summary: physicsSummary(baseList, newList, channels) reads the nTuples listed in the two
// files (one path per line; the channel is the output folder's name without "_reco") and prints, per channel
// and side:
//   KFPPHYS <channel> <base|new> total=<n> window=<n> mean_mass=<x|n/a> median_massErr=<x|n/a> fit_width=<x|n/a>
// window: candidates with |mass - pdg_mass| < half-width (from the channels file). mean_mass and median_massErr
// are over the window; fit_width is the sigma of a Gaussian + straight line fitted in the window, only with
// at least 200 candidates there. A channel missing from the channels file prints "KFPPHYS <channel> not configured";
// a configured leaf missing from the nTuple prints "KFPPHYS <channel> <side> error=missing_leaf_<leaf>".
#include <TChain.h>
#include <TF1.h>
#include <TFitResult.h>
#include <TH1D.h>
#include <TSystem.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

namespace kfpphys
{
  struct Channel
  {
    std::string massLeaf, errLeaf;
    double pdg = 0, halfWidth = 0;
  };

  std::string channelOf(const std::string &path)
  {
    const std::string dir = path.substr(0, path.rfind('/'));
    std::string name = dir.substr(dir.rfind('/') + 1);
    const std::string suffix = "_reco";
    if (name.size() > suffix.size() && name.compare(name.size() - suffix.size(), suffix.size(), suffix) == 0)
      name.erase(name.size() - suffix.size());
    return name;
  }

  std::map<std::string, std::vector<std::string>> readList(const char *list)
  {
    std::map<std::string, std::vector<std::string>> files;
    std::ifstream in(list);
    std::string line;
    while (std::getline(in, line))
      if (!line.empty()) files[channelOf(line)].push_back(line);
    return files;
  }

  std::string fmt(double x, const char *f)
  {
    char buf[64];
    snprintf(buf, sizeof buf, f, x);
    return buf;
  }

  void summarise(const std::string &name, const char *side, const Channel &c, const std::vector<std::string> &files)
  {
    TChain chain("DecayTree");
    for (const auto &f : files) chain.Add(f.c_str());
    float mass = 0, err = 0;
    const bool hasErr = c.errLeaf != "-";
    const Long64_t total = files.empty() ? 0 : chain.GetEntries();
    std::vector<double> inWindow, errs;
    for (const std::string &leaf : {c.massLeaf, hasErr ? c.errLeaf : c.massLeaf})
    {
      if (total > 0 && !chain.GetBranch(leaf.c_str()))
      {
        printf("KFPPHYS %s %s error=missing_leaf_%s\n", name.c_str(), side, leaf.c_str());
        return;
      }
    }
    if (total > 0)
    {
      chain.SetBranchStatus("*", false);
      chain.SetBranchStatus(c.massLeaf.c_str(), true);
      chain.SetBranchAddress(c.massLeaf.c_str(), &mass);
      if (hasErr)
      {
        chain.SetBranchStatus(c.errLeaf.c_str(), true);
        chain.SetBranchAddress(c.errLeaf.c_str(), &err);
      }
      for (Long64_t i = 0; i < total; ++i)
      {
        chain.GetEntry(i);
        if (std::fabs(mass - c.pdg) < c.halfWidth)
        {
          inWindow.push_back(mass);
          if (hasErr) errs.push_back(err);
        }
      }
    }
    std::string mean = "n/a", median = "n/a", width = "n/a";
    if (!inWindow.empty())
    {
      double s = 0;
      for (double m : inWindow) s += m;
      mean = fmt(s / inWindow.size(), "%.5f");
    }
    if (!errs.empty())
    {
      std::sort(errs.begin(), errs.end());
      const size_t n = errs.size();
      median = fmt(n % 2 ? errs[n / 2] : 0.5 * (errs[n / 2 - 1] + errs[n / 2]), "%.6f");
    }
    if (inWindow.size() >= 200)
    {
      TH1D h("kfpphys_h", "", 60, c.pdg - c.halfWidth, c.pdg + c.halfWidth);
      h.SetDirectory(nullptr);
      for (double m : inWindow) h.Fill(m);
      TF1 f("kfpphys_f", "gaus(0) + pol1(3)", c.pdg - c.halfWidth, c.pdg + c.halfWidth);
      f.SetParameters(h.GetMaximum(), c.pdg, c.halfWidth / 6, 0, 0);
      TFitResultPtr r = h.Fit(&f, "QN0SR");
      if (static_cast<int>(r) == 0) width = fmt(std::fabs(f.GetParameter(2)), "%.6f");
    }
    printf("KFPPHYS %s %s total=%lld window=%zu mean_mass=%s median_massErr=%s fit_width=%s\n", name.c_str(), side,
           total, inWindow.size(), mean.c_str(), median.c_str(), width.c_str());
  }
}  // namespace kfpphys

void physicsSummary(const char *baseList, const char *newList, const char *channelsFile)
{
  std::map<std::string, kfpphys::Channel> channels;
  std::ifstream in(channelsFile);
  if (!in) { printf("KFPPHYS_ERROR cannot read %s\n", channelsFile); gSystem->Exit(2); }
  std::string line;
  while (std::getline(in, line))
  {
    if (line.empty() || line[0] == '#') continue;
    std::istringstream ss(line);
    std::string name;
    kfpphys::Channel c;
    if (ss >> name >> c.massLeaf >> c.errLeaf >> c.pdg >> c.halfWidth) channels[name] = c;
  }
  const auto base = kfpphys::readList(baseList), next = kfpphys::readList(newList);
  std::set<std::string> names;
  for (const auto &b : base) names.insert(b.first);
  for (const auto &n : next) names.insert(n.first);
  for (const auto &name : names)
  {
    const auto c = channels.find(name);
    if (c == channels.end()) { printf("KFPPHYS %s not configured\n", name.c_str()); continue; }
    const auto b = base.find(name), n = next.find(name);
    kfpphys::summarise(name, "base", c->second, b == base.end() ? std::vector<std::string>{} : b->second);
    kfpphys::summarise(name, "new", c->second, n == next.end() ? std::vector<std::string>{} : n->second);
  }
  printf("KFPPHYS_DONE\n");
}
