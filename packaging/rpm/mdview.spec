Name:           mdview
Version:        0.1.0
Release:        1%{?dist}
Summary:        Small Markdown viewer for GNOME

License:        MIT
URL:            https://github.com/vzhn/mdview
Source0:        %{url}/releases/download/v%{version}/%{name}-%{version}.tar.xz

BuildArch:      noarch
BuildRequires:  meson
BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       webkitgtk6.0
Requires:       python3-markdown-it-py
Requires:       python3-linkify-it-py
Requires:       python3-pygments
Requires:       hicolor-icon-theme

%description
mdview renders GitHub-flavoured Markdown (tables, task lists,
syntax-highlighted code) in a GTK 4 / libadwaita window, follows the
system light and dark style, and reloads the document when the file
changes on disk.

%prep
%autosetup

%build
%meson
%meson_build

%install
%meson_install
%py3_shebang_fix %{buildroot}%{_bindir}/mdview

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/io.github.vzhn.mdview.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/io.github.vzhn.mdview.metainfo.xml

%files
%license LICENSE
%doc README.md
%{_bindir}/mdview
%{_datadir}/applications/io.github.vzhn.mdview.desktop
%{_metainfodir}/io.github.vzhn.mdview.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/io.github.vzhn.mdview.svg

%changelog
* Sat Nov 28 2026 Vladimir Zhilin <vzhn@users.noreply.github.com> - 0.1.0-1
- Initial release
