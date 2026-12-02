import unittest
from main import analyze

class TraceviewTests(unittest.TestCase):
    def test_pairs_request_and_response_with_latency(self):
        rows = [
            '{"jsonrpc":"2.0","id":1,"method":"tools/list","timestamp":"2026-01-01T00:00:00Z"}',
            '{"jsonrpc":"2.0","id":1,"result":{},"timestamp":"2026-01-01T00:00:00.250Z"}'
        ]
        report = analyze(rows)
        self.assertEqual(report["requests_completed"], 1)
        self.assertEqual(report["latency_ms"]["average"], 250.0)
        self.assertEqual(report["methods"], {"tools/list": 1})

    def test_orphan_and_unfinished_messages(self):
        report = analyze([
            '{"jsonrpc":"2.0","id":"missing","result":{}}',
            '{"jsonrpc":"2.0","id":2,"method":"ping"}'
        ])
        self.assertEqual(report["orphan_responses"], 1)
        self.assertEqual(report["unfinished_requests"], 1)

    def test_malformed_and_wrong_version(self):
        report = analyze(["{bad", '{"method":"tools/list","id":1}'])
        self.assertEqual(len(report["malformed_messages"]), 2)

if __name__ == "__main__":
    unittest.main()
