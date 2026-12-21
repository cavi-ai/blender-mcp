"""Dispatched clip and shape-key mutations stay on the default timeout."""

import unittest

from cavi_blender_mcp.client import operation_timeout
from cavi_blender_mcp.operations import (
    DEFAULT_TIMEOUT,
    FREE,
    LEASE_FREE,
    LONG_OPERATIONS,
    OPERATIONS,
    POLICY,
    PRESERVES,
    SLOW_OPERATIONS,
    SOURCE_PRESERVING,
    TIMEOUTS,
)


class OperationCatalogTests(unittest.TestCase):
    def test_every_operation_declares_one_timeout_class_and_known_flags(self):
        for name, (kind, *flags) in POLICY.items():
            with self.subTest(name=name):
                self.assertIn(kind, TIMEOUTS)
                self.assertLessEqual(set(flags), {FREE, PRESERVES})
                self.assertEqual(operation_timeout(name, {}), TIMEOUTS[kind])
                self.assertEqual(operation_timeout('owned_edit', {'operation': name}), TIMEOUTS[kind])

    def test_clip_and_shape_key_operations_use_the_default_timeout(self):
        names = (
            'set_action', 'rename_action', 'delete_action', 'nla_push', 'nla_edit',
            'nla_remove', 'shape_key_add', 'shape_key_value', 'shape_key_remove',
            'shape_key_keyframe',
        )
        for name in names:
            with self.subTest(name=name):
                self.assertIn(name, OPERATIONS)
                self.assertNotIn(name, LEASE_FREE)
                self.assertNotIn(name, SOURCE_PRESERVING)
                self.assertNotIn(name, SLOW_OPERATIONS)
                self.assertNotIn(name, LONG_OPERATIONS)
                self.assertEqual(operation_timeout('owned_edit', {'operation': name}),
                                 DEFAULT_TIMEOUT)
