"""
main.py
Entry point: detects the running OS, constructs the right SystemInfo
subclass, and prints hardware details as JSON.
"""

import platform
import sys


def run():
    current_os = platform.system()

    if current_os == "Linux":
        from linux_host import LinuxSystem as HostClass
    elif current_os == "Windows":
        from windows_host import WindowsSystem as HostClass
    else:
        print(f"Platform not supported: {current_os}", file=sys.stderr)
        sys.exit(1)

    print(f"Platform : {current_os}")
    print("Collecting hardware info ...\n")

    machine = HostClass()
    machine.fetch_details()
    machine.show()


if __name__ == "__main__":
    run()
