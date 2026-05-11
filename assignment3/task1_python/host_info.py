"""
host_info.py
Defines the SystemInfo abstract base class for querying hardware details
across different operating systems.
"""

import json
import socket
from abc import ABC, abstractmethod


class SystemInfo(ABC):
    """
    Abstract base representing a machine whose hardware can be queried.
    Platform-specific subclasses must implement fetch_details().
    """

    def __init__(self):
        self._hostname = None
        self._ip_address = None
        self._processor = None
        self._ram = None
        self._storage = None

    @abstractmethod
    def fetch_details(self):
        """
        Populate hardware attributes by querying OS-level APIs or commands.
        Subclasses provide platform-specific implementations.
        """
        raise NotImplementedError

    def show(self):
        """Dump collected hardware details as formatted JSON to stdout."""
        report = {
            "hostname":  self._hostname,
            "ip":        self._ip_address,
            "processor": self._processor,
            "ram":       self._ram,
            "storage":   self._storage,
        }
        print(json.dumps(report, indent=4))
