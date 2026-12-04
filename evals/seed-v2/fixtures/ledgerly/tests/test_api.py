import unittest

from app import auth, repo
from app.db import connect
from app.router import dispatch


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.conn = connect()
        auth.create_user(self.conn, "a@example.test", "correct horse")
        auth.create_user(self.conn, "b@example.test", "battery staple")
        self.token_a = auth.login(self.conn, "a@example.test", "correct horse")
        self.token_b = auth.login(self.conn, "b@example.test", "battery staple")
        status, body = dispatch(self.conn, "POST", "/invoices", {}, self.token_a,
                                {"customer_name": "Acme", "customer_email": "ap@acme.test", "amount_cents": 10_000})
        self.invoice_id = body["id"]

    def test_requires_auth(self):
        status, _ = dispatch(self.conn, "GET", "/invoices", {}, None, None)
        self.assertEqual(status, 401)

    def test_wrong_password(self):
        with self.assertRaises(auth.Unauthorized):
            auth.login(self.conn, "a@example.test", "nope")

    def test_list_only_own(self):
        status, body = dispatch(self.conn, "GET", "/invoices", {}, self.token_b, None)
        self.assertEqual(status, 200)
        self.assertEqual(body, [])

    def test_other_user_cannot_update(self):
        status, _ = dispatch(self.conn, "PUT", f"/invoices/{self.invoice_id}", {}, self.token_b,
                             {"customer_name": "Evil"})
        self.assertEqual(status, 403)

    def test_refund_within_amount(self):
        status, _ = dispatch(self.conn, "POST", f"/invoices/{self.invoice_id}/refunds", {}, self.token_a,
                             {"amount_cents": 4_000})
        self.assertEqual(status, 201)
        self.assertEqual(repo.refunds_total(self.conn, self.invoice_id), 4_000)

    def test_refund_over_amount_rejected(self):
        status, _ = dispatch(self.conn, "POST", f"/invoices/{self.invoice_id}/refunds", {}, self.token_a,
                             {"amount_cents": 10_001})
        self.assertEqual(status, 400)

    def test_bad_sort_rejected(self):
        status, _ = dispatch(self.conn, "GET", "/invoices", {"sort": "id; DROP TABLE users"}, self.token_a, None)
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
