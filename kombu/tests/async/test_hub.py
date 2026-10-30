from __future__ import absolute_import

import importlib

from kombu.asynchronous import hub as _hub
from kombu.asynchronous.hub import Hub, get_event_loop, set_event_loop

from kombu.tests.case import Case


class test_Utils(Case):

    def setUp(self):
        self._prev_loop = get_event_loop()

    def tearDown(self):
        set_event_loop(self._prev_loop)

    def test_legacy_and_safe_names_share_event_loop_state(self):
        legacy = importlib.import_module("kombu.async.hub")
        self.assertIs(legacy, _hub)
        hub = Hub()
        try:
            set_event_loop(hub)
            self.assertIs(legacy.get_event_loop(), hub)
        finally:
            hub.close()

    def test_get_set_event_loop(self):
        set_event_loop(None)
        self.assertIsNone(_hub._current_loop)
        self.assertIsNone(get_event_loop())
        hub = Hub()
        set_event_loop(hub)
        self.assertIs(_hub._current_loop, hub)
        self.assertIs(get_event_loop(), hub)


class test_Hub(Case):

    def setUp(self):
        self.hub = Hub()

    def tearDown(self):
        self.hub.close()

    def test_closed_poller_ends_iteration(self):
        class ClosedPoller(object):
            def poll(self, timeout):
                raise ValueError("closed poller")

        poller = self.hub.poller
        self.hub.poller = ClosedPoller()
        self.hub.readers[1] = (lambda: None, ())
        try:
            self.assertEqual(list(self.hub.create_loop()), [])
        finally:
            self.hub.readers.clear()
            self.hub.poller = poller
