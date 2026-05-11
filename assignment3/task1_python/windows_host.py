"""
windows_host.py
WindowsSystem subclass that retrieves hardware details via WMIC queries,
falling back to psutil where WMIC is unavailable.
"""

import shutil
import socket
import subprocess

from host_info import SystemInfo


class WindowsSystem(SystemInfo):
    """
    Collects hardware data on a Windows machine.
    Uses WMIC (available on Windows Vista and later) as the primary
    source; psutil serves as a cross-platform fallback.
    """

    def fetch_details(self):
        self._hostname   = self._resolve_hostname()
        self._ip_address = self._resolve_ip()
        self._processor  = self._query_cpu()
        self._ram        = self._query_ram()
        self._storage    = self._query_disk()

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _resolve_hostname(self):
        return socket.gethostname()

    def _resolve_ip(self):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except OSError:
            return socket.gethostbyname(socket.gethostname())

    def _wmic(self, *cmd_args):
        """Execute a WMIC command and return its output, or None on error."""
        flags = {}
        if hasattr(subprocess, "CREATE_NO_WINDOW"):
            flags["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            return subprocess.check_output(
                ["wmic", *cmd_args],
                text=True,
                stderr=subprocess.DEVNULL,
                **flags,
            ).strip()
        except (subprocess.SubprocessError, FileNotFoundError):
            return None

    def _query_cpu(self):
        raw = self._wmic("cpu", "get", "Name", "/value")
        if raw:
            for line in raw.splitlines():
                if line.startswith("Name="):
                    return line.split("=", 1)[1].strip()

        try:
            import psutil
            freq  = psutil.cpu_freq()
            cores = psutil.cpu_count(logical=True)
            return (f"{cores} core(s) @ {freq.current:.0f} MHz"
                    if freq else f"{cores} core(s)")
        except Exception:
            return "Unknown"

    def _query_ram(self):
        raw = self._wmic("ComputerSystem", "get", "TotalPhysicalMemory", "/value")
        if raw:
            for line in raw.splitlines():
                if line.startswith("TotalPhysicalMemory="):
                    byte_count = int(line.split("=", 1)[1].strip())
                    return f"{round(byte_count / 1024 ** 3, 2)} GB"

        try:
            import psutil
            return f"{round(psutil.virtual_memory().total / 1024 ** 3, 2)} GB"
        except Exception:
            return "Unknown"

    def _query_disk(self):
        raw = self._wmic("DiskDrive", "get", "Size", "/value")
        if raw:
            capacities = [
                int(ln.split("=", 1)[1].strip())
                for ln in raw.splitlines()
                if ln.startswith("Size=") and ln.split("=", 1)[1].strip().isdigit()
            ]
            if capacities:
                return f"{round(sum(capacities) / 1024 ** 3, 2)} GB"

        try:
            return f"{round(shutil.disk_usage('C:\\\\').total / 1024 ** 3, 2)} GB"
        except Exception:
            return "Unknown"
