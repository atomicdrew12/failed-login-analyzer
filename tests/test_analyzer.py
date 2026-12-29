import unittest

from analyzer import count_failures, find_fail_then_succeed, parse_log

LOG = "samples/auth.log"


class TestAnalyzer(unittest.TestCase):

    def test_parse_finds_all_logins(self):
        events = parse_log(LOG)
        self.assertEqual(len(events), 30)

    def test_brute_force_ip_counted(self):
        events = parse_log(LOG)
        ip_fails = count_failures(events, "ip")
        self.assertEqual(ip_fails["203.0.113.45"], 12)

    def test_root_was_targeted(self):
        events = parse_log(LOG)
        user_fails = count_failures(events, "user")
        self.assertEqual(user_fails["root"], 8)

    def test_catches_the_break_in(self):
        events = parse_log(LOG)
        alerts = find_fail_then_succeed(events, 3)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["ip"], "198.51.100.23")
        self.assertEqual(alerts[0]["user"], "deploy")

    def test_normal_user_not_flagged(self):
        events = parse_log(LOG)
        alerts = find_fail_then_succeed(events, 3)
        users = [a["user"] for a in alerts]
        self.assertNotIn("bob", users)


if __name__ == "__main__":
    unittest.main()
