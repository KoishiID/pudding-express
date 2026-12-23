import unittest
from unittest.mock import patch

from pudding_express.notify import deliver, event, post


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.info = event("octocat/pudding-express", "a" * 40)

    @patch("pudding_express.notify.post")
    def test_private_memo_and_webhook_are_distinct(self, send):
        send.return_value = (200, b'{"name":"memos/test"}')
        deliver(
            self.info,
            "memos",
            {
                "PUDDING_MEMOS_ENDPOINT": "https://example.org/api/memos",
                "PUDDING_MEMOS_TOKEN": "fake",
            },
        )
        self.assertEqual(send.call_args.args[2]["visibility"], "PRIVATE")
        self.assertIn("a" * 40, send.call_args.args[2]["content"])
        deliver(
            self.info,
            "webhook",
            {"PUDDING_WEBHOOK": "https://example.org/hook", "PUDDING_WEBHOOK_TOKEN": "fake"},
        )
        self.assertEqual(send.call_args.args[1]["Idempotency-Key"], "a" * 40)
        self.assertEqual(send.call_args.args[2]["event"], "pudding.updated")

    @patch("pudding_express.notify.build_opener")
    def test_no_plaintext_and_no_contact_without_send(self, opener):
        from pudding_express.notify import main

        with self.assertRaises(ValueError):
            post("http://example.org", {}, self.info)
        with (
            patch(
                "sys.argv",
                [
                    "notify",
                    "--repo",
                    "octocat/test",
                    "--revision",
                    "b" * 40,
                    "--target",
                    "webhook",
                ],
            ),
            patch("builtins.print") as out,
        ):
            main()
            self.assertIn('"dry_run": true', out.call_args.args[0])
        opener.assert_not_called()

    @patch("pudding_express.notify.post", side_effect=TimeoutError)
    def test_unknown_delivery_is_not_replayed(self, send):
        with self.assertRaises(TimeoutError):
            deliver(
                self.info,
                "webhook",
                {
                    "PUDDING_WEBHOOK": "https://example.org/hook",
                    "PUDDING_WEBHOOK_TOKEN": "fake",
                },
            )
        self.assertEqual(send.call_count, 1)
