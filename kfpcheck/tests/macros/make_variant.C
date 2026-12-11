// Test helper: make_variant(in, out, branch, delta) copies the DecayTree of IN to OUT, adding DELTA to BRANCH
// in entry 0 (Float_t, Double_t or Int_t leaf); "<number>all" adds it to every entry. DELTA "empty" writes the
// tree with no entries instead.
void make_variant(const char *in, const char *out, const char *branch, const char *delta)
{
  TFile fin(in, "READ");
  auto *t = dynamic_cast<TTree *>(fin.Get("DecayTree"));
  if (!t) { printf("make_variant: no DecayTree in %s\n", in); gSystem->Exit(1); }
  const bool empty = std::string(delta) == "empty";
  TLeaf *leaf = empty ? nullptr : t->GetLeaf(branch);
  if (!empty && !leaf) { printf("make_variant: no leaf %s\n", branch); gSystem->Exit(1); }
  const double d = empty ? 0 : atof(delta);
  const std::string ds(delta);
  const bool every = ds.size() > 3 && ds.compare(ds.size() - 3, 3, "all") == 0;
  TFile fout(out, "RECREATE");
  TTree *c = t->CloneTree(0);
  for (Long64_t i = 0; !empty && i < t->GetEntries(); ++i)
  {
    t->GetEntry(i);
    if (i == 0 || every)
    {
      const std::string type = leaf->GetTypeName();
      void *p = leaf->GetValuePointer();
      if (type == "Float_t") *static_cast<float *>(p) += d;
      else if (type == "Double_t") *static_cast<double *>(p) += d;
      else if (type == "Int_t") *static_cast<int *>(p) += static_cast<int>(d);
      else { printf("make_variant: unsupported type %s\n", type.c_str()); gSystem->Exit(1); }
    }
    c->Fill();
  }
  c->Write();
  fout.Close();
  printf("make_variant: wrote %s\n", out);
}
