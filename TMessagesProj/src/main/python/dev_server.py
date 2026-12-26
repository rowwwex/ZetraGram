"""TCP/JSON development server on 127.0.0.1:42690 — exteraless plugin SDK.

Protocol (PLUGINS-API.md §8.2): line-delimited UTF-8 JSON objects; ``"@"``
is the command name, ``"#"`` the client request id echoed back in the
response. Every response carries ``{"#": id, "ok": true|false}`` plus either
a result payload or an ``"error"`` string. Malformed lines get an error
response and the connection stays open.

Started once from extera_utils.plugin_loader.start_dev_server() (the engine
calls it in developer mode). Bind failures (port busy) disable the server
quietly — the plugin engine must keep working without it.
"""

import base64
import binascii
import json
import os
import secrets
import socketserver
import threading

HOST = "127.0.0.1"
PORT = 42690
MAX_REQUEST_BYTES = 12 * 1024 * 1024
MAX_PLUGIN_BYTES = 10 * 1024 * 1024
MAX_CLIENTS = 8

_server = None
_failed = False
_start_lock = threading.Lock()

_debugger = {"listening": False, "host": None, "port": None, "platform": None}

# Токен сессии хранится только во внутреннем каталоге приложения.
# Не выводить его в системный лог: логи могут попасть в bug report.
_token = None
TOKEN_FILE = ".devserver_token"
_FREE_COMMANDS = frozenset({"ping"})


def _ensure_token() -> str:
    global _token
    if _token is None:
        _token = secrets.token_hex(16)
    return _token


def _publish_token(token: str) -> None:
    try:
        import file_utils
        path = os.path.join(file_utils.get_plugins_dir(), TOKEN_FILE)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(token)
        _log("development session token stored in app-private storage")
    except Exception as e:
        _log(f"cannot write development session token: {type(e).__name__}")


def _log(message):
    try:
        from android_utils import log
        log(f"[dev_server] {message}")
    except Exception:
        import sys
        print(f"[exteraless:dev_server] {message}", file=sys.stderr)


def _controller():
    from java import jclass
    return jclass("app.exteraless.plugins.PluginsController").getInstance()


def _incoming_plugins_dir() -> str:
    import file_utils
    base = file_utils.get_files_dir()
    if not base:
        raise RuntimeError("cannot resolve the app files directory")
    path = os.path.join(base, "incoming", "plugins")
    os.makedirs(path, exist_ok=True)
    return path


# Commands

def _cmd_ping(request):
    return {"pong": True}


def _plugin_json(p):
    return {
        "id": str(p.id) if p.id is not None else None,
        "name": str(p.name) if p.name is not None else None,
        "version": str(p.version) if p.version is not None else None,
        "author": str(p.author) if p.author is not None else None,
        "enabled": bool(p.enabled),
        "loaded": bool(p.loaded),
        "has_settings": bool(p.hasSettings),
        "error": str(p.loadError) if p.loadError is not None else None,
    }


def _cmd_get_plugins(request):
    controller = _controller()
    return {"plugins": [_plugin_json(p) for p in list(controller.getPluginsSnapshot())]}


def _require_plugin_id(request) -> str:
    plugin_id = request.get("plugin_id")
    if not plugin_id:
        raise ValueError("missing plugin_id")
    return str(plugin_id)


def _cmd_set_enabled(request, enabled: bool):
    plugin_id = _require_plugin_id(request)
    if not _controller().setPluginEnabled(plugin_id, enabled):
        return {"ok": False, "error": f"unknown plugin {plugin_id!r}"}
    return {}


def _cmd_reload_plugin(request):
    plugin_id = _require_plugin_id(request)
    controller = _controller()
    if controller.getPlugin(plugin_id) is None:
        return {"ok": False, "error": f"unknown plugin {plugin_id!r}"}
    controller.reloadPlugin(plugin_id)
    plugin = controller.getPlugin(plugin_id)
    error = plugin.loadError if plugin is not None else None
    if error:
        return {"ok": False, "error": str(error)}
    return {}


def _cmd_write_plugin(request):
    plugin_id = _require_plugin_id(request)
    content = request.get("content")
    if not isinstance(content, str):
        raise ValueError("missing content (base64-encoded plugin source)")
    if len(content) > ((MAX_PLUGIN_BYTES + 2) // 3) * 4:
        raise ValueError("plugin source exceeds the size limit")
    try:
        data = base64.b64decode(content, validate=True)
    except (binascii.Error, ValueError) as e:
        raise ValueError("content is not valid base64") from e
    if len(data) > MAX_PLUGIN_BYTES:
        raise ValueError("plugin source exceeds the size limit")

    filename = request.get("filename") or (plugin_id + ".py")
    filename = os.path.basename(str(filename))
    if not filename.endswith((".py", ".elyx", ".eaf", ".plugin")):
        filename += ".py"
    target = os.path.join(_incoming_plugins_dir(), filename)
    with open(target, "wb") as handle:
        handle.write(data)

    # Штатный загрузчик: PluginsController.installPlugin (async, UI-thread
    # callback) — wait for it here; the dev-server handler thread is ours.
    from java import dynamic_proxy, jclass

    InstallCallback = jclass(
        "app.exteraless.plugins.PluginsController$InstallCallback")
    File = jclass("java.io.File")
    done = threading.Event()
    outcome = {}

    class _Callback(dynamic_proxy(InstallCallback)):
        def onResult(self, ok, error, plugin):
            outcome["ok"] = bool(ok)
            outcome["error"] = str(error) if error is not None else None
            done.set()

    _controller().installPlugin(File(target), _Callback())
    if not done.wait(120):
        return {"ok": False, "error": "install timed out"}
    if not outcome.get("ok"):
        return {"ok": False, "error": outcome.get("error") or "install failed"}
    return {}


def _cmd_remove_plugin(request):
    plugin_id = _require_plugin_id(request)
    # Python-side cleanup first (unload + pip refcounts); the controller call
    # afterwards removes the file, prefs and registry entry.
    try:
        from extera_utils import plugin_loader
        plugin_loader.uninstall_plugin(plugin_id)
    except Exception as e:
        _log(f"python-side uninstall of {plugin_id!r} failed: {e}")
    if not _controller().uninstallPlugin(plugin_id):
        return {"ok": False, "error": f"unknown plugin {plugin_id!r}"}
    return {}


def _cmd_start_debugger(request):
    host = str(request.get("host") or "127.0.0.1")
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise ValueError("debugger must bind to loopback only")
    try:
        port = int(request.get("port") or 5678)
    except (TypeError, ValueError) as e:
        raise ValueError("invalid debugger port") from e
    if not 1024 <= port <= 65535:
        raise ValueError("debugger port must be between 1024 and 65535")
    platform = str(request.get("platform") or "vscode")
    if platform not in ("vscode", "pycharm", "other"):
        raise ValueError("unsupported debugger platform")
    if _debugger["listening"]:
        return {"ok": True, "debugger": dict(_debugger),
                "note": "debugger already listening"}
    try:
        import debugpy
    except ImportError:
        return {"ok": False, "error": "debugpy is not available"}
    try:
        debugpy.listen((host, port))
    except Exception as e:
        return {"ok": False, "error": f"debugpy.listen failed: {e}"}
    _debugger.update({"listening": True, "host": host, "port": port,
                      "platform": platform})
    _log(f"debugpy listening on {host}:{port} ({platform})")
    return {"debugger": dict(_debugger)}


def _cmd_stop_debugger(request):
    try:
        import debugpy
    except ImportError:
        return {"ok": False, "error": "debugpy is not available"}
    stop = getattr(debugpy, "stop_listening", None)
    if stop is None:
        return {"ok": False,
                "error": "stop_debugger is unsupported by the installed debugpy "
                         "(no stop_listening API); restart the app to release the port"}
    try:
        stop()
    except Exception as e:
        return {"ok": False, "error": f"debugpy stop failed: {e}"}
    _debugger.update({"listening": False, "host": None, "port": None,
                      "platform": None})
    return {}


def _cmd_elyx(request):
    """elyx_* commands delegate to elyx_runtime (owned by another agent)."""
    try:
        import elyx_runtime
    except ImportError:
        return {"ok": False, "error": "Elyx runtime unavailable"}
    handler = getattr(elyx_runtime, "handle_dev_command", None)
    if handler is None:
        return {"ok": False,
                "error": "Elyx runtime has no handle_dev_command entry point"}
    result = handler(request)
    return dict(result) if isinstance(result, dict) else {}


_COMMANDS = {
    "ping": _cmd_ping,
    "get_plugins": _cmd_get_plugins,
    "enable_plugin": lambda request: _cmd_set_enabled(request, True),
    "disable_plugin": lambda request: _cmd_set_enabled(request, False),
    "reload_plugin": _cmd_reload_plugin,
    "write_plugin": _cmd_write_plugin,
    "remove_plugin": _cmd_remove_plugin,
    "start_debugger": _cmd_start_debugger,
    "stop_debugger": _cmd_stop_debugger,
}


def dispatch(request: dict) -> dict:
    """Execute one request object; always returns a response dict."""
    request_id = request.get("#")
    command = request.get("@")
    response = {"#": request_id, "ok": True}
    if not isinstance(command, str) or not command:
        return {**response, "ok": False, "error": "missing \"@\" command"}
    if command not in _FREE_COMMANDS:
        supplied = request.get("token")
        expected = _ensure_token()
        if not isinstance(supplied, str) \
                or not secrets.compare_digest(supplied, expected):
            return {**response, "ok": False, "error": "bad or missing token"}
    try:
        if command.startswith("elyx_") or command == "get_elyx_plugins":
            payload = _cmd_elyx(request)
        else:
            handler = _COMMANDS.get(command)
            if handler is None:
                return {**response, "ok": False,
                        "error": f"unknown command {command!r}"}
            payload = handler(request)
        # A payload may override "ok" to False (command-level failure).
        response.update(payload or {})
    except Exception as e:
        return {"#": request_id, "ok": False,
                "error": f"{type(e).__name__}: {e}"}
    return response


# Server plumbing

class _Handler(socketserver.StreamRequestHandler):
    def setup(self):
        self.request.settimeout(10)
        super().setup()

    def handle(self):
        while True:
            try:
                line = self.rfile.readline(MAX_REQUEST_BYTES + 1)
            except Exception:
                return
            if not line:
                return  # client went away
            if len(line) > MAX_REQUEST_BYTES:
                self._respond({"#": None, "ok": False,
                               "error": "request exceeds the size limit"})
                return
            line = line.strip()
            if not line:
                continue
            try:
                request = json.loads(line.decode("utf-8"))
                if not isinstance(request, dict):
                    raise ValueError("request must be a JSON object")
            except Exception as e:
                self._respond({"#": None, "ok": False,
                               "error": f"malformed request: {e}"})
                continue
            self._respond(dispatch(request))

    def _respond(self, obj: dict):
        try:
            self.wfile.write(json.dumps(obj, ensure_ascii=False).encode("utf-8") + b"\n")
            self.wfile.flush()
        except Exception:
            raise ConnectionAbortedError("client disconnected")


class _Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    block_on_close = False
    allow_reuse_address = True
    request_queue_size = MAX_CLIENTS

    def __init__(self, server_address, RequestHandlerClass):
        self._client_slots = threading.BoundedSemaphore(MAX_CLIENTS)
        super().__init__(server_address, RequestHandlerClass)

    def process_request(self, request, client_address):
        if not self._client_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self._client_slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._client_slots.release()


def start() -> bool:
    """Start the dev server once; False when unavailable (bind failure)."""
    global _server, _failed
    with _start_lock:
        if _server is not None:
            return True
        if _failed:
            return False
        try:
            server = _Server((HOST, PORT), _Handler)
        except Exception as e:
            _failed = True
            _log(f"cannot bind {HOST}:{PORT} — dev server disabled: {e}")
            return False
        thread = threading.Thread(target=server.serve_forever,
                                  name="extera-dev-server", daemon=True)
        thread.start()
        _server = server
        _publish_token(_ensure_token())
        _log(f"listening on {HOST}:{PORT}")
        return True


def stop() -> None:
    global _server
    with _start_lock:
        server, _server = _server, None
    if server is not None:
        try:
            server.shutdown()
            server.server_close()
        except Exception:
            pass
