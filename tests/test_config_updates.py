# --------------------------------------------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# --------------------------------------------------------------------------------------------

import configparser
import os
import tempfile
import unittest
from unittest.mock import patch

from knack.config import _ConfigFile


class TestConfigUpdates(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = os.path.join(temp.name, 'config')
        self.config = _ConfigFile(temp.name, self.path)
        self.config.set_value('app', 'first', 'one')

    def reopen(self):
        return _ConfigFile(self.config.config_dir, self.path)

    def test_replace_drops_old_sections_from_memory(self):
        replacement = configparser.ConfigParser()
        replacement.read_dict({'other': {'key': 'two'}})
        self.config.set(replacement)
        self.assertEqual(self.config.sections(), self.reopen().sections())

    def test_removal_preserves_other_writer_changes(self):
        self.reopen().set_value('app', 'second', 'two')
        self.assertTrue(self.config.remove_option('app', 'first'))
        self.assertEqual(self.reopen().get('app', 'second'), 'two')

    def test_missing_option_does_not_rewrite_file(self):
        with patch.object(self.config, 'set') as write:
            self.assertFalse(self.config.remove_option('app', 'absent'))
            write.assert_not_called()

    def test_removing_section_keeps_newer_sections(self):
        self.reopen().set_value('other', 'second', 'two')
        self.assertTrue(self.config.remove_section('app'))
        self.assertEqual(self.reopen().sections(), ['other'])

    def test_clear_removes_defaults_too(self):
        new = configparser.ConfigParser()
        new.read_dict({'DEFAULT': {'option': 'old'}, 'app': {}})
        self.config.set(new)
        self.config.clear()
        self.config.set_value('app', 'first', 'new')
        self.assertFalse(self.reopen().has_option('app', 'option'))

    def test_duplicate_removal_returns_false(self):
        self.assertTrue(self.config.remove_section('app'))
        self.assertFalse(self.config.remove_section('app'))
