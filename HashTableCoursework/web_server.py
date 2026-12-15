"""Local web interface for the coursework. Run alongside hash_table.py."""

import argparse
import json
import sys
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import urlsplit
from uuid import uuid4

from hash_functions import additive_hash, polynomial_hash
from hash_table import HashTable


WEB = Path(__file__).resolve().parent / "web"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/assets/calculator.glb": ("assets/calculator.glb", "model/gltf-binary"),
    "/assets/calculator.webp": ("assets/calculator.webp", "image/webp"),
    "/assets/model-viewer.min.js": ("assets/model-viewer.min.js", "text/javascript"),
}
HASH_FUNCTIONS = {"additive": additive_hash, "polynomial": polynomial_hash}
MAX_INITIAL_CAPACITY = 4096


def field(data, name, limit):
    value = data.get(name)
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        label = "ключ" if name == "key" else "значение"
        raise ValueError(f"Введите {label} длиной от 1 до {limit} символов.")
    return value.strip()


def apply_operation(table, data, hash_func):
    action = data.get("action")
    key = field(data, "key", 48)
    if action == "put":
        value = field(data, "value", 96)
        exists = key in table
        table[key] = value
        message = f"Значение для «{key}» обновлено." if exists else f"Ключ «{key}» добавлен."
    elif action == "find":
        value = table.search(key)
        message = f"Найдено значение «{value}»." if value is not None else f"Ключ «{key}» отсутствует."
    elif action == "delete":
        exists = key in table
        table.delete(key)
        message = f"Ключ «{key}» удалён." if exists else f"Ключ «{key}» отсутствует."
    else:
        raise ValueError("Выберите добавление, поиск или удаление.")
    return key, hash_func(key), message


class TableChanged(ValueError):
    """The requested table does not exist or has been replaced in another tab."""


class TableState:
    def __init__(self):
        self.table = None
        self.settings = None
        self.table_id = None

    def snapshot(self):
        buckets = [] if self.table is None else self.table.get_view()
        size = len(self.table) if buckets else 0
        return dict(buckets=buckets, settings=self.settings, table_id=self.table_id,
                    size=size, alpha=size / len(buckets) if buckets else None)

    def check_id(self, data):
        if "table_id" in data and data["table_id"] != self.table_id:
            raise TableChanged("Таблицу уже изменили. Показано её текущее состояние.")

    def configure(self, data):
        name = data.get("hash_function")
        capacity = data.get("capacity")
        auto_resize = data.get("auto_resize")
        if not isinstance(name, str) or name not in HASH_FUNCTIONS:
            raise ValueError("Выберите аддитивную или полиномиальную хеш-функцию.")
        if type(capacity) is not int or not 1 <= capacity <= MAX_INITIAL_CAPACITY:
            raise ValueError(f"Начальная вместимость — целое число от 1 до {MAX_INITIAL_CAPACITY}.")
        if type(auto_resize) is not bool:
            raise ValueError("Укажите, включено ли авторехеширование.")
        settings = dict(hash_function=name, capacity=capacity, auto_resize=auto_resize)
        if settings != self.settings:
            self.check_id(data)
            self.table = HashTable(capacity=capacity, hash_func=HASH_FUNCTIONS[name],
                                   auto_resize=auto_resize)
            self.settings = settings
            self.table_id = uuid4().hex
        return self.snapshot()

    def operate(self, data):
        if self.table is None:
            raise TableChanged("Сначала задайте параметры и создайте таблицу.")
        self.check_id(data)
        hash_func = HASH_FUNCTIONS[self.settings["hash_function"]]
        key, hash_value, message = apply_operation(self.table, data, hash_func)
        state = self.snapshot()
        # JavaScript numbers would round a long polynomial hash before display.
        display_hash = hash_value if hash_value < 2**53 else str(hash_value)
        state.update(key=key, hash=display_hash, index=hash_value % len(state["buckets"]),
                     message=message)
        return state


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, content, mime):
        self.send_response(status)
        utf8 = mime.startswith("text/") or mime == "application/json"
        self.send_header("Content-Type", mime + ("; charset=utf-8" if utf8 else ""))
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def json_response(self, status, payload):
        self.respond(status, json.dumps(payload, ensure_ascii=True).encode(), "application/json")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/table":
            with self.server.table_lock:
                state = self.server.state.snapshot()
            return self.json_response(200, state)
        if path in ASSETS:
            name, mime = ASSETS[path]
            return self.respond(200, (WEB / name).read_bytes(), mime)
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in ("/api/table", "/api/operation"):
            return self.send_error(HTTPStatus.NOT_FOUND)
        if self.headers.get_content_type() != "application/json":
            return self.json_response(415, {"error": "Ожидается JSON."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("Некорректный размер запроса.")
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Ожидается объект JSON.")
            with self.server.table_lock:
                if path == "/api/table":
                    result = self.server.state.configure(data)
                else:
                    result = self.server.state.operate(data)
        except TableChanged as error:
            with self.server.table_lock:
                state = self.server.state.snapshot()
            return self.json_response(409, dict(error=str(error), state=state))
        except (ValueError, RecursionError) as error:
            return self.json_response(400, {"error": str(error)})
        self.json_response(200, result)


if __name__ == "__main__":
    packaged = getattr(sys, "frozen", False)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0 if packaged else 8000)
    parser.add_argument("--no-browser", action="store_true", help="Не открывать браузер при запуске EXE")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.state = TableState()
        server.table_lock = Lock()
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url, flush=True)
        if packaged:
            print("Оставьте это окно открытым. Для остановки нажмите Ctrl+C.", flush=True)
            if not args.no_browser:
                webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
