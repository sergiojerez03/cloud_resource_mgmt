"""
utils/logger.py
"""
import threading
from datetime import datetime

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    CYAN    = "\033[96m"
    BLUE    = "\033[94m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    MAGENTA = "\033[95m"
    RED     = "\033[91m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"
    PROXY   = "\033[95m"
    MEDIATOR= "\033[96m"
    FACTORY = "\033[92m"
    OBSERVER= "\033[93m"
    WORKER  = "\033[94m"
    SYSTEM  = "\033[97m"
    ERROR   = "\033[91m"

_lock = threading.Lock()

def _ts():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def log(component, color, message, level="INFO"):
    thread_id = threading.current_thread().name
    with _lock:
        print(
            f"{C.GRAY}[{_ts()}]{C.RESET} "
            f"{color}{C.BOLD}[{component:15s}]{C.RESET} "
            f"{C.GRAY}({thread_id:20s}){C.RESET} "
            f"{color}{message}{C.RESET}"
        )

def separator(title=""):
    width = 80
    if title:
        pad = (width - len(title) - 2) // 2
        line = f"{'─' * pad} {title} {'─' * pad}"
    else:
        line = "─" * width
    with _lock:
        print(f"\n{C.GRAY}{line}{C.RESET}\n")

def header(text):
    width = 80
    with _lock:
        print(f"\n{C.CYAN}{'═' * width}")
        print(f"  {C.BOLD}{text}")
        print(f"{C.CYAN}{'═' * width}{C.RESET}\n")