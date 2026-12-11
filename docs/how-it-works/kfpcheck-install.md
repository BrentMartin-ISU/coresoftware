# How the install works

`python3 -m kfpcheck install`, run in WSL, sets up what the check needs, once:
- the **CVMFS client**, mounting `sphenix.sdcc.bnl.gov` (the repository the cluster uses), with a local cache capped
  at 8000 MB. The least-used files are dropped when it is full. One full check plus one tidy run fill about 6.2 GB
  (measured 2026-12-10);
- **Apptainer**, which runs the sPHENIX container the builds and jobs need.

It is safe to run again on a machine it set up. To only look at the setup, use `python3 -m kfpcheck status`:
`install` makes the three CVMFS files below match its own contents exactly, so a file you edited by hand (another
repository, a bigger cache) is overwritten, without a backup.

## It changes nothing that is already right

Before it changes anything, the installer works out, by reading only, which steps need a change:
- the CVMFS client is missing;
- a CVMFS config file differs from what it would write;
- autofs is not active;
- Apptainer is missing.

When the list is empty it prints `install: nothing to change` and never calls `sudo`. Otherwise it prints the list
and asks for your sudo password once. A reinstalled CVMFS client also gets `cvmfs_config setup`, even when its
config files were left in place. Then it does only those steps. A config file that is already right is
reported `unchanged`, and it is not rewritten.

It writes three files, with these contents:

| File | What it says |
|---|---|
| `/etc/cvmfs/keys/sdcc.bnl.gov/sphenix.sdcc.bnl.gov.pub` | the repository key |
| `/etc/cvmfs/config.d/sphenix.sdcc.bnl.gov.conf` | the server URL and the key's path |
| `/etc/cvmfs/default.local` | the repository, a single-machine client, no proxy, the cache cap |

After writing any of them it runs `cvmfs_config setup` once.

## The key must sign the whitelist

The repository key is private config: `KFPCHECK_CVMFS_KEY` names a copy in `~/kfpcheck/keys/`, taken from the
cluster's `/etc/cvmfs/keys/sdcc.bnl.gov/`. `KFPCHECK_CVMFS_SERVER` is the server URL. Before anything else, the
installer downloads the repository's whitelist and checks two things:
- its hash line is the SHA-1 of its body;
- the key's signature recovers that hash.

A wrong or corrupted key stops it here (`FAIL install: key: …`), before any step runs.

## Every download is pinned

Everything installed with sudo is first checked against a SHA-256 written in `install.py`:
- the Apptainer 1.6.0 package, with the digests GitHub publishes, one per build. The `-trixie+` build is for
  glibc 2.38 and newer (Ubuntu 24.04 on); the plain one is for older systems;
- the CVMFS release package. CERN publishes no checksum for it, so its hash was measured on 2026-12-07.

A mismatch stops the install before anything is installed:
`FAIL install: checksum mismatch for <url>: not installing`.

**Moving a pin:** for a new Apptainer, change `APPTAINER_VERSION` and both digests (from the release's assets on
GitHub). If CERN replaces the CVMFS release package, the install stops. Look at the new file, then update
`CVMFS_RELEASE_SHA256`.

When CVMFS has no package for a new Ubuntu release yet, the installer switches the CVMFS apt source to the 24.04
(noble) packages, and says so.

## What it prints at the end

It prints the mount check, the Apptainer version and the `status` releases line. To move the check to another
release, set `SPHENIX_RELEASE` in `config.local.toml` to one of the releases listed as complete.

## How it is tested

Only with stand-ins:
- `sudo`, `apt-get`, `apt-cache`, `dpkg`, `cvmfs_config`, `systemctl` and `ldd` are fake scripts that record their
  calls;
- `/etc/cvmfs` and the apt sources are temporary folders;
- the downloads come from a fake fetch.

The tests cover:
- a fresh machine;
- a set-up machine, where nothing is called through sudo and no file's time changes;
- one wrong file;
- a bad checksum;
- a bad key;
- the noble fallback.

The one real run is done by hand, on a machine that is already set up. It must print `nothing to change`.
