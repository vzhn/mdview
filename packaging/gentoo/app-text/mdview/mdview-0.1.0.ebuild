# Copyright 2026 Gentoo Authors
# Distributed under the terms of the GNU General Public License v2

EAPI=8

PYTHON_COMPAT=( python3_{11..14} )

inherit meson python-single-r1 xdg

DESCRIPTION="Small Markdown viewer for GNOME"
HOMEPAGE="https://github.com/vzhn/mdview"

if [[ ${PV} == 9999 ]]; then
	inherit git-r3
	EGIT_REPO_URI="https://github.com/vzhn/mdview.git"
else
	SRC_URI="https://github.com/vzhn/mdview/releases/download/v${PV}/${P}.tar.xz"
	KEYWORDS="~amd64 ~arm64"
fi

LICENSE="MIT"
SLOT="0"
REQUIRED_USE="${PYTHON_REQUIRED_USE}"
# The tests only validate the desktop and AppStream files and need extra tools.
RESTRICT="test"

RDEPEND="
	${PYTHON_DEPS}
	gui-libs/gtk:4[introspection]
	gui-libs/libadwaita:1[introspection]
	net-libs/webkit-gtk:6[introspection]
	$(python_gen_cond_dep '
		dev-python/pygobject:3[${PYTHON_USEDEP}]
		dev-python/markdown-it-py[${PYTHON_USEDEP}]
		dev-python/linkify-it-py[${PYTHON_USEDEP}]
		dev-python/pygments[${PYTHON_USEDEP}]
	')
"

src_install() {
	meson_src_install
	python_fix_shebang "${ED}"/usr/bin/mdview
}
