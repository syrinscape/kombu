"""Python 3.7-compatible name for the legacy event-loop package."""
from __future__ import absolute_import

import importlib
import sys

_legacy = importlib.import_module("kombu.async")
__path__ = _legacy.__path__
__all__ = _legacy.__all__
for _name in __all__:
    globals()[_name] = getattr(_legacy, _name)

for _name in ("hub", "timer", "semaphore", "debug"):
    _module = importlib.import_module("kombu.async." + _name)
    sys.modules[__name__ + "." + _name] = _module
    globals()[_name] = _module
