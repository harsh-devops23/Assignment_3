"""
linux_host.py
LinuxSystem subclass that gathers hardware details using Linux-specific
system interfaces, falling back to psutil when commands are unavailable.
"""

import shutil
import socket
import subprocess

from host_info import SystemInfo


class LinuxSystem(SystemInfo):
    """
    Collects hardware data on a Linux machine.
    Reads kernel pseudo-files and standard CLI utilities first;
    falls back to psutil for containerised or stripped-down environments.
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
        """Determine outbound IP by opening a dummy UDP connection."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except OSError:
            return socket.gethostbyname(socket.gethostname())

    def _query_cpu(self):
        # Primary: /proc/cpuinfo — present on every Linux kernel
        try:
            with open("/proc/cpuinfo") as fh:
                for row in fh:
                    if row.startswith("model name"):
                        return row.split(":", 1)[1].strip()
        except OSError:
            pass

        # Secondary: lscpu
        try:
            out = subprocess.check_output(["lscpu"], text=True,
                                          stderr=subprocess.DEVNULL)
            for row in out.splitlines():
                if "Model name" in row:
                    return row.split(":", 1)[1].strip()
        except (subprocess.SubprocessError, FileNotFoundError):
            pass

        # Tertiary: psutil
        try:
            import psutil
            freq  = psutil.cpu_freq()
            cores = psutil.cpu_count(logical=True)
            return (f"{cores} core(s) @ {freq.current:.0f} MHz"
                    if freq else f"{cores} core(s)")
        except Exception:
            return "Unknown"

    def _query_ram(self):
        # Primary: /proc/meminfo
        try:
            with open("/proc/meminfo") as fh:
                for row in fh:
                    if row.startswith("MemTotal"):
                        kb = int(row.split()[1])
                        return f"{round(kb / 1024 ** 2, 2)} GB"
        except OSError:
            pass

        # Secondary: free -m
        try:
            out = subprocess.check_output(["free", "-m"], text=True,
                                          stderr=subprocess.DEVNULL)
            for row in out.splitlines():
                if row.lower().startswith("mem"):
                    mb = int(row.split()[1])
                    return f"{round(mb / 1024, 2)} GB"
        except (subprocess.SubprocessError, FileNotFoundError):
            pass

        # Tertiary: psutil
        try:
            import psutil
            total = psutil.virtual_memory().total
            return f"{round(total / 1024 ** 3, 2)} GB"
        except Exception:
            return "Unknown"

    def _query_disk(self):
        # Primary: df -BG
        try:
            out = subprocess.check_output(["df", "-BG", "/"], text=True,
                                          stderr=subprocess.DEVNULL)
            rows = out.strip().splitlines()
            if len(rows) >= 2:
                return rows[1].split()[1]          # e.g. "256G"
        except (subprocess.SubprocessError, FileNotFoundError):
            pass

        # Secondary: shutil (pure Python, no subprocess)
        try:
            total_bytes = shutil.disk_usage("/").total
            return f"{round(total_bytes / 1024 ** 3, 2)} GB"
        except Exception:
            return "Unknown"
