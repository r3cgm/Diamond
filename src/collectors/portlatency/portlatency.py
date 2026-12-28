import diamond.collector
import socket
import time

"""
Collect tcp port opening times.  Useful for example if you need to
monitor remote server API response times.

##### Configuration

Create a file called PortLatency.conf in the collectors_config_path
directory.

 * enabled = true
 * interval = 60
 * target_1 = www.yahoo.com:80:tcp
 * target_2 = www.google.com:443:tcp
 * timeout = 5

Test your configuration using the following command:

diamond-setup --print -C PortLatency

You should get a reponse back that indicates 'enabled': True and see entries
for your targets in pairs like:

'target_1': 'www.yahoo.com:80:tcp'

Where www.yahoo.com is the host, 80 is the port, and tcp is the protocol, all
separated by colons.  Only tcp can be timed: opening a udp socket sends
nothing, so there is no answer to wait for.  Any other target is skipped with
a warning.

Publishes milliseconds, or -1 if the port did not open within the timeout.

We embed the name of the host in the metric string.

"""


class PortLatencyCollector(diamond.collector.Collector):

    def get_default_config_help(self):
        config_help = \
            super(PortLatencyCollector, self).get_default_config_help()
        config_help.update({
            'target_1': 'host:port:tcp to time; add target_2, target_3, ...',
            'timeout': 'Seconds to wait for a port to open',
        })
        return config_help

    def get_default_config(self):
        """
        Returns the default collector settings.
        """
        config = super(PortLatencyCollector, self).get_default_config()
        config.update({
            'path': 'portlatency',
            'timeout': 5,
        })
        return config

    def collect(self):
        for key in self.config.keys():
            if not key.startswith('target_'):
                continue

            try:
                host, port, proto = self.config[key].split(':')
                port = int(port)
            except ValueError:
                self.log.warning('%s: expected host:port:tcp, got %r',
                                 key, self.config[key])
                continue

            if proto != 'tcp':
                self.log.warning('%s: only tcp can be timed, got %r', key, proto)
                continue

            metric_name = '%s.%d.%s' % (host.replace('.', '_'), port, proto)
            self.publish(metric_name, self.time_connect(host, port))

    def time_connect(self, host, port):
        """
        Return the milliseconds a tcp port takes to open, or -1 if it does not.
        """
        time_start = time.time()
        try:
            sock = socket.create_connection((host, port),
                                            float(self.config['timeout']))
        except socket.error:
            return -1
        time_end = time.time()
        sock.close()
        return (time_end - time_start) * 1000
