# Built from source: openbnet publishes no releases, packages or binaries yet.
# This is a snapshot of the latest commit (TRACK="commits" in package.conf):
# pkg update sets Version and this commit. cargo downloads the crates at
# build time (COPR_ENABLE_NET=on in copr.conf).
%global commit 80afbb161e1f268b0e72d0295a619259aece1c8f

# The release profile strips the programs (strip = true in Cargo.toml), so
# there is no debug information to package.
%global debug_package %{nil}

Name:           openbnet
Version:        0.1.0~20261226.0401git80afbb1
Release:        1%{?dist}
Summary:        Open source Battle.net client for Linux

License:        GPL-3.0-or-later
URL:            https://github.com/GloriousEggroll/openbnet
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  desktop-file-utils
# openbnet-webview, the sign-in window
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(webkitgtk-6.0)
# openbnet-gamelogin.exe, which signs games in: a Windows program
BuildRequires:  rust-std-static-x86_64-pc-windows-gnu
BuildRequires:  mingw64-gcc
BuildRequires:  mingw64-winpthreads-static
# Not built: openbnet-webpane, which shows the shop's pages inside the window,
# needs WPE WebKit 2.54, which Fedora doesn't ship. Without it openbnet opens
# the shop in the web browser instead.

# Games start with umu-run: /usr/bin/umu-run if installed, else a copy
# embedded in openbnet, which is a Python zipapp.
Requires:       python3
# Loaded at runtime (dlopen), so rpm doesn't see them: libpulse for sound,
# libxkbcommon-x11 for the keyboard on X11.
Requires:       pulseaudio-libs
Requires:       libxkbcommon-x11
Requires:       hicolor-icon-theme

%description
OpenBattlenet is an open-source game launcher for Battle.net titles on
Linux. It talks to the public content-delivery protocols directly and runs
the Windows builds through umu-launcher and Proton, without the official
desktop app. It is not affiliated with or endorsed by Blizzard
Entertainment.


%prep
%autosetup -p1 -n openbnet-%{commit}

%build
export RUSTFLAGS="%{build_rustflags}"
cargo build --release --locked -p openbnet -p openbnet-webview -p openbnet-voice
# Fedora's RUSTFLAGS are for Linux programs only.
RUSTFLAGS="" cargo build --release --locked -p openbnet-gamelogin --target x86_64-pc-windows-gnu

%install
# openbattlenet finds its helpers in ../libexec/openbnet.
install -Dpm 0755 target/release/openbattlenet %{buildroot}%{_bindir}/openbattlenet
install -Dpm 0755 -t %{buildroot}%{_libexecdir}/openbnet \
    target/release/openbnet-webview \
    target/release/openbnet-voice \
    target/x86_64-pc-windows-gnu/release/openbnet-gamelogin.exe
install -Dpm 0644 crates/openbnet/assets/openbattlenet.desktop \
    %{buildroot}%{_datadir}/applications/openbattlenet.desktop
install -Dpm 0644 crates/openbnet/assets/openbattlenet.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/openbattlenet.svg

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/openbattlenet.desktop


%files
%license COPYING NOTICE
%doc README.md docs/ACCOUNT-SAFETY.md docs/PRIVACY.md
%{_bindir}/openbattlenet
%{_libexecdir}/openbnet/
%{_datadir}/applications/openbattlenet.desktop
%{_datadir}/icons/hicolor/scalable/apps/openbattlenet.svg

%changelog
<<<<<<< HEAD
* Sat Dec 26 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261226.0401git80afbb1-1
- Update to 0.1.0~20261226.0401git80afbb1

* Wed Dec 23 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261223.2038git22661cd-1
- Update to 0.1.0~20261223.2038git22661cd

=======
* Sat Dec 26 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261226.0401git80afbb1-1
- Update to 0.1.0~20261226.0401git80afbb1

>>>>>>> 9491c31 (openbnet: update to 0.1.0~20261226.0401git80afbb1)
* Tue Dec 22 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261222.1704git47cda2a-1
- Update to 0.1.0~20261222.1704git47cda2a

* Tue Dec 22 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261221.2210gitd04191c-1
- Update to 0.1.0~20261221.2210gitd04191c

* Mon Dec 21 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261221.0657gite03c27a-2
- Require the libraries it loads at runtime (libpulse, libxkbcommon-x11)

* Mon Dec 21 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261221.0657gite03c27a-1
- Initial package
