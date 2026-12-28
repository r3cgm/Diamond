#!/usr/bin/python
# coding=utf-8
################################################################################

import socket

from test import CollectorTestCase
from test import get_collector_config
from test import unittest
from mock import patch

from diamond.collector import Collector
from portlatency import PortLatencyCollector

################################################################################


class TestPortLatencyCollector(CollectorTestCase):
    def setUp(self):
        self.server = socket.socket()
        self.server.bind(('127.0.0.1', 0))
        self.server.listen(1)
        self.port = self.server.getsockname()[1]

    def tearDown(self):
        self.server.close()

    def collector(self, **targets):
        config = get_collector_config('PortLatencyCollector', targets)
        return PortLatencyCollector(config, None)

    def test_import(self):
        self.assertTrue(PortLatencyCollector)

    def test_config_help(self):
        self.assertTrue(
            'timeout' in self.collector().get_default_config_help())

    @patch.object(Collector, 'publish')
    def test_open_port(self, publish):
        self.collector(target_1='127.0.0.1:%d:tcp' % self.port).collect()
        name, value = publish.call_args[0]
        self.assertEqual(name, '127_0_0_1.%d.tcp' % self.port)
        self.assertTrue(0 <= value < 5000)

    @patch.object(Collector, 'publish')
    def test_closed_port(self, publish):
        self.server.close()
        self.collector(target_1='127.0.0.1:%d:tcp' % self.port).collect()
        publish.assert_called_once_with('127_0_0_1.%d.tcp' % self.port, -1)

    @patch.object(Collector, 'publish')
    def test_skips_what_it_cannot_time(self, publish):
        self.collector(target_1='127.0.0.1:53:udp', target_2='nonsense',
                       target_3='127.0.0.1:%d:tcp' % self.port).collect()
        self.assertEqual(publish.call_count, 1)

################################################################################
if __name__ == "__main__":
    unittest.main()
