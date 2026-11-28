project('mdview',
  version: '0.1.0',
  license: 'MIT',
  meson_version: '>= 0.62.0',
)

app_id = 'io.github.vzhn.mdview'
datadir = get_option('datadir')

install_data('mdview.py',
  rename: 'mdview',
  install_dir: get_option('bindir'),
  install_mode: 'rwxr-xr-x',
)
install_data('data' / app_id + '.desktop',
  install_dir: datadir / 'applications',
)
install_data('data' / app_id + '.metainfo.xml',
  install_dir: datadir / 'metainfo',
)
install_data('data' / 'icons' / app_id + '.svg',
  install_dir: datadir / 'icons' / 'hicolor' / 'scalable' / 'apps',
)

desktop_file_validate = find_program('desktop-file-validate', required: false)
if desktop_file_validate.found()
  test('validate-desktop', desktop_file_validate,
    args: [meson.current_source_dir() / 'data' / app_id + '.desktop'])
endif

appstreamcli = find_program('appstreamcli', required: false)
if appstreamcli.found()
  test('validate-metainfo', appstreamcli,
    args: ['validate', '--no-net', '--explain',
           meson.current_source_dir() / 'data' / app_id + '.metainfo.xml'])
endif
