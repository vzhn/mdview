#!/usr/bin/env python3
"""mdview — a small GNOME Markdown viewer (GTK4 + libadwaita + WebKitGTK).

Usage: mdview [FILE.md ...]
Reloads automatically when the file changes on disk.
"""

import contextlib
import html
import re
import sys

import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("WebKit", "6.0")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, WebKit
from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

APP_ID = "io.github.vzhn.mdview"


def _highlight(code: str, lang: str, _attrs: str) -> str:
    try:
        lexer = get_lexer_by_name(lang) if lang else None
    except ClassNotFound:
        lexer = None
    if lexer is None:
        return ""  # markdown-it falls back to plain escaped <pre><code>
    return highlight(code, lexer, HtmlFormatter(nowrap=True))


MD = MarkdownIt("gfm-like", {"highlight": _highlight, "html": True})

CSS = """
:root { color-scheme: light dark; --fg:#1f2328; --bg:#ffffff; --muted:#59636e;
        --border:#d1d9e0; --code-bg:#f6f8fa; --link:#0969da; }
@media (prefers-color-scheme: dark) {
  :root { --fg:#e6e6e6; --bg:#1e1e1e; --muted:#9a9a9a; --border:#3d3d3d;
          --code-bg:#2a2a2a; --link:#78aeed; } }
body { font: 16px/1.6 "Cantarell", "Adwaita Sans", system-ui, sans-serif;
       color: var(--fg); background: var(--bg);
       max-width: 860px; margin: 0 auto; padding: 24px 32px 64px; }
h1, h2 { border-bottom: 1px solid var(--border); padding-bottom: .3em; }
h1, h2, h3, h4 { margin: 1.4em 0 .6em; line-height: 1.25; }
a { color: var(--link); }
code, pre { font-family: "Source Code Pro", "Adwaita Mono", monospace; font-size: 88%; }
code { background: var(--code-bg); padding: .15em .35em; border-radius: 5px; }
pre { background: var(--code-bg); padding: 14px 16px; border-radius: 8px; overflow-x: auto;
      line-height: 1.45; }
pre code { background: none; padding: 0; font-size: 100%; }
blockquote { margin: 0; padding: 0 1em; color: var(--muted); border-left: 4px solid var(--border); }
table { border-collapse: collapse; display: block; overflow-x: auto; margin: 1em 0; }
th, td { border: 1px solid var(--border); padding: 6px 13px; }
th { background: var(--code-bg); }
img { max-width: 100%; }
hr { border: 0; border-top: 1px solid var(--border); margin: 2em 0; }
li.task { list-style: none; margin-left: -1.4em; }
"""

PYG_CSS = (
    HtmlFormatter(style="default").get_style_defs("pre code")
    + "\n@media (prefers-color-scheme: dark) {\n"
    + HtmlFormatter(style="monokai").get_style_defs("pre code")
    + "\npre code { background: none; } }\n"
)

TASK_RE = re.compile(r"<li>(<p>)?\[([ xX])\] ")


def _task_item(m: re.Match[str]) -> str:
    checked = " checked" if m.group(2) != " " else ""
    return f'<li class="task">{m.group(1) or ""}<input type="checkbox" disabled{checked}> '


def render(text: str, title: str) -> str:
    body = MD.render(text)
    body = TASK_RE.sub(_task_item, body)
    return (
        f"<!doctype html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title><style>{CSS}\n{PYG_CSS}</style>"
        f"</head><body>{body}</body></html>"
    )


class ViewerWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, default_width=900, default_height=1000)
        self.file: Gio.File | None = None
        self.monitor: Gio.FileMonitor | None = None
        self.scroll_y = 0

        self.title = Adw.WindowTitle(title="Markdown Viewer")
        header = Adw.HeaderBar(title_widget=self.title)

        open_btn = Gtk.Button(icon_name="document-open-symbolic", tooltip_text="Open (Ctrl+O)")
        open_btn.connect("clicked", lambda *_: self.choose_file())
        header.pack_start(open_btn)

        reload_btn = Gtk.Button(icon_name="view-refresh-symbolic", tooltip_text="Reload (Ctrl+R)")
        reload_btn.connect("clicked", lambda *_: self.reload())
        header.pack_end(reload_btn)

        self.web = WebKit.WebView(vexpand=True)
        self.web.connect("decide-policy", self.on_decide_policy)
        self.web.connect("load-changed", self.on_load_changed)

        self.status = Adw.StatusPage(
            icon_name="text-x-generic-symbolic",
            title="No Document",
            description="Open a Markdown file or drop one here",
            vexpand=True,
        )
        self.stack = Gtk.Stack()
        self.stack.add_named(self.status, "empty")
        self.stack.add_named(self.web, "doc")

        view = Adw.ToolbarView(content=self.stack)
        view.add_top_bar(header)
        self.set_content(view)

        drop = Gtk.DropTarget.new(Gio.File, Gdk.DragAction.COPY)
        drop.connect("drop", self.on_drop)
        self.add_controller(drop)

        for name, accel, cb in (
            ("open", "<Ctrl>o", lambda *_: self.choose_file()),
            ("reload", "<Ctrl>r", lambda *_: self.reload()),
            ("close", "<Ctrl>w", lambda *_: self.close()),
        ):
            act = Gio.SimpleAction.new(name, None)
            act.connect("activate", cb)
            self.add_action(act)
            app.set_accels_for_action(f"win.{name}", [accel])

    # --- file handling -------------------------------------------------
    def on_drop(self, _target: Gtk.DropTarget, gfile: Gio.File, _x: float, _y: float) -> bool:
        self.load(gfile)
        return True

    def choose_file(self):
        dialog = Gtk.FileDialog(title="Open Markdown File")
        f = Gtk.FileFilter(name="Markdown")
        for pat in ("*.md", "*.markdown", "*.mdown", "*.mkd", "*.txt"):
            f.add_pattern(pat)
        f.add_mime_type("text/markdown")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(f)
        dialog.set_filters(filters)
        if self.file and self.file.get_parent():
            dialog.set_initial_folder(self.file.get_parent())

        def done(dlg, res):
            with contextlib.suppress(GLib.Error):  # raised when the user cancels
                self.load(dlg.open_finish(res))

        dialog.open(self, None, done)

    def load(self, gfile: Gio.File) -> None:
        self.file = gfile
        if self.monitor:
            self.monitor.cancel()
        self.monitor = gfile.monitor_file(Gio.FileMonitorFlags.WATCH_MOVES, None)
        self.monitor.connect("changed", self.on_file_changed)
        self.scroll_y = 0
        self.render_file()

    def reload(self):
        if self.file:
            self.web.evaluate_javascript(
                "window.scrollY", -1, None, None, None, self._got_scroll_then_render
            )

    def _got_scroll_then_render(self, web, res):
        try:
            self.scroll_y = int(web.evaluate_javascript_finish(res).to_double())
        except Exception:
            self.scroll_y = 0
        self.render_file()

    def render_file(self) -> None:
        if self.file is None:
            return
        try:
            _ok, data, _etag = self.file.load_contents(None)
            text = data.decode("utf-8", errors="replace")
        except GLib.Error as e:
            self.title.set_subtitle("")
            self.status.set_title("Cannot Open File")
            self.status.set_description(e.message)
            self.stack.set_visible_child_name("empty")
            return
        name = self.file.get_basename() or self.file.get_uri()
        self.title.set_title(name)
        parent = self.file.get_parent()
        self.title.set_subtitle((parent.get_path() if parent else None) or "")
        base = parent.get_uri() + "/" if parent else None
        self.web.load_html(render(text, name), base)
        self.stack.set_visible_child_name("doc")

    def on_file_changed(self, _mon, _f, _other, event):
        if event in (
            Gio.FileMonitorEvent.CHANGES_DONE_HINT,
            Gio.FileMonitorEvent.CREATED,
            Gio.FileMonitorEvent.RENAMED,
            Gio.FileMonitorEvent.MOVED_IN,
        ):
            self.reload()

    # --- web view --------------------------------------------------------
    def on_load_changed(self, web, event):
        if event == WebKit.LoadEvent.FINISHED and self.scroll_y:
            web.evaluate_javascript(
                f"window.scrollTo(0, {self.scroll_y})", -1, None, None, None, None, None
            )

    def on_decide_policy(self, _web, decision, kind):
        if kind != WebKit.PolicyDecisionType.NAVIGATION_ACTION:
            return False
        action = decision.get_navigation_action()
        if action.get_navigation_type() != WebKit.NavigationType.LINK_CLICKED:
            return False
        uri = action.get_request().get_uri()
        parent = self.file.get_parent() if self.file else None
        here = (parent.get_uri() + "/" if parent else None, self.file and self.file.get_uri())
        if "#" in uri and uri.split("#")[0] in here:
            return False  # in-page anchor: let WebKit scroll to it
        decision.ignore()
        target = Gio.File.new_for_uri(uri.split("#")[0])
        if uri.startswith("file:") and (target.get_basename() or "").lower().endswith(
            (".md", ".markdown")
        ):
            self.load(target)  # follow links between markdown files in-app
        else:
            Gtk.UriLauncher.new(uri).launch(self, None, None, None)
        return True


class App(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id=APP_ID,
            flags=Gio.ApplicationFlags.HANDLES_OPEN | Gio.ApplicationFlags.NON_UNIQUE,
        )

    def do_activate(self):
        ViewerWindow(self).present()

    def do_open(self, files, _n, _hint):
        for f in files:
            win = ViewerWindow(self)
            win.load(f)
            win.present()


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
