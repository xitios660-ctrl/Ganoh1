"""Launch the installed Ganoh with a private local database."""
import ctypes
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ["LOCALAPPDATA"]) / "Ganoh" / "data"
URL = "http://127.0.0.1:18473"
MONGO = "mongodb://127.0.0.1:18474/?serverSelectionTimeoutMS=1000"


def wait_for(check, process):
    for _ in range(120):
        if process.poll() is not None:
            raise RuntimeError("Um serviço do Ganoh encerrou durante a inicialização.")
        try:
            check()
            return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("O Ganoh demorou demais para iniciar.")


def serve():
    import uvicorn
    sys.path.insert(0, str(ROOT / "backend"))
    from render_app import app
    uvicorn.run(app, host="127.0.0.1", port=18473, access_log=False)


def launch():
    from pymongo import MongoClient

    DATA.mkdir(parents=True, exist_ok=True)
    mongo_data = DATA / "mongo"
    mongo_data.mkdir(exist_ok=True)
    with (DATA / "ganoh.log").open("a", encoding="utf-8") as log:
        mongo = subprocess.Popen(
            [str(ROOT / "mongo" / "mongod.exe"), "--dbpath", str(mongo_data),
             "--bind_ip", "127.0.0.1", "--port", "18474"],
            stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        api = None
        try:
            with MongoClient(MONGO) as client:
                wait_for(lambda: client.admin.command("ping"), mongo)
            config = DATA / "access.env"
            if not config.exists():
                keys = ("GESTOR_PASSWORD", "STAFF_PASSWORD", "PRAZO_PASSWORD", "CLEAR_DATA_PASSWORD")
                config.write_text("".join(f"{key}={secrets.token_urlsafe(12)}\n" for key in keys),
                                  encoding="utf-8")
                ctypes.windll.user32.MessageBoxW(
                    None, f"As senhas iniciais estão em:\n{config}", "Primeiro acesso ao Ganoh", 0)
            from dotenv import dotenv_values
            env = dict(os.environ)
            env.update({key: value for key, value in dotenv_values(config).items() if value})
            env.update(MONGO_URL=MONGO, DB_NAME="ganoh_local", MIGRATION_PENDING="false",
                       WHATSAPP_PROVIDER="disabled", WHATSAPP_SEND_ENABLED="false",
                       GANOH_SKIP_STARTUP_REPAIRS="true",
                       FRONTEND_BUILD_DIR=str(ROOT / "frontend" / "build"))
            api = subprocess.Popen([sys.executable, str(__file__), "--serve"], env=env,
                                   stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
            wait_for(lambda: urllib.request.urlopen(URL + "/healthz", timeout=1).close(), api)
            webbrowser.open(URL)
            while mongo.poll() is None and api.poll() is None:
                time.sleep(1)
            raise RuntimeError("Um serviço do Ganoh encerrou. Abra o aplicativo novamente.")
        finally:
            for process in (api, mongo):
                if process is not None and process.poll() is None:
                    process.terminate()
                    process.wait(timeout=10)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        serve()
    else:
        mutex = ctypes.windll.kernel32
        mutex.CreateMutexW(None, False, "Local\\GanohDesktop")
        if mutex.GetLastError() == 183:
            try:
                urllib.request.urlopen(URL + "/healthz", timeout=1).close()
                webbrowser.open(URL)
            except OSError:
                ctypes.windll.user32.MessageBoxW(None, "O Ganoh ainda está iniciando.", "Ganoh", 0)
        else:
            try:
                launch()
            except Exception as error:
                ctypes.windll.user32.MessageBoxW(
                    None, f"{error}\n\nConsulte: {DATA / 'ganoh.log'}", "Ganoh", 16)
