import os
import sys
import json
import base64
import hashlib
import ctypes
from ctypes import wintypes
import threading
import tempfile
import subprocess
import re
import time
import urllib.parse
import urllib.request
import urllib.error
from collections import deque

import webview

basedir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if basedir not in sys.path:
    sys.path.insert(0, basedir)

from src.runtime import runtime
from src.execution import analyzer
from src.update import paths
from src.ui.manager import EventManager
from src.ui.filewatcher import DirectoryWatcher

scripts_path = paths.scriptsdir()
main_ui_path = os.path.join(basedir, "src", "ui", "main.html")
rconsole_ui_path = os.path.join(basedir, "src", "ui", "rconsole.html")
workspace_path = paths.workspacedir()
save_path = os.path.join(paths.appdatadir(), "save.json")


def workspace_target(file_name):
    text = str(file_name or "").replace("\\", "/").strip()
    if not text or text.startswith("/") or text.startswith("~"):
        raise ValueError("invalid workspace file path")
    parts = []
    for piece in text.split("/"):
        if not piece or piece == ".":
            continue
        if piece == ".." or ":" in piece:
            raise ValueError("invalid workspace file path")
        parts.append(piece)
    if not parts:
        raise ValueError("invalid workspace file path")
    root = os.path.realpath(workspace_path)
    target = os.path.realpath(os.path.join(root, *parts))
    try:
        inside = os.path.normcase(os.path.commonpath([root, target])) == os.path.normcase(root)
    except ValueError:
        inside = False
    if not inside:
        raise ValueError("invalid workspace file path")
    return target


def script_target(file_name):
    text = str(file_name or "").replace("\\", "/").strip()
    if not text or text.startswith("/") or text.startswith("~"):
        raise ValueError("Invalid script filename")
    parts = []
    for piece in text.split("/"):
        if not piece or piece == ".":
            continue
        if piece == ".." or ":" in piece:
            raise ValueError("Invalid script filename")
        parts.append(validate_file_piece(piece))
    if not parts:
        raise ValueError("Invalid script filename")
    root = os.path.realpath(scripts_path)
    target = os.path.realpath(os.path.join(root, *parts))
    try:
        inside = os.path.normcase(os.path.commonpath([root, target])) == os.path.normcase(root)
    except ValueError:
        inside = False
    if not inside:
        raise ValueError("Invalid script filename")
    return target


def validate_file_piece(piece):
    piece = piece.rstrip(" .")
    if not piece or piece in (".", "..") or re.search(r'[<>:"/\\|?*\x00-\x1f]', piece):
        raise ValueError("Invalid filename")
    if re.match(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?$', piece, re.I):
        raise ValueError("That filename is reserved by Windows")
    return piece


class BetterIncognitoInterfaceAPI:
    MaxWidth = 800
    MaxHeight = 450

    def __init__(self):
        self._attached_window = None
        self._theme_path = os.path.join(os.path.dirname(save_path), "theme.json")
        self._theme_dir = os.path.join(os.path.dirname(save_path), "themes")
        self._theme_lock = threading.Lock()
        self._settings_path = os.path.join(os.path.dirname(save_path), "settings.json")
        self._settings_lock = threading.Lock()
        try:
            with open(self._theme_path, encoding="utf-8") as file:
                self._theme = self._theme_entry(json.load(file))
        except (OSError, ValueError):
            self._theme = self._theme_entry({"name": "Dark", "colors": {}})
        self._workspace_lock = threading.RLock()
        self._console_lock = threading.Lock()
        self._console_input = None
        self._console_input_counter = 0
        self._console_messages = deque(maxlen=2000)
        self._console_timer = None
        self._console_ready = False
        self._console_visible = self._console_preference()
        self._console_title = "Console"
        self._rconsole_lock = threading.Lock()
        self._rconsole_window_lock = threading.RLock()
        self._rconsole_window = None
        self._rconsole_input = None
        self._rconsole_input_counter = 0
        self._rconsole_messages = deque(maxlen=2000)
        self._rconsole_timer = None
        self._rconsole_ready = False
        self._rconsole_visible = False
        self._rconsole_title = "RConsole"
        self._closing = False
        self._file_watch_lock = threading.Lock()
        self._file_watcher = None
        self._hub_lock = threading.Lock()
        self._hub_cache = {}
        self._hub_source_cache = {}
        self.engine = runtime()

    def ExecuteScript(self, content: str):
        try:
            ok, detail = self.engine.run(content, show=False)
        except Exception as problem:
            with self._workspace_lock:
                self._workspace_cache = {}
                self._workspace_last_json = None
            message = str(problem) or "Couldn't run your script. Restart Roblox and try again."
            self.Notify("error", message)
            return json.dumps({'success': False, 'message': message})
        with self._workspace_lock:
            self._workspace_cache = {}
            self._workspace_last_json = None
        if not ok:
            message = str(detail) or "Couldn't run your script."
            self.Notify("error", message)
            return json.dumps({'success': False, 'message': message})
        return json.dumps({'success': True, 'message': ""})

    def _hubRequest(self, url, expect_json=True):
        headers = {
            'User-Agent': 'BetterIncognitoV3/3.0',
            'Accept': 'application/json' if expect_json else 'text/plain, */*',
        }
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=12 if expect_json else 15) as response:
                body = response.read(6 * 1024 * 1024 + 1)
        except urllib.error.HTTPError as error:
            try:
                error.close()
            except Exception:
                pass
            if error.code == 429:
                raise RuntimeError('Provider rate limit reached. Wait a minute and try again.') from error
            raise RuntimeError(f'Provider returned an error (HTTP {error.code}).') from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise RuntimeError("Couldn't reach the script provider. Check your internet connection.") from error
        if len(body) > 6 * 1024 * 1024:
            raise RuntimeError('Provider response was too large.')
        text = body.decode('utf-8', errors='replace').lstrip('\ufeff')
        return json.loads(text) if expect_json else text

    @staticmethod
    def _hubImage(value, base_url):
        if not isinstance(value, str) or not value.strip():
            return ''
        value = value.strip()
        if value.startswith('http://') or value.startswith('https://'):
            return value
        if value.startswith('/'):
            return urllib.parse.urljoin(base_url, value)
        return ''

    @staticmethod
    def _hubViews(value):
        try:
            number = max(0, int(value or 0))
        except (TypeError, ValueError):
            number = 0
        if number >= 1000000:
            return f"{number / 1000000:.1f}M views".replace('.0M', 'M')
        if number >= 1000:
            return f"{number / 1000:.1f}k views".replace('.0k', 'k')
        return f"{number} views"

    def FetchHubScripts(self, provider, query="", page=1, sort="recent"):
        provider = str(provider or '').strip()
        if provider not in ('scriptblox', 'robloxscripts'):
            return json.dumps({'success': False, 'message': 'Unknown script provider.', 'items': []})
        query = str(query or '').strip()[:80]
        try:
            page = max(1, min(200, int(page or 1)))
        except (TypeError, ValueError):
            page = 1
        sort = 'popular' if sort == 'popular' else 'recent'
        cache_key = (provider, query.lower(), page, sort)
        with self._hub_lock:
            cached = self._hub_cache.get(cache_key)
            if cached and time.time() - cached[0] < 60:
                return cached[1]
        try:
            items = []
            if provider == 'scriptblox':
                params = {
                    'page': page,
                    'max': 16,
                    'patched': '0',
                    'order': 'desc',
                    'sortBy': 'views' if sort == 'popular' else 'updatedAt',
                }
                endpoint = 'fetch'
                if query:
                    endpoint = 'search'
                    params['q'] = query
                url = f"https://scriptblox.com/api/script/{endpoint}?{urllib.parse.urlencode(params)}"
                data = self._hubRequest(url, True)
                if not isinstance(data, dict):
                    raise RuntimeError('Unexpected response from Script Blox.')
                if isinstance(data.get('message'), str) and not isinstance(data.get('result'), dict):
                    raise RuntimeError(data['message'][:160])
                result = data.get('result') or {}
                raw_items = result.get('scripts') if isinstance(result.get('scripts'), list) else []
                for entry in raw_items:
                    if not isinstance(entry, dict) or entry.get('isPatched'):
                        continue
                    slug = str(entry.get('slug') or entry.get('_id') or '').strip()
                    title = str(entry.get('title') or '').strip()
                    if not slug or not title:
                        continue
                    game = entry.get('game') if isinstance(entry.get('game'), dict) else {}
                    game_name = str(game.get('name') or '').strip()
                    if entry.get('isUniversal') and (not game_name or game_name.lower() in ('script hub', 'universal')):
                        game_name = 'Universal'
                    badge = 'Paid' if entry.get('scriptType') == 'paid' else ('Key' if entry.get('key') else 'Keyless')
                    image = self._hubImage(entry.get('image'), 'https://scriptblox.com') or self._hubImage(game.get('imageUrl'), 'https://scriptblox.com')
                    credits = entry.get('credits') if isinstance(entry.get('credits'), list) else []
                    author = ', '.join(str(c).strip()[:30] for c in credits[:2] if str(c).strip())
                    description = str(entry.get('description') or entry.get('features') or '').strip()
                    if not description:
                        script_name = str(entry.get('scriptName') or '').strip()
                        description = script_name if script_name and script_name.lower() != title.lower() else ''
                        if author:
                            description = f"{description} by {author}" if description else f"By {author}"
                        if not description:
                            description = f"{game_name} script" if game_name else 'Community script'
                    items.append({
                        'provider': provider,
                        'id': str(entry.get('_id') or slug),
                        'slug': slug,
                        'title': title,
                        'description': ' '.join(description.split())[:400],
                        'image': image,
                        'gameName': game_name[:60],
                        'badge': badge,
                        'viewsText': self._hubViews(entry.get('views')),
                        'loader': str(entry.get('script') or ''),
                    })
                total_pages = result.get('totalPages') or 0
                try:
                    total_pages = int(total_pages)
                except (TypeError, ValueError):
                    total_pages = 0
                has_more = bool(result.get('nextPage')) or (total_pages > page)
                if total_pages <= 0:
                    total_pages = page + 1 if has_more else page
            else:
                params = {
                    'limit': 16,
                    'page': page,
                    'patched': 'false',
                    'sort': 'most-viewed' if sort == 'popular' else 'newest',
                }
                if query:
                    params['q'] = query
                url = f"https://robloxscripts.com/api/v1/scripts?{urllib.parse.urlencode(params)}"
                data = self._hubRequest(url, True)
                if not isinstance(data, dict):
                    raise RuntimeError('Unexpected response from Roblox Scripts.')
                if data.get('error'):
                    raise RuntimeError(str(data['error'])[:160])
                raw_items = data.get('data') if isinstance(data.get('data'), list) else []
                for entry in raw_items:
                    if not isinstance(entry, dict) or entry.get('patched') or entry.get('status') in ('patched', 'broken'):
                        continue
                    slug = str(entry.get('slug') or entry.get('id') or '').strip()
                    title = str(entry.get('title') or '').strip()
                    if not slug or not title:
                        continue
                    game = entry.get('game') if isinstance(entry.get('game'), dict) else {}
                    game_name = str(game.get('name') or '').strip()
                    if entry.get('isUniversal') and not game_name:
                        game_name = 'Universal'
                    access_type = str(entry.get('accessType') or 'free')
                    badge = 'Paid' if access_type == 'paid' else ('Key' if entry.get('key') or access_type == 'key' else 'Keyless')
                    image = self._hubImage(entry.get('image'), 'https://robloxscripts.com') or self._hubImage(game.get('iconUrl'), 'https://robloxscripts.com')
                    description = ' '.join(str(entry.get('description') or '').replace('**', '').replace('__', '').split()).strip()
                    if not description:
                        author = entry.get('author') if isinstance(entry.get('author'), dict) else {}
                        username = str(author.get('username') or '').strip()
                        description = f"By {username}" if username else (f"{game_name} script" if game_name else 'Community script')
                    items.append({
                        'provider': provider,
                        'id': str(entry.get('id') or slug),
                        'slug': slug,
                        'title': title,
                        'description': description[:400],
                        'image': image,
                        'gameName': game_name[:60],
                        'badge': badge,
                        'viewsText': self._hubViews(entry.get('views')),
                        'loader': str(entry.get('script') or ''),
                    })
                pagination = data.get('pagination') if isinstance(data.get('pagination'), dict) else {}
                has_more = bool(pagination.get('hasMore'))
                try:
                    total_pages = int(pagination.get('pages') or (page + 1 if has_more else page))
                except (TypeError, ValueError):
                    total_pages = page + 1 if has_more else page
            response = json.dumps({'success': True, 'items': items[:16], 'hasMore': has_more, 'totalPages': total_pages, 'page': page, 'provider': provider})
            with self._hub_lock:
                if len(self._hub_cache) >= 40:
                    self._hub_cache.pop(next(iter(self._hub_cache)))
                self._hub_cache[cache_key] = (time.time(), response)
            return response
        except Exception as error:
            message = str(error).strip() or "Couldn't load scripts right now. Try again later."
            return json.dumps({'success': False, 'message': message[:200], 'items': []})

    def FetchHubScriptSource(self, provider, slug, fallback=""):
        provider = str(provider or '').strip()
        slug = str(slug or '').strip()
        fallback = str(fallback or '')
        if provider not in ('scriptblox', 'robloxscripts') or not slug or len(slug) > 300 or any(ord(c) < 32 for c in slug):
            return json.dumps({'success': False, 'message': 'Invalid script identifier.'})
        cache_key = (provider, slug)
        with self._hub_lock:
            cached = self._hub_source_cache.get(cache_key)
            if cached and time.time() - cached[0] < 300:
                return cached[1]
        try:
            encoded = urllib.parse.quote(slug, safe='')
            url = f"https://scriptblox.com/api/script/raw/{encoded}" if provider == 'scriptblox' else f"https://robloxscripts.com/raw/{encoded}"
            content = self._hubRequest(url, False).strip()
            if not content:
                raise RuntimeError('Empty script.')
            response = json.dumps({'success': True, 'content': content})
        except Exception:
            if not fallback.strip():
                return json.dumps({'success': False, 'message': "Couldn't download this script. Check your connection and try again."})
            response = json.dumps({'success': True, 'content': fallback})
        with self._hub_lock:
            if len(self._hub_source_cache) >= 60:
                self._hub_source_cache.pop(next(iter(self._hub_source_cache)))
            self._hub_source_cache[cache_key] = (time.time(), response)
        return response

    def CheckRoblox(self):
        try:
            pid = self.engine.processpresent()
        except Exception:
            pid = 0
        if not pid:
            return json.dumps({
                'running': False,
                'message': "Roblox is not running. Open Roblox and join a game first.",
            })
        return json.dumps({'running': True, 'pid': int(pid), 'message': ""})

    def InitInject(self):
        try:
            ok, detail = self.engine.inject(show=False)
        except Exception as problem:
            message = str(problem) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        if not ok:
            message = str(detail) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        if isinstance(detail, dict) and detail.get("waiting"):
            msg = "Attached in menu. Waiting for a game..." if detail.get("in_menu") else "Attached. Waiting for game to load..."
            return json.dumps({'success': True, 'waiting': True, 'message': msg})
        runner = self.engine.runner
        if runner is None or not runner.holderaddr():
            return json.dumps({'success': False, 'message': "The listener isn't running. Click Attach and try again."})
        return json.dumps({'success': True, 'message': "Attached to Roblox."})

    def GetStatus(self):
        runner = self.engine.runner
        attached = self.engine.attached()
        pid = 0
        if runner is not None and getattr(runner, "mem", None) is not None:
            pid = getattr(runner.mem, "pid", 0) or 0
        return json.dumps({'attached': attached, 'pid': int(pid), 'state': self.engine._state})

    def FetchAppVersion(self):
        return "3"

    def FetchIDEData(self):
        path = os.path.join(basedir, 'src', 'ui', 'api-docs.json')
        if not os.path.isfile(path):
            return "{}"
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()

    def AnalyzeLuau(self, source, known_globals=None):
        try:
            result = analyzer.analyze(source, known_globals)
        except Exception as problem:
            result = {'ok': False, 'engine': 'none', 'diagnostics': [], 'error': str(problem)}
        return json.dumps(result)

    def MinimizeWindow(self):
        self._attached_window.minimize()

    def ToggleMaximizeWindow(self):
        return self._toggleMaximize(self._attached_window)

    def _toggleMaximize(self, window):
        if window is None:
            return False
        native = getattr(window, 'native', None)
        if native is not None:
            try:
                import clr
                clr.AddReference('System.Windows.Forms')
                from System import Action
                from System.Windows.Forms import FormWindowState, Screen
            except Exception:
                native = None
            else:
                result = {}

                def toggle():
                    try:
                        form = window.native
                        if form.WindowState == FormWindowState.Maximized:
                            form.WindowState = FormWindowState.Normal
                            result['maximized'] = False
                        else:
                            form.MaximizedBounds = Screen.FromControl(form).WorkingArea
                            form.WindowState = FormWindowState.Maximized
                            result['maximized'] = True
                    except Exception:
                        result['maximized'] = False

                try:
                    native.Invoke(Action(toggle))
                    return result.get('maximized', False)
                except Exception:
                    return False
        try:
            if bool(getattr(window, 'maximized', False)):
                window.restore()
                return False
            window.maximize()
            return True
        except Exception:
            return False

    def _syncMaximized(self, window, maximized):
        if window is None:
            return
        try:
            window.evaluate_js(f"setWindowMaximized({'true' if maximized else 'false'});")
        except Exception:
            pass

    def mainWindowMaximized(self):
        self._syncMaximized(self._attached_window, True)

    def mainWindowRestored(self):
        self._syncMaximized(self._attached_window, False)

    def mainLoaded(self):
        with self._console_lock:
            self._console_ready = True
            visible = self._console_visible
            title = self._console_title
            closing = self._closing
            self._scheduleConsole()
        window = self._attached_window
        if window is None or closing:
            return
        try:
            window.evaluate_js(f"setConsoleVisible({'true' if visible else 'false'}, false);")
            window.evaluate_js(f"setConsoleTitle({json.dumps(title)});")
        except Exception:
            pass

    def rconsoleWindowMaximized(self, window=None):
        self._syncMaximized(window if window is not None else self._live_rconsole_window(), True)

    def rconsoleWindowRestored(self, window=None):
        self._syncMaximized(window if window is not None else self._live_rconsole_window(), False)

    def CloseWindow(self):
        self.stopConsole()
        self.stopFileWatcher()
        try:
            self.engine.stopbridge()
        except Exception:
            pass
        self._attached_window.destroy()

    def FetchStoredScripts(self):
        scripts = []
        if os.path.isdir(scripts_path):
            for root, dirs, names in os.walk(scripts_path):
                dirs.sort()
                relative_root = os.path.relpath(root, scripts_path).replace(os.sep, '/')
                if relative_root != '.':
                    scripts.append({'name': relative_root, 'type': 'folder'})
                for name in sorted(names):
                    if not name.lower().endswith(('.lua', '.luau', '.txt')):
                        continue
                    file_path = os.path.join(root, name)
                    relative = os.path.relpath(file_path, scripts_path).replace(os.sep, '/')
                    try:
                        with open(file_path, 'r', encoding='utf-8') as file:
                            scripts.append({'name': relative, 'content': file.read()})
                    except (OSError, UnicodeDecodeError):
                        continue
        return json.dumps(scripts)

    def WatchFiles(self):
        with self._file_watch_lock:
            if self._closing:
                return False
            if self._file_watcher is None:
                self._file_watcher = DirectoryWatcher(
                    {'scripts': scripts_path, 'workspace': workspace_path},
                    self._filesChanged, self._fileWatchError
                )
            self._file_watcher.start()
        return True

    def _filesChanged(self, root):
        if not self._closing and self._attached_window is not None:
            if root == 'workspace':
                with self._workspace_lock:
                    self._workspace_cache = {}
            self._attached_window.evaluate_js(f'onFilesChanged({json.dumps(root)})')

    def _fileWatchError(self, error):
        if not self._closing:
            print(f"File watcher stopped: {error}", file=sys.stderr)
            self.Notify('error', "File updates stopped. Restart the app to resume them.")

    def stopFileWatcher(self):
        with self._file_watch_lock:
            watcher = self._file_watcher
            self._file_watcher = None
        if watcher is not None:
            watcher.stop()

    def _storedTarget(self, file_name, root):
        if root == 'workspace':
            name = str(file_name or "").replace("\\", "/").strip()
            workspace_target(name)
            parts = [part for part in name.split("/") if part and part != "."]
            target = os.path.join(workspace_path, *parts)
            return target, "/".join(parts)
        if root == 'scripts':
            target = script_target(file_name)
            relative = os.path.relpath(target, os.path.realpath(scripts_path)).replace(os.sep, "/")
            return target, relative
        raise ValueError("Invalid file root")

    def _cleanNewRelativeName(self, new_name, root):
        text = str(new_name or "").replace("\\", "/").strip()
        pieces = text.split("/")
        clean = []
        for piece in pieces:
            stripped = piece.strip()
            if stripped in ("", "."):
                continue
            clean.append(validate_file_piece(stripped))
        if not clean:
            raise ValueError("Invalid filename")
        if root == 'scripts' and not clean[-1].lower().endswith(('.lua', '.luau', '.txt')):
            clean[-1] += '.lua'
        return "/".join(clean)

    def RenameStoredFile(self, file_name, new_name, root):
        with self._workspace_lock:
            source, _ = self._storedTarget(file_name, root)
            relative = self._cleanNewRelativeName(new_name, root)
            if root == 'workspace':
                workspace_target(relative)
                target = os.path.join(workspace_path, *relative.split("/"))
            else:
                target = script_target(relative)
            workspace_root = os.path.realpath(workspace_path if root == 'workspace' else scripts_path)
            target_root = os.path.realpath(target)
            if os.path.normcase(os.path.commonpath([workspace_root, target_root])) != os.path.normcase(workspace_root):
                raise ValueError("Invalid destination path")
            if not os.path.isfile(source):
                raise FileNotFoundError("The selected file no longer exists")
            if os.path.normcase(os.path.abspath(source)) == os.path.normcase(os.path.abspath(target)):
                if os.path.basename(source) == os.path.basename(target):
                    return relative
            elif os.path.exists(target):
                raise FileExistsError("A file with that name already exists")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            os.rename(source, target)
            cache = getattr(self, "_workspace_cache", None)
            if cache is not None:
                cache.pop(source, None)
                cache.pop(target, None)
            return relative

    def DuplicateStoredFile(self, file_name, root):
        with self._workspace_lock:
            source, relative = self._storedTarget(file_name, root)
            if not os.path.isfile(source):
                raise FileNotFoundError("The selected file no longer exists")
            parent = os.path.dirname(source)
            stem, extension = os.path.splitext(os.path.basename(source))
            if not extension and root == 'scripts':
                extension = '.lua'
            counter = 1
            while True:
                candidate_name = f"{stem} ({counter}){extension}"
                candidate = os.path.join(parent, candidate_name)
                try:
                    with open(source, 'rb') as original, open(candidate, 'xb') as copy:
                        copy.write(original.read())
                    break
                except FileExistsError:
                    counter += 1
            folder = relative.rsplit("/", 1)[0] + "/" if "/" in relative else ""
            return folder + candidate_name

    def RevealStoredFile(self, file_name, root):
        if root not in ('scripts', 'workspace'):
            raise ValueError("Invalid file root")
        folder = scripts_path if root == 'scripts' else workspace_path
        if not str(file_name or "").strip():
            os.makedirs(folder, exist_ok=True)
            subprocess.Popen(['explorer.exe', os.path.normpath(folder)])
            return True
        target, _ = self._storedTarget(file_name, root)
        if not os.path.exists(target) and not os.path.islink(target):
            raise FileNotFoundError("The selected file no longer exists")
        subprocess.Popen(['explorer.exe', '/select,' + os.path.normpath(target)])
        return True

    def DeleteStoredFile(self, file_name, root):
        with self._workspace_lock:
            target, _ = self._storedTarget(file_name, root)
            resolved = os.path.realpath(target)
            if not (os.path.isfile(target) or os.path.islink(target)):
                raise FileNotFoundError("The selected file no longer exists")
            os.remove(target)
            cache = getattr(self, "_workspace_cache", None)
            if cache is not None:
                cache.pop(target, None)
                cache.pop(resolved, None)
            return True

    def FetchWorkspaceFiles(self, known_signature=None):
        with self._workspace_lock:
            return self._fetchWorkspaceFiles(known_signature)

    def _fetchWorkspaceFiles(self, known_signature):
        cache = getattr(self, "_workspace_cache", None)
        if cache is None:
            cache = {}
        files = []
        seen = {}
        if os.path.isdir(workspace_path):
            for root, dirs, names in os.walk(workspace_path):
                dirs.sort()
                relative_root = os.path.relpath(root, workspace_path).replace(os.sep, '/')
                if relative_root != '.':
                    files.append({'name': relative_root, 'type': 'folder'})
                for name in sorted(names):
                    path = os.path.join(root, name)
                    relative = os.path.relpath(path, workspace_path).replace(os.sep, "/")
                    stat_key = None
                    try:
                        info = os.stat(path)
                        stat_key = (info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_size)
                    except OSError:
                        pass
                    cached = cache.get(path) if stat_key is not None else None
                    cacheable = True
                    if cached is not None and cached[0] == stat_key:
                        entry = cached[1]
                    else:
                        content = ""
                        binary = False
                        try:
                            if stat_key is not None and stat_key[3] > 2 * 1024 * 1024:
                                binary = True
                            else:
                                with open(path, 'rb') as file:
                                    content = file.read().decode('utf-8')
                                if '\x00' in content:
                                    content = ""
                                    binary = True
                        except UnicodeDecodeError:
                            content = ""
                            binary = True
                        except OSError:
                            content = ""
                            binary = True
                            cacheable = False
                        entry = {'name': relative, 'content': content, 'binary': binary}
                    if stat_key is not None and cacheable:
                        seen[path] = (stat_key, entry)
                    files.append(entry)
        files.sort(key=lambda item: item['name'].lower())
        self._workspace_cache = seen
        if files != getattr(self, "_workspace_entries", None):
            self._workspace_entries = files
            self._workspace_signature = getattr(self, "_workspace_signature", 0) + 1
            self._workspace_last_json = None
        signature = self._workspace_signature
        if known_signature == signature:
            return json.dumps({'signature': signature, 'files': None})
        if getattr(self, "_workspace_last_json", None) is None:
            self._workspace_last_json = json.dumps({'signature': signature, 'files': files})
        return self._workspace_last_json

    def SaveWorkspaceFile(self, file_name, content):
        with self._workspace_lock:
            target = workspace_target(file_name)
            parent = os.path.dirname(target)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(target, 'w', encoding='utf-8', newline='') as file:
                file.write(content)
            cache = getattr(self, "_workspace_cache", None)
            if cache is not None:
                cache.pop(target, None)

    def SaveAllScripts(self, files_list):
        os.makedirs(scripts_path, exist_ok=True)
        for file in files_list:
            file_name = str(file.get('fileName', '') or '')
            content = file.get('content', '')
            if not file_name:
                continue
            if file.get('root') == 'workspace':
                self.SaveWorkspaceFile(file_name, content)
                continue
            if not file_name.lower().endswith(('.lua', '.luau', '.txt')):
                file_name += '.lua'
            file_path = script_target(file_name)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

    def SaveTabs(self, tabsData):
        os.makedirs(paths.appdatadir(), exist_ok=True)
        with open(save_path, 'w', encoding="utf-8") as file:
            file.write(tabsData)

    def LoadTabs(self):
        path = save_path
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding="utf-8") as file:
                    data_json = json.loads(file.read())
                if not isinstance(data_json, list):
                    return json.dumps({'tabs': [], 'count': 0})
                tabs = []
                for item in data_json:
                    if not isinstance(item, dict) or not isinstance(item.get('name'), str) or not isinstance(item.get('content'), str):
                        continue
                    tab = dict(item)
                    tab['saved'] = False
                    explicit_file = 'fileName' in tab
                    name = tab.get('fileName') if explicit_file else tab['name']
                    if not isinstance(name, str) or not name:
                        tab['fileName'] = None
                        tabs.append(tab)
                        continue
                    tab['fileName'] = name if explicit_file else None
                    try:
                        if tab.get('root') == 'workspace':
                            target = workspace_target(name)
                        else:
                            if not name.endswith(('.lua', '.luau', '.txt')):
                                name += '.lua'
                            target = script_target(name)
                        if not explicit_file and os.path.isfile(target):
                            tab['fileName'] = tab['name']
                        with open(target, 'r', encoding='utf-8') as source:
                            disk_content = source.read()
                        tab['saved'] = disk_content == tab['content'].replace('\r\n', '\n').replace('\r', '\n')
                    except (OSError, ValueError, UnicodeDecodeError):
                        pass
                    tabs.append(tab)
                return json.dumps({'tabs': tabs, 'count': len(tabs)})
            else:
                return json.dumps({'tabs': [], 'count': 0})
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            return json.dumps({'tabs': [], 'count': 0})

    def CreateScriptFile(self, file_name):
        file_path = script_target(file_name)
        if not os.path.basename(file_path).lower().endswith(('.lua', '.luau', '.txt')):
            raise ValueError("Use a .lua, .luau or .txt filename")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        content = '' if file_path.lower().endswith('.txt') else 'print("BetterIncognito-V3 On Top!")'
        with open(file_path, 'x', encoding='utf-8') as file:
            file.write(content)
        return content

    def CreateWorkspaceFile(self, file_name):
        with self._workspace_lock:
            target = workspace_target(file_name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            content = 'print("BetterIncognito-V3 On Top!")' if file_name.endswith(('.lua', '.luau')) else ''
            with open(target, 'x', encoding='utf-8') as file:
                file.write(content)
            return content

    def SaveTabFile(self, file_name, content, root, mode='create'):
        if mode not in ('create', 'update', 'overwrite', 'unique'):
            raise ValueError("Invalid save mode")
        name = str(file_name or "").replace("\\", "/").strip()
        if root == 'scripts':
            if not name.endswith(('.lua', '.luau', '.txt')):
                name += '.lua'
            target_for = script_target
        elif root == 'workspace':
            target_for = workspace_target
        else:
            raise ValueError("Invalid file root")
        if not name or name == '.lua':
            raise ValueError("Invalid filename")
        with self._workspace_lock:
            target = target_for(name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            if mode == 'unique':
                stem, extension = os.path.splitext(name)
                stem = re.sub(r' \(\d+\)$', '', stem)
                counter = 1
                while True:
                    candidate = f"{stem} ({counter}){extension}"
                    try:
                        with open(target_for(candidate), 'x', encoding='utf-8', newline='') as file:
                            file.write(content)
                        name = candidate
                        break
                    except FileExistsError:
                        counter += 1
            else:
                try:
                    with open(target, 'x' if mode == 'create' else 'w', encoding='utf-8', newline='') as file:
                        file.write(content)
                except FileExistsError:
                    return json.dumps({'status': 'conflict', 'name': name})
            cache = getattr(self, "_workspace_cache", None)
            if cache is not None:
                cache.pop(target_for(name), None)
        return json.dumps({'status': 'saved', 'name': name})

    def SaveScriptFile(self, file_name, content):
        file_path = script_target(file_name)
        if not os.path.basename(file_path).lower().endswith(('.lua', '.luau', '.txt')):
            file_path = script_target(file_name + '.lua')
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content)

    @staticmethod
    def _validate_theme(colors):
        if not isinstance(colors, dict) or len(colors) > 80:
            raise ValueError("Invalid theme")
        for key, value in colors.items():
            if (not isinstance(key, str) or not re.fullmatch(r"[a-z][a-zA-Z]{0,39}", key)
                    or not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value)):
                raise ValueError("Invalid theme color")
        return colors

    @classmethod
    def _theme_entry(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Expected a theme object")
        # The original theme.json was just a map of color overrides.
        if "colors" not in data:
            data = {"name": "My theme", "colors": data}
        name = data.get("name")
        if (not isinstance(name, str) or not name.strip() or len(name) > 40
                or not name.isprintable() or data.get("version", 1) != 1):
            raise ValueError("Invalid theme name or version")
        dim = data.get("dim", 70)
        if type(dim) is not int or not 0 <= dim <= 100:
            raise ValueError("Invalid dimming level")
        image = data.get("image", "")
        if not isinstance(image, str) or len(image) > 4194304:
            raise ValueError("Invalid image size")
        if image:
            header, _, encoded = image.partition(",")
            signatures = {
                "data:image/jpeg;base64": b"\xff\xd8\xff",
                "data:image/png;base64": b"\x89PNG\r\n\x1a\n",
                "data:image/webp;base64": b"RIFF",
            }
            if header not in signatures:
                raise ValueError("Unsupported image type")
            raw = base64.b64decode(encoded, validate=True)
            if not raw.startswith(signatures[header]) or (raw.startswith(b"RIFF") and raw[8:12] != b"WEBP"):
                raise ValueError("Invalid image")
        return {"version": 1, "name": name.strip(), "colors": cls._validate_theme(data["colors"]),
                "image": image, "dim": dim}

    @staticmethod
    def _write_theme_json(path, data):
        folder = os.path.dirname(path)
        os.makedirs(folder, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8", delete=False) as file:
                temporary = file.name
                json.dump(data, file)
            os.replace(temporary, path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)

    def _library_path(self, name):
        if not isinstance(name, str) or not 1 <= len(name) <= 40 or not name.isprintable():
            raise ValueError("Invalid theme name")
        # Names never become path components, even when imported from a file.
        key = name.casefold().encode("utf-8")
        return os.path.join(self._theme_dir, hashlib.sha256(key).hexdigest() + ".json")

    def GetTheme(self, name=None):
        with self._theme_lock:
            if name is not None:
                with open(self._library_path(name), encoding="utf-8") as file:
                    return self._theme_entry(json.load(file))
            names = []
            if os.path.isdir(self._theme_dir):
                for filename in os.listdir(self._theme_dir):
                    if not re.fullmatch(r"[0-9a-f]{64}\.json", filename):
                        continue
                    try:
                        with open(os.path.join(self._theme_dir, filename), encoding="utf-8") as file:
                            entry = self._theme_entry(json.load(file))
                        if os.path.basename(self._library_path(entry["name"])) == filename:
                            names.append(entry["name"])
                    except (OSError, ValueError):
                        continue
            return {"active": self._theme, "names": sorted(names, key=str.casefold)}

    def SaveTheme(self, data, save_copy=False, replace=False):
        entry = self._theme_entry(data)
        with self._theme_lock:
            if save_copy:
                target = self._library_path(entry["name"])
                if os.path.exists(target) and not replace:
                    return "exists"
                self._write_theme_json(target, entry)
            else:
                self._write_theme_json(self._theme_path, entry)
                self._theme = entry
        if not save_copy:
            self._sync_rconsole_theme()
        return "saved"

    def DeleteTheme(self, name):
        with self._theme_lock:
            os.unlink(self._library_path(name))

    def ExportTheme(self, data):
        entry = self._theme_entry(data)
        filename = re.sub(r"[^a-zA-Z0-9 _-]", "", entry["name"]).strip() or "Theme"
        paths = self._attached_window.create_file_dialog(
            webview.FileDialog.SAVE, save_filename=filename + ".json", file_types=("Theme (*.json)",))
        if not paths:
            return "cancel"
        path = paths if isinstance(paths, str) else paths[0]
        if not path.lower().endswith(".json"):
            path += ".json"
        try:
            with open(path, "x", encoding="utf-8") as file:
                json.dump(entry, file, indent=2)
        except FileExistsError:
            return "exists"
        return "saved"

    def _read_settings(self):
        try:
            with open(self._settings_path, encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _console_preference(self):
        with self._settings_lock:
            value = self._read_settings().get("showConsole", False)
        return value if isinstance(value, bool) else False

    def _save_console_preference(self, visible):
        with self._settings_lock:
            data = self._read_settings()
            data["showConsole"] = bool(visible)
            folder = os.path.dirname(self._settings_path)
            os.makedirs(folder, exist_ok=True)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8", delete=False) as file:
                    temporary = file.name
                    json.dump(data, file, indent=2)
                os.replace(temporary, self._settings_path)
            finally:
                if temporary and os.path.exists(temporary):
                    try:
                        os.unlink(temporary)
                    except OSError:
                        pass

    def _live_rconsole_window(self):
        with self._rconsole_window_lock:
            window = self._rconsole_window
        if window is None:
            return None
        try:
            windows = getattr(webview, "windows", None)
            if isinstance(windows, list) and window not in windows:
                with self._rconsole_window_lock:
                    if self._rconsole_window is window:
                        self._rconsole_window = None
                with self._rconsole_lock:
                    self._rconsole_ready = False
                return None
        except Exception:
            pass
        return window

    def _create_rconsole_window(self):
        with self._rconsole_window_lock:
            if self._closing:
                return None
            if self._rconsole_window is not None:
                return self._rconsole_window
            with self._rconsole_lock:
                title = self._rconsole_title
            window = webview.create_window(
                title,
                url=rconsole_ui_path,
                height=400, width=700,
                background_color='#242424',
                on_top=False, frameless=True,
                easy_drag=False, zoomable=False,
                js_api=self
            )
            if window is None:
                return None
            self._rconsole_window = window
            with self._rconsole_lock:
                self._rconsole_ready = False
            window.events.loaded += self.rconsoleLoaded
            window.events.maximized += self.rconsoleWindowMaximized
            window.events.restored += self.rconsoleWindowRestored
            window.events.closed += self.rconsoleWindowClosed
            return window

    def _show_rconsole_window(self):
        window = self._live_rconsole_window()
        if window is not None:
            try:
                window.show()
                return window
            except Exception:
                with self._rconsole_window_lock:
                    if self._rconsole_window is window:
                        self._rconsole_window = None
                with self._rconsole_lock:
                    self._rconsole_ready = False
        try:
            return self._create_rconsole_window()
        except Exception:
            return None

    def _hide_rconsole_window(self):
        window = self._live_rconsole_window()
        if window is not None:
            try:
                window.hide()
            except Exception:
                pass

    def _destroy_rconsole_window(self):
        self.RConsoleInputCancel()
        with self._rconsole_window_lock:
            window = self._rconsole_window
            self._rconsole_window = None
        with self._rconsole_lock:
            self._rconsole_ready = False
            if self._rconsole_timer is not None:
                self._rconsole_timer.cancel()
                self._rconsole_timer = None
            self._rconsole_messages.clear()
            self._rconsole_visible = False
        if window is not None:
            try:
                window.destroy()
            except Exception:
                pass

    def _sync_main_console_state(self):
        window = self._attached_window
        with self._console_lock:
            visible = self._console_visible
            ready = self._console_ready
        if window is None or not ready:
            return
        try:
            window.evaluate_js(f"setConsoleVisible({'true' if visible else 'false'}, false);")
        except Exception:
            pass

    def _sync_rconsole_theme(self):
        window = self._live_rconsole_window()
        with self._rconsole_lock:
            ready = self._rconsole_ready
            colors = self._theme.get("colors", {}) if isinstance(self._theme, dict) else {}
        if window is None or not ready:
            return
        try:
            window.evaluate_js(f"rconsoleApplyTheme({json.dumps(colors)});")
        except Exception:
            pass

    def _set_console_visible(self, visible):
        visible = bool(visible)
        with self._console_lock:
            changed = self._console_visible != visible
            self._console_visible = visible
        if changed:
            try:
                self._save_console_preference(visible)
            except OSError:
                pass
            self._sync_main_console_state()
        if not visible:
            self.ConsoleInputCancel()
        return visible

    def SetConsoleVisible(self, visible):
        return self._set_console_visible(visible)

    def ConsoleWindow(self):
        with self._console_lock:
            visible = not self._console_visible
        return self._set_console_visible(visible)

    def RConsoleHide(self):
        self.RConsoleInputCancel()
        with self._rconsole_lock:
            self._rconsole_visible = False
        self._hide_rconsole_window()
        return False

    def RConsoleCreate(self):
        with self._rconsole_lock:
            if self._closing:
                return False
            self._rconsole_visible = True
        return self._show_rconsole_window() is not None

    def RConsoleDestroy(self):
        with self._rconsole_lock:
            closing = self._closing
        if not closing:
            self._destroy_rconsole_window()
        else:
            with self._rconsole_lock:
                self._rconsole_messages.clear()
                self._rconsole_visible = False
        return False

    def RConsoleShow(self):
        return self.RConsoleCreate()

    def RConsoleHidden(self):
        with self._rconsole_lock:
            visible = self._rconsole_visible
        return not visible or self._live_rconsole_window() is None

    def RConsoleMinimize(self):
        window = self._live_rconsole_window()
        if window is not None:
            try:
                window.minimize()
            except Exception:
                pass

    def RConsoleToggleMaximize(self):
        window = self._live_rconsole_window()
        if window is None:
            return False
        maximized = self._toggleMaximize(window)
        self._syncMaximized(window, maximized)
        return maximized

    def RConsolePrint(self, text, kind="output"):
        if not self.RConsoleCreate():
            return
        type_name = {
            "output": "Enum.MessageType.MessageOutput",
            "info": "Enum.MessageType.MessageInfo",
            "warning": "Enum.MessageType.MessageWarning",
            "error": "Enum.MessageType.MessageError",
        }.get(str(kind).lower(), "Enum.MessageType.MessageOutput")
        with self._rconsole_lock:
            if self._closing:
                return
            self._rconsole_messages.append([str(text), type_name])
            self._scheduleRConsole()

    def ConsoleLogs(self, entries):
        if not isinstance(entries, list):
            return
        type_names = {
            "output": "Enum.MessageType.MessageOutput",
            "info": "Enum.MessageType.MessageInfo",
            "warning": "Enum.MessageType.MessageWarning",
            "error": "Enum.MessageType.MessageError",
        }
        with self._console_lock:
            if self._closing:
                return
            added = False
            for entry in entries[:400]:
                if not isinstance(entry, dict):
                    continue
                kind = str(entry.get("kind", "output")).lower()
                type_name = type_names.get(kind, "Enum.MessageType.MessageOutput")
                self._console_messages.append([str(entry.get("text", "")), type_name])
                added = True
            if added:
                self._scheduleConsole()

    def RConsoleSetTitle(self, title):
        title_text = str(title)
        with self._rconsole_lock:
            self._rconsole_title = title_text
            ready = self._rconsole_ready
        window = self._live_rconsole_window()
        if window is None:
            return
        try:
            window.set_title(title_text)
        except Exception:
            pass
        if ready:
            try:
                window.evaluate_js(f"rconsoleSetTitle({json.dumps(title_text)});")
            except Exception:
                pass

    def ConsoleInputStart(self):
        with self._console_lock:
            if self._closing:
                raise RuntimeError("consoleinput: console is closing")
            if self._console_input is not None:
                if not self._console_input["ready"]:
                    raise RuntimeError("consoleinput: another input request is pending")
                self._console_input = None
            self._console_input_counter += 1
            request_id = str(self._console_input_counter)
            self._console_input = {"id": request_id, "ready": False}
        try:
            self._set_console_visible(True)
            available = self._attached_window is not None
        except Exception:
            with self._console_lock:
                self._console_input = None
            raise
        if not available:
            with self._console_lock:
                self._console_input = None
            raise RuntimeError("console input unavailable")
        return request_id

    def ConsoleInputPending(self):
        with self._console_lock:
            request = self._console_input
            if request is not None and not request["ready"]:
                return request["id"]
        return None

    def ConsoleInputSubmit(self, request_id, text):
        if not isinstance(text, str):
            return False
        with self._console_lock:
            request = self._console_input
            if request is None or request["id"] != request_id or request["ready"]:
                return False
            request.update(ready=True, text=text)
        return True

    def ConsoleInputCancel(self):
        with self._console_lock:
            request = self._console_input
            if request is not None and not request["ready"]:
                request.update(ready=True, error="console closed")

    def ConsoleInputPoll(self, request_id):
        with self._console_lock:
            request = self._console_input
            if request is None or request["id"] != request_id:
                return {"ready": True, "error": "input request no longer exists"}
            result = dict(request)
            if request["ready"]:
                self._console_input = None
            return result

    def RConsoleInputStart(self):
        with self._rconsole_lock:
            if self._closing:
                raise RuntimeError("rconsoleinput: RConsole is closing")
            if self._rconsole_input is not None:
                if not self._rconsole_input["ready"]:
                    raise RuntimeError("rconsoleinput: another input request is pending")
                self._rconsole_input = None
            self._rconsole_input_counter += 1
            request_id = str(self._rconsole_input_counter)
            self._rconsole_input = {"id": request_id, "ready": False}
        try:
            available = self.RConsoleCreate()
        except Exception:
            with self._rconsole_lock:
                self._rconsole_input = None
            raise
        if not available:
            with self._rconsole_lock:
                self._rconsole_input = None
            raise RuntimeError("rconsoleinput: RConsole window unavailable")
        return request_id

    def RConsoleInputPending(self):
        with self._rconsole_lock:
            request = self._rconsole_input
            if request is not None and not request["ready"]:
                return request["id"]
        return None

    def RConsoleInputSubmit(self, request_id, text):
        if not isinstance(text, str):
            return False
        with self._rconsole_lock:
            request = self._rconsole_input
            if request is None or request["id"] != request_id or request["ready"]:
                return False
            request.update(ready=True, text=text)
        return True

    def RConsoleInputCancel(self, request_id=None):
        with self._rconsole_lock:
            request = self._rconsole_input
            if request is not None and not request["ready"]:
                if request_id is not None and request["id"] != request_id:
                    return
                request.update(ready=True, error="RConsole closed")

    def RConsoleInputPoll(self, request_id):
        with self._rconsole_lock:
            request = self._rconsole_input
            if request is None or request["id"] != request_id:
                return {"ready": True, "error": "input request no longer exists"}
            result = dict(request)
            if request["ready"]:
                self._rconsole_input = None
            return result

    def ConsoleClear(self):
        with self._console_lock:
            self._console_messages.clear()
            ready = self._console_ready
        window = self._attached_window
        if window is not None and ready:
            try:
                window.evaluate_js("consoleClearOutput();")
            except Exception:
                pass

    def RConsoleClear(self):
        with self._rconsole_lock:
            self._rconsole_messages.clear()
            ready = self._rconsole_ready
        window = self._live_rconsole_window()
        if window is not None and ready:
            try:
                window.evaluate_js("rconsoleClearOutput();")
            except Exception:
                pass

    def messageHandler(self, data):
        if self._attached_window is None:
            return
        with self._console_lock:
            if self._closing:
                return
            self._console_messages.append(list(data["args"]))
            self._scheduleConsole()

    def rconsoleLoaded(self, window=None):
        target = window if window is not None else self._live_rconsole_window()
        if target is None:
            return
        windows = getattr(webview, "windows", None)
        if isinstance(windows, list) and target not in windows:
            return
        with self._rconsole_window_lock:
            if self._rconsole_window is None:
                self._rconsole_window = target
            elif self._rconsole_window is not target:
                return
        with self._rconsole_lock:
            if self._closing:
                return
            self._rconsole_ready = True
            visible = self._rconsole_visible
            title = self._rconsole_title
            colors = self._theme.get("colors", {}) if isinstance(self._theme, dict) else {}
            self._scheduleRConsole()
        try:
            target.evaluate_js(f"rconsoleApplyTheme({json.dumps(colors)});")
        except Exception:
            pass
        try:
            target.evaluate_js(f"rconsoleSetTitle({json.dumps(title)});")
        except Exception:
            pass
        if not visible:
            try:
                target.hide()
            except Exception:
                pass

    def rconsoleWindowClosed(self, window=None):
        with self._rconsole_window_lock:
            if window is not None and self._rconsole_window is not window:
                return
            self._rconsole_window = None
        self.RConsoleInputCancel()
        with self._rconsole_lock:
            self._rconsole_ready = False
            if self._rconsole_timer is not None:
                self._rconsole_timer.cancel()
                self._rconsole_timer = None
            self._rconsole_visible = False
            if not self._closing:
                self._rconsole_messages.clear()

    def _scheduleConsole(self):
        if self._closing or not self._console_ready or self._console_timer is not None or not self._console_messages:
            return
        self._console_timer = threading.Timer(0.032, self._flushConsole)
        self._console_timer.daemon = True
        self._console_timer.start()

    def _flushConsole(self):
        with self._console_lock:
            if self._closing:
                self._console_timer = None
                return
            batch = [self._console_messages.popleft() for _ in range(min(256, len(self._console_messages)))]
            ready = self._console_ready
        window = self._attached_window if ready else None
        sent = False
        if window is not None and batch:
            try:
                window.evaluate_js(f'consolePrintMessages({json.dumps(batch)})')
                sent = True
            except Exception:
                sent = False
        if not sent and batch:
            with self._console_lock:
                for entry in reversed(batch):
                    self._console_messages.appendleft(entry)
        with self._console_lock:
            self._console_timer = None
            self._scheduleConsole()

    def _scheduleRConsole(self):
        if self._closing or not self._rconsole_ready or self._rconsole_timer is not None or not self._rconsole_messages:
            return
        self._rconsole_timer = threading.Timer(0.032, self._flushRConsole)
        self._rconsole_timer.daemon = True
        self._rconsole_timer.start()

    def _flushRConsole(self):
        with self._rconsole_lock:
            if self._closing:
                self._rconsole_timer = None
                return
            batch = [self._rconsole_messages.popleft() for _ in range(min(256, len(self._rconsole_messages)))]
            ready = self._rconsole_ready
        window = self._live_rconsole_window() if ready else None
        sent = False
        if window is not None and batch:
            try:
                window.evaluate_js(f'rconsolePrintMessages({json.dumps(batch)})')
                sent = True
            except Exception:
                sent = False
        if not sent and batch:
            with self._rconsole_lock:
                for entry in reversed(batch):
                    self._rconsole_messages.appendleft(entry)
        with self._rconsole_lock:
            self._rconsole_timer = None
            self._scheduleRConsole()

    def stopConsole(self):
        self.ConsoleInputCancel()
        self.RConsoleInputCancel()
        with self._rconsole_window_lock:
            window = self._rconsole_window
            self._rconsole_window = None
        with self._console_lock:
            self._closing = True
            self._console_ready = False
            if self._console_timer is not None:
                self._console_timer.cancel()
                self._console_timer = None
            self._console_messages.clear()
        with self._rconsole_lock:
            self._rconsole_ready = False
            if self._rconsole_timer is not None:
                self._rconsole_timer.cancel()
                self._rconsole_timer = None
            self._rconsole_messages.clear()
            self._rconsole_visible = False
        if window is not None:
            try:
                window.destroy()
            except Exception:
                pass

    def Notify(self, kind, message):
        if self._attached_window is not None:
            payload = json.dumps(str(kind or "info"))
            text = json.dumps(str(message or ""))
            self._attached_window.evaluate_js(f"notify({payload}, {text});")

    def startResize(self, corner):
        edges = {'left': 1, 'right': 2, 'top': 3, 'top-left': 4,
                 'top-right': 5, 'bottom': 6, 'bottom-left': 7, 'bottom-right': 8}
        if corner not in edges:
            raise ValueError("Invalid resize edge")
        self._nativeWindowAction(0x0112, 0xF000 + edges[corner])

    def startDrag(self):
        self._nativeWindowAction(0x00A1, 2, cursor_position=True)

    def _nativeWindowAction(self, message, command, cursor_position=False):
        window = self._attached_window
        if window is None or window.native is None:
            return
        from System import Action

        def begin_action():
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
            user32.GetAsyncKeyState.restype = ctypes.c_short
            if not user32.GetAsyncKeyState(0x01) & 0x8000:
                return
            user32.ReleaseCapture.argtypes = []
            user32.ReleaseCapture.restype = ctypes.c_int
            user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
            user32.PostMessageW.restype = ctypes.c_int
            position = 0
            if cursor_position:
                user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
                user32.GetCursorPos.restype = ctypes.c_int
                point = wintypes.POINT()
                if not user32.GetCursorPos(ctypes.byref(point)):
                    raise ctypes.WinError(ctypes.get_last_error())
                position = (point.x & 0xFFFF) | ((point.y & 0xFFFF) << 16)
            user32.ReleaseCapture()
            hwnd = window.native.Handle.ToInt64()
            if not user32.PostMessageW(hwnd, message, command, position):
                raise ctypes.WinError(ctypes.get_last_error())

        window.native.Invoke(Action(begin_action))

    def topMost(self, arg: str):
        hwnd = ctypes.windll.user32.FindWindowW(None, "BetterIncognito V3")
        if not hwnd:
            return
        insert_after = -1 if arg == 'enable' else -2
        ctypes.windll.user32.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
        ctypes.windll.user32.SetWindowPos(ctypes.c_void_p(hwnd), ctypes.c_void_p(insert_after), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)


class BetterIncognitoInterface:
    main_window = None
    interface_api: BetterIncognitoInterfaceAPI = None
    instance = None

    def __init__(self):
        self.interface_api = BetterIncognitoInterfaceAPI()
        BetterIncognitoInterface.instance = self
        self.main_window = webview.create_window(
            'BetterIncognito V3',
            url=main_ui_path,
            height=525, width=980,
            background_color='#242424',
            on_top=False, frameless=True,
            easy_drag=False, zoomable=False,
            js_api=self.interface_api, resizable=True,
            min_size=(self.interface_api.MaxWidth, self.interface_api.MaxHeight)
        )
        self.interface_api._attached_window = self.main_window
        self.main_window.events.loaded += self.interface_api.mainLoaded
        self.main_window.events.closed += self.interface_api.stopConsole
        self.main_window.events.closed += self.interface_api.stopFileWatcher
        self.main_window.events.maximized += self.interface_api.mainWindowMaximized
        self.main_window.events.restored += self.interface_api.mainWindowRestored

        EventManager.subscribe('error_message', lambda data: self.interface_api.messageHandler(data))
        EventManager.subscribe("notification", lambda data: self.interface_api.Notify(data.get("type", "info"), data.get("message", "")))

    def start(self):
        set_app_id = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = [ctypes.c_wchar_p]
        set_app_id.restype = ctypes.c_long
        result = set_app_id("BetterIncognito.V3")
        if result < 0:
            raise OSError(f"Couldn't set the taskbar application ID: HRESULT {result & 0xffffffff:#010x}")
        webview.start(debug=False, icon=os.path.join(basedir, "src", "ui", "assets", "icon.ico"))
