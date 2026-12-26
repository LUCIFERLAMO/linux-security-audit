import unittest
from unittest.mock import patch

from Security_report import nameservers, listeners, logs


class ReportTests(unittest.TestCase):
    def test_dns_first_line_and_comments(self):
        text = "nameserver ::1\n\n# comment\nsearch local\nnameserver 127.0.0.1"
        self.assertEqual(nameservers(text), "::1\n127.0.0.1")

    def test_udp_and_tcp(self):
        text = "udp UNCONN 0 0 [::]:53 *:*\ntcp LISTEN 0 100 *:80 *:*"
        self.assertEqual(listeners(text), "UDP  [::]:53\nTCP  *:80\nTotal TCP: 1\nTotal UDP: 1")

    @patch("Security_report.run")
    def test_log_visibility(self, run):
        run.return_value = ""
        self.assertIn("No journal", logs())
        run.return_value = "Failed password\nFAILED PASSWORD\nssh login"
        self.assertIn("failed password: 2", logs())
