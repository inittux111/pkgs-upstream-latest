# pkgs-upstream-latest

Packages built from the latest upstream releases, hosted in my personal [COPR repo](https://copr.fedorainfracloud.org/coprs/inittux0101/pkgs-upstream-latest).

Each package is a spec in `packages/<name>/`; `pkg` adds, updates and
builds them.

## Setup

```bash
sudo dnf install copr-cli rpmdevtools rpm-build jq gh
# Log in at COPR (Fedora account) and save your API token
# from https://copr.fedorainfracloud.org/api/ to ~/.config/copr
./pkg setup        # create the COPR project (settings in copr.conf)
```

## Adding a package

```bash
./pkg add <name>                      # if Fedora has it: uses Fedora's spec
./pkg add <name> github:owner/repo    # otherwise: give the upstream,
./pkg add <name> gitlab:group/project #   on GitHub or GitLab
./pkg add <name> https://gitlab.com/group/project   # a URL works too
./pkg add <name> github:owner/repo --snapshot       # no releases: follow
                                                    #   its main branch
./pkg build <name>                    # start its build on COPR
git add packages/<name> && git commit -m "Add <name>" && git push
```

For example `./pkg add starship github:starship/starship` or
`./pkg add btrfs-assistant gitlab:btrfs-assistant/btrfs-assistant`.
`add` adds the package to this repo, writing a spec for the latest upstream
release under `packages/<name>/`; `build` then starts its build on COPR.
Fedora's specs and Rust and Go projects usually build as-is; for other
projects `add` lists `TODO`s to fill in (dependencies and installed files)
before you run `build`.

If a build fails, fix `packages/<name>/<name>.spec` and run `build` again.
If a package can't build on one of the chroots in `copr.conf` (say, its
Fedora release is too old), list that chroot in its `package.conf` as
`EXCLUDE_CHROOTS="fedora-44-x86_64"` and `build` skips it.

### Snapshots: following a branch instead of releases

For a project that has no releases yet, or whose latest code you want
anyway, add `--snapshot`, which follows the latest commit of its default
branch (`main` or `master`), or `--branch=<name>` for another branch:

```bash
./pkg add openbnet github:GloriousEggroll/openbnet --snapshot
```

This writes `TRACK="commits"` (and `BRANCH`) to its `package.conf`, and a
spec that builds the commit in `%global commit`. Its version is
`<base>~<YYYYMMDD.HHMM>git<short sha>`, for example
`0.1.0~20261221.0657gite03c27a`, from the commit's date in UTC, so newer
commits always get a higher version. `<base>` is the version in upstream's
`Cargo.toml`, else 0; set `SNAPSHOT_BASE` in `package.conf` to choose it
yourself. Because of the `~`, the snapshots sort below a `<base>` release,
so a real release wins once there is one.

`update` and `bump` set both `Version` and `%global commit` (for `bump`,
give a snapshot version: `./pkg bump openbnet 0.1.0~20261221.0557git87711fe`).
So that a busy upstream isn't rebuilt on every run, `update` takes a new
commit only once the spec's commit is `SNAPSHOT_MIN_HOURS` old (copr.conf,
default 24; a `package.conf` can set its own). `./pkg list` shows when it
will.

When upstream starts releasing, remove `TRACK` and `BRANCH` from
`package.conf`, and change the spec's `Source0` and `%prep` back to
`%{version}`. Its next release sorts above the snapshots.

### Specs that pin more than the version

`update` and `bump` only change a spec's `Version`. If the spec also pins
something that changes with each release (submodule commits, bundled
dependency versions), add an executable `packages/<name>/update-hook`: they
run it as `update-hook <spec> <version>` after the bump, and it rewrites
those values from upstream (see mission-center and mangohud). If it fails,
`update` puts the spec back and reports an error.

## Other commands

```bash
./pkg build --all            # build every package in packages/ in COPR
./pkg list                   # spec version vs latest upstream release
./pkg update [<name>]        # bump specs to the latest upstream release,
                             # commit and push them (--no-push, --no-commit)
./pkg bump <name> <version>  # set a spec to a specific version
./pkg srpm <name>            # only build the SRPM locally, to test a spec
./pkg status                 # recent COPR builds
./pkg check [<name>]         # is the latest COPR build of the spec's
                             # version, and did it succeed?
./pkg --help                 # usage summary of every command
```

## Removing a package

```bash
./pkg remove <name>   # asks first, then deletes it from COPR and packages/
git commit -m "Remove <name>" && git push
```

Deleting it from COPR removes all its builds; computers that installed it
keep it, but get no more updates (uninstall with `sudo dnf remove <name>`).

## Automatic updates

A GitHub Action (`.github/workflows/update.yml`) runs `update` and `build`
every 6 hours, so pushed packages follow upstream on their own. It also
runs when you push a change to `packages/`, so bumps you made with
`./pkg update` get built right away, and it rebuilds packages whose latest
COPR build failed, until `MAX_FAILED_BUILDS` (copr.conf, default 2) builds
of the same version have failed; committing a change to the package lets it
try again. A new release whose sources can't be downloaded yet
(some upstreams tag before publishing their downloads) is skipped until they
can; only once it's older than `SOURCE_GRACE_HOURS` (copr.conf, default 72)
does the run fail, so a Source URL that really changed doesn't go unnoticed.
Another one
(`test.yml`) checks daily that updating and the latest COPR builds still
work, and that every package installs from COPR on each Fedora release in
`copr.conf` (except rawhide) without conflicting with Fedora's packages.
GitHub mails you when either fails.

The Action needs your COPR API token as the `COPR_CONFIG` secret. Renew it
when the token expires (every 180 days):

```bash
gh secret set COPR_CONFIG < ~/.config/copr
```
