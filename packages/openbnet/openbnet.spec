# Repackaged from OpenBattlenet's official RPMs. They bundle WPE WebKit 2.54,
# which Fedora doesn't ship, to show the shop's pages inside the window.
#
# Upstream builds an RPM per Fedora release, linked against that release's
# libraries (ICU, libxml2), so each chroot repackages its own. A newer Fedora
# than upstream builds for (rawhide) gets the newest one. When upstream adds or
# drops a release, change the Sources and the %%if in %%prep.

%global debug_package %{nil}
%global __strip /bin/true
# The programs look for their files in these fixed places, so they stay there
# instead of moving to /opt; no Fedora package owns them.
%global wpedir /usr/lib/openbattlenet
# Don't export the bundled WPE WebKit, or require it from another package. The
# other library dependencies are left to rpm, so that dnf notices when a Fedora
# release no longer has a library the programs were linked against.
%global __provides_exclude_from ^(%{wpedir}|%{_libexecdir}/openbnet)/.*$
%global __requires_exclude ^libWPE.*$

Name:           openbnet
Version:        0.1.0
Release:        1%{?dist}
Summary:        Open source Battle.net client for Linux

License:        GPL-3.0-or-later
URL:            https://github.com/GloriousEggroll/openbnet
Source0:        %{url}/releases/download/v%{version}/openbattlenet-%{version}-1.fc44.x86_64.rpm
Source1:        %{url}/releases/download/v%{version}/openbattlenet-%{version}-1.fc45.x86_64.rpm
ExclusiveArch:  x86_64

BuildRequires:  cpio
BuildRequires:  desktop-file-utils

# The upstream RPM's own dependencies: the sandbox of WPE WebKit, and python3
# for the umu-run embedded in openbattlenet, which is a Python zipapp.
Requires:       bubblewrap
Requires:       python3
Requires:       xdg-dbus-proxy
# Loaded at runtime (dlopen), so rpm doesn't see them; also from the upstream RPM.
Requires:       libEGL.so.1()(64bit)
Requires:       libX11-xcb.so.1()(64bit)
Requires:       libX11.so.6()(64bit)
Requires:       libXcursor.so.1()(64bit)
Requires:       libXi.so.6()(64bit)
Requires:       libdbus-1.so.3()(64bit)
Requires:       libpulse-simple.so.0()(64bit)
Requires:       libpulse.so.0()(64bit)
Requires:       libwayland-client.so.0()(64bit)
Requires:       libwayland-egl.so.1()(64bit)
Requires:       libxcb.so.1()(64bit)
Requires:       libxkbcommon-x11.so.0()(64bit)
Requires:       hicolor-icon-theme
Recommends:     gstreamer1-plugins-base
Recommends:     gstreamer1-plugins-good
Recommends:     vulkan-loader

%description
OpenBattlenet is an open-source game launcher for Battle.net titles on
Linux. It talks to the public content-delivery protocols directly and runs
the Windows builds through umu-launcher and Proton, without the official
desktop app. It is not affiliated with or endorsed by Blizzard
Entertainment.


%prep
%setup -q -c -T
%if 0%{?fedora} == 44
rpm2cpio %{SOURCE0} | cpio -idm --quiet
%else
rpm2cpio %{SOURCE1} | cpio -idm --quiet
%endif
# Installed by %%license and %%doc instead.
mv usr/share/licenses/openbattlenet/COPYING .
mv usr/share/doc/openbattlenet/{NOTICE,README.md} .
rm -r usr/share/licenses usr/share/doc

%build

%install
cp -a usr %{buildroot}/

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/openbattlenet.desktop


%files
%license COPYING NOTICE
%doc README.md
%{_bindir}/openbattlenet
%{_libexecdir}/openbnet/
%{wpedir}/
%{_datadir}/applications/openbattlenet.desktop
%{_datadir}/icons/hicolor/scalable/apps/openbattlenet.svg

%changelog
* Sat Dec 26 2026 Maarten <github@feedmebits.nl> - 0.1.0-1
- Update to 0.1.0
- Follow upstream's releases instead of its commits
- Repackage the official RPMs, which also show the shop inside the window

* Sat Dec 26 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261226.0401git80afbb1-1
- Update to 0.1.0~20261226.0401git80afbb1

* Wed Dec 23 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261223.2038git22661cd-1
- Update to 0.1.0~20261223.2038git22661cd

* Tue Dec 22 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261222.1704git47cda2a-1
- Update to 0.1.0~20261222.1704git47cda2a

* Tue Dec 22 2026 Maarten van der Rijst <github@feedmebits.nl> - 0.1.0~20261221.2210gitd04191c-1
- Update to 0.1.0~20261221.2210gitd04191c

* Mon Dec 21 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261221.0657gite03c27a-2
- Require the libraries it loads at runtime (libpulse, libxkbcommon-x11)

* Mon Dec 21 2026 Maarten <github@feedmebits.nl> - 0.1.0~20261221.0657gite03c27a-1
- Initial package
