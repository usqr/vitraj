# Changelog

## 2.1.0 (2026-12-04)
### Added

- **Linux and Windows releases**: `vitraj-linux-x86_64.tar.gz` and
  `vitraj-windows-x86_64.zip`.

### Fixed

- **Sort by column**: it raised a `TypeError` with PySide6.
- **Tutorial**: it raised a `NameError` (old module name).
- **Tutorial**: the GoTo step did not continue after GoTo opened the folder.

## 2.0.1 (2026-11-25)
### Added

- **Audio and video in the file preview**: the new File Preview Media plugin shows
  video files (MP4, MOV, WebM, MKV, AVI, MPEG, OGV) and audio files (MP3, M4A, AAC,
  WAV, FLAC, Ogg, Opus, AIFF). A video shows its first frame. An audio file shows its
  cover art, title, and artist. Playback does not start by itself: press Cmd+Alt+P
  (Mac) or Ctrl+Alt+P to play or pause. Press Cmd+Alt+Left/Right (Mac) or
  Ctrl+Alt+Left/Right to seek 5 seconds.
- **Plugin API**: `PreviewWidget.show_widget(widget)` shows a widget of a plugin in the
  preview. `PreviewWidget.show_message(text)` shows a text.

## 2.0.0 (2026-11-25)
### Changed (plugin API)

- **BREAKING: vitraj uses PySide6 (Qt 6), not PyQt5 (Qt 5)**: plugins that import
  PyQt5 continue to load: vitraj maps these imports to PySide6. But the map cannot
  hide all differences. For example, enum values through an instance (`self.Yes`)
  do not work. Write new plugins with PySide6.

- **`DirectoryPane.set_path()` is asynchronous**: the pane resolves the path in a
  background thread, so a slow drive no longer blocks the window. When `set_path()`
  returns, the pane can still show the old location: use `callback` to run code after
  the new location loads. Errors no longer raise from `set_path()`. vitraj calls
  `onerror(e, url)` in the main thread instead: return the next URL to try, or `None`
  to stop. Raise the error to report it. At the root, the default `onerror` stops
  without an error.

### Added

- **File preview (F3)**: Press F3, Cmd+Y (Mac), or Shift+F3 to preview files in the
  opposite pane. Preview updates live as you navigate with arrow keys. Press F3 or Escape
  to exit. Supports:
  - Text files (100+ extensions + UTF-8 auto-detection, truncated at 1MB)
  - Images: PNG, JPG, GIF, BMP, SVG, ICO, WEBP with resolution and file size info bar
  - AVIF images via Pillow with resolution info
  - PDF rendering via PyMuPDF, with all pages. Go to the next or previous page with the
    arrow buttons, Cmd+Alt+Down / Cmd+Alt+Up (Mac), or Ctrl+PgDown / Ctrl+PgUp.
  - Zoom for images and PDF pages: the toolbar buttons, Cmd/Ctrl + mouse wheel, pinch
    (Mac), Cmd/Ctrl+= (zoom in), Cmd/Ctrl+- (zoom out), Cmd/Ctrl+0 (actual size), and
    Cmd/Ctrl+9 (fit). vitraj renders PDF pages again at the zoom, so the text stays sharp.
  - Directory stats (file count, folder count, total size)
  - Binary/unsupported file fallback with file size
- **Parent directory entry (..)**: Toggle via Command Palette to show `..` at the top of
  every non-root directory. Double-click or Enter navigates to parent. Setting persists
  per pane.
- **macOS folder access**: Added TCC usage descriptions for Downloads, Desktop, Documents,
  Removable Volumes, and Network Volumes. App is ad-hoc signed during freeze for TCC
  compliance.
### Fixed

- **macOS crash on macOS 26**: Fixed SIGSEGV in `PyObjCClass_NewMetaClass` caused by
  pyobjc-core 7.1 being incompatible with macOS 26's Objective-C runtime under Rosetta.
  Upgraded pyobjc-core from 7.1 to 12.1.
- **Python 3.14 compatibility**: Fixed `ImportError` for `traceback._some_str` (private
  API removed in 3.14), `AttributeError` for read-only `TracebackException.exc_type`
  property, and `TypeError` from float-to-int conversion in `QSize`/`QPoint`/`setPointSize`
  (implicit conversion removed in 3.14).
- **Slow GoTo quicksearch (Cmd+P)**: Cached `CoreServices.framework` loading which took
  ~800ms per Spotlight query with pyobjc-core 12.1. Pre-warms the framework at startup.
- **Frozen app: osxtrash not found**: Moved osxtrash `.so` to `Contents/Frameworks`
  (where PyInstaller 6.x sets `sys._MEIPASS`) instead of `Contents/MacOS`.
- **Escape sequence warning** in `tutorial.py` docstring (`\F` is invalid in Python 3.14+).

### Removed

- **License check**: fman is open source, so vitraj has no license check. The
  "NOT REGISTERED" window title, the start-up splash screen, the
  `install_license_key` command, and the `User.json` install prompt are
  removed. The `rsa` dependency is removed.

### Changed

- **Upgraded all dependencies** for Python 3.9+ / 3.14 compatibility:
  - PyInstaller: 4.4 -> 6.19.0
  - pyobjc-core: 7.1 -> 12.1 (macOS)
  - rsa: 3.4.2 -> 4.9
  - boto3: 1.17.26 -> 1.35.99
  - requests: 2.25.1 -> 2.32.3
  - Send2Trash: 1.4.2/1.5.0 -> 1.8.3 (Windows/Linux)
  - distro: 1.0.4 -> 1.9.0 (Linux)
  - pywinpty: 0.5.7 -> 2.0.14 (Windows)
  - pywin32: 300 -> 308 (Windows)
  - PyQt5: 5.15.4 -> 5.15.11 (Windows, aligned with other platforms)
- **New dependencies**: PyMuPDF 1.27.2.2 (PDF preview), Pillow 11.2.1 (AVIF support)
- **Updated fbs dependency syntax** from egg fragment to PEP 440 Direct URL format
  for compatibility with modern pip.
- **Removed Python 3.5/3.6 compatibility workarounds**: Removed unnecessary
  `try/except TypeError` around `Path.resolve(strict=True)` and updated
  version-specific comments.
- **Reduced macOS app bundle size** from ~110MB to ~77MB by stripping unused
  Qt frameworks (QtQml, QtQuick, QtWebSockets), unused Qt plugins, and
  build-only dependencies (boto3/botocore) from the frozen bundle.