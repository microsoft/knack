# --------------------------------------------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# --------------------------------------------------------------------------------------------

import unittest
from collections import defaultdict
from unittest.mock import Mock

from knack.cli import CLI


class TestEventRegistration(unittest.TestCase):
    def setUp(self):
        self.cli = CLI.__new__(CLI)
        self.cli._event_handlers = defaultdict(list)

    def test_repeated_registration_calls_handler_once(self):
        handler = Mock()
        self.cli.register_event('ready', handler)
        self.cli.register_event('ready', handler)
        self.cli.raise_event('ready', value=42)
        handler.assert_called_once_with(self.cli, value=42)

    def test_one_unregister_is_enough_for_a_bound_method(self):
        events = []
        self.cli.register_event('ready', events.append)
        self.cli.register_event('ready', events.append)
        self.cli.unregister_event('ready', events.append)
        self.cli.raise_event('ready')
        self.assertEqual(events, [])

    def test_independent_events_and_order(self):
        events = []

        def first(_):
            events.append(1)

        def second(_):
            events.append(2)

        self.cli.register_event('a', first)
        self.cli.register_event('a', second)
        self.cli.register_event('b', first)
        self.cli.raise_event('a')
        self.cli.raise_event('b')
        self.assertEqual(events, [1, 2, 1])
