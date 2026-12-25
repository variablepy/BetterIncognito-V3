import os
import sys
import json
import ctypes
from ctypes import wintypes
import threading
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

from src.sploit import sploit
from src.update import paths
from src.ui.mainHTML import content as html_ui
from src.ui.consoleHTML import content as console_ui
from src.ui.manager import EventManager
from src.ui.filewatcher import DirectoryWatcher

scripts_path = paths.scriptsdir()
workspace_path = paths.workspacedir()
save_path = os.path.join(paths.appdatadir(), "save.json")
bindir = os.path.join(basedir, "bin")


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
    name = str(file_name or "")
    if not name or os.path.basename(name) != name or ":" in name or name in (".", ".."):
        raise ValueError("Invalid script filename")
    path = os.path.join(scripts_path, name)
    root = os.path.realpath(scripts_path)
    target = os.path.realpath(path)
    if os.path.normcase(os.path.commonpath([root, target])) != os.path.normcase(root):
        raise ValueError("Invalid script filename")
    return path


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
    ConsoleWindowHidden = False

    def __init__(self):
        self._attached_window = None
        self._workspace_lock = threading.RLock()
        self._console_lock = threading.Lock()
        self._console_messages = deque()
        self._console_timer = None
        self._console_ready = False
        self._closing = False
        self._file_watch_lock = threading.Lock()
        self._file_watcher = None
        self._hub_lock = threading.Lock()
        self._hub_cache = {}
        self._hub_source_cache = {}
        self.engine = sploit()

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

    def InitInject(self):
        try:
            ok, detail = self.engine.inject(show=False)
        except Exception as problem:
            message = str(problem) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        if not ok:
            message = str(detail) or "Couldn't attach to Roblox. Restart Roblox and try again."
            return json.dumps({'success': False, 'message': message})
        runner = self.engine.runner
        if runner is None or not runner.holderaddr():
            return json.dumps({'success': False, 'message': "The listener isn't running. Click Attach and try again."})
        return json.dumps({'success': True, 'message': "Attached to Roblox."})

    def GetStatus(self):
        runner = self.engine.runner
        attached = bool(runner is not None and runner.running and runner.usable() and runner.holderaddr())
        pid = 0
        if runner is not None and getattr(runner, "mem", None) is not None:
            pid = getattr(runner.mem, "pid", 0) or 0
        return json.dumps({'attached': attached, 'pid': int(pid)})

    def FetchAppVersion(self):
        return "3"

    def FetchIDEData(self):
        path = os.path.join(bindir, 'api-docs.json')
        if not os.path.isfile(path):
            return "{}"
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()

    def MinimizeWindow(self):
        self._attached_window.minimize()

    def CloseWindow(self):
        self.stopConsole()
        self.stopFileWatcher()
        try:
            self.engine.stopbridge()
        except Exception:
            pass
        self._attached_window.destroy()
        if BetterIncognitoInterface.console_window is not None:
            BetterIncognitoInterface.console_window.destroy()

    def FetchStoredScripts(self):
        scripts = []
        if os.path.isdir(scripts_path):
            for directory in sorted(os.listdir(scripts_path)):
                if directory.endswith(('.lua', '.luau', '.txt')):
                    filePath = os.path.join(scripts_path, directory)
                    try:
                        with open(filePath, 'r', encoding='utf-8') as file:
                            scripts.append({'name': directory, 'content': file.read()})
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
            return target, os.path.basename(target)
        raise ValueError("Invalid file root")

    def _cleanNewRelativeName(self, new_name, root):
        text = str(new_name or "").replace("\\", "/").strip()
        if root == 'scripts':
            piece = validate_file_piece(text)
            if not piece.lower().endswith(('.lua', '.luau', '.txt')):
                piece += '.lua'
            return piece
        pieces = text.split("/")
        clean = []
        for piece in pieces:
            stripped = piece.strip()
            if stripped in ("", "."):
                continue
            clean.append(validate_file_piece(stripped))
        if not clean:
            raise ValueError("Invalid filename")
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
            if root == 'workspace':
                folder = relative.rsplit("/", 1)[0] + "/" if "/" in relative else ""
                return folder + candidate_name
            return candidate_name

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
            if not file_name.endswith(('.lua', '.luau', '.txt')):
                file_name += '.lua'
            file_path = os.path.join(scripts_path, file_name)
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
        if not file_name.endswith(('.lua', '.luau', '.txt')):
            raise ValueError("Use a .lua, .luau or .txt filename")
        os.makedirs(scripts_path, exist_ok=True)
        content = '' if file_name.endswith('.txt') else 'print("BetterIncognito-V3 On Top!")'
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
        if not file_name.endswith(('.lua', '.luau', '.txt')):
            file_name += '.lua'
        os.makedirs(scripts_path, exist_ok=True)
        file_path = os.path.join(scripts_path, file_name)
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(content)

    def ConsoleWindow(self):
        if getattr(BetterIncognitoInterface, 'console_window', None):
            if not self.ConsoleWindowHidden:
                BetterIncognitoInterface.console_window.hide()
                self.ConsoleWindowHidden = True
            else:
                BetterIncognitoInterface.console_window.show()
                self.ConsoleWindowHidden = False
        else:
            BetterIncognitoInterface.console_window = webview.create_window(
                'Console',
                html=console_ui,
                height=400, width=700,
                background_color='#242424',
                on_top=False, frameless=True,
                easy_drag=False, zoomable=False
            )
            BetterIncognitoInterface.console_window.events.loaded += self.consoleLoaded

    def messageHandler(self, data):
        if not getattr(BetterIncognitoInterface, 'console_window', None):
            return
        with self._console_lock:
            if self._closing:
                return
            self._console_messages.append(list(data["args"]))
            self._scheduleConsole()

    def consoleLoaded(self):
        with self._console_lock:
            self._console_ready = True
            self._scheduleConsole()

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
        try:
            window = BetterIncognitoInterface.console_window
            if window is not None and batch:
                window.evaluate_js(f'printMessages({json.dumps(batch)})')
        finally:
            with self._console_lock:
                self._console_timer = None
                self._scheduleConsole()

    def stopConsole(self):
        with self._console_lock:
            self._closing = True
            if self._console_timer is not None:
                self._console_timer.cancel()
                self._console_timer = None
            self._console_messages.clear()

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
    console_window = None
    interface_api: BetterIncognitoInterfaceAPI = None

    def __init__(self):
        self.interface_api = BetterIncognitoInterfaceAPI()
        self.main_window = webview.create_window(
            'BetterIncognito V3',
            html=html_ui,
            height=525, width=980,
            background_color='#242424',
            on_top=False, frameless=True,
            easy_drag=False, zoomable=False,
            js_api=self.interface_api, resizable=True,
            min_size=(self.interface_api.MaxWidth, self.interface_api.MaxHeight)
        )
        self.interface_api._attached_window = self.main_window
        self.main_window.events.closed += self.interface_api.stopConsole
        self.main_window.events.closed += self.interface_api.stopFileWatcher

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
