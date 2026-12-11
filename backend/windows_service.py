"""Kurulu (exe) sürümün giriş noktası.

  VirtualCabinet.exe            -> konsolda çalışır (test / sorun giderme)
  VirtualCabinet.exe --service  -> Windows Servis Yöneticisi tarafından çağrılır
"""
import logging
import os
import sys
import threading
from logging.handlers import RotatingFileHandler

import servicemanager
import uvicorn
import win32service
import win32serviceutil

from config import DATA_DIR, HOST, PORT

SERVICE_NAME = "VirtualCabinet"

log = logging.getLogger("virtualcabinet")


def setup_logging(console: bool) -> None:
    log_dir = DATA_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    handlers: list[logging.Handler] = [
        RotatingFileHandler(
            log_dir / "server.log", maxBytes=5_000_000, backupCount=5, encoding="utf-8"
        )
    ]
    if console:
        handlers.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
    )


def create_server() -> uvicorn.Server:
    from main import app

    # log_config=None: serviste stdout yok, uvicorn'un konsol ayarı kullanılamaz.
    # access_log kapalı: terminaller sürekli heartbeat attığı için log dolmasın.
    return uvicorn.Server(
        uvicorn.Config(
            app,
            host=HOST,
            port=PORT,
            log_config=None,
            access_log=False,
            timeout_graceful_shutdown=5,
        )
    )


class VirtualCabinetService(win32serviceutil.ServiceFramework):
    _svc_name_ = SERVICE_NAME
    _svc_display_name_ = "Virtual Cabinet"

    def __init__(self, args):
        super().__init__(args)
        self.server: uvicorn.Server | None = None
        self.stopping = threading.Event()

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING, waitHint=15000)
        self.stopping.set()
        if self.server:
            self.server.should_exit = True

    def SvcDoRun(self):
        try:
            log.info("Servis baslatiliyor: %s:%s", HOST, PORT)
            self.server = create_server()
            if self.stopping.is_set():
                return
            self.server.run()
        except BaseException:  # uvicorn port açamazsa SystemExit fırlatır
            log.exception("Sunucu hata ile durdu")
        if not self.stopping.is_set():
            # Durdurma istenmeden çıktık: süreci hata ile sonlandır ki Windows
            # servis kurtarma ayarı devreye girip yeniden başlatsın.
            log.error("Sunucu beklenmedik sekilde kapandi, servis yeniden baslatilacak")
            logging.shutdown()
            os._exit(1)
        log.info("Servis durduruldu")


def main() -> None:
    service_mode = "--service" in sys.argv
    setup_logging(console=not service_mode)
    if service_mode:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(VirtualCabinetService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        log.info("Admin panel: http://localhost:%s  (durdurmak icin Ctrl+C)", PORT)
        create_server().run()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log.exception("Baslatma hatasi")
        sys.exit(1)
