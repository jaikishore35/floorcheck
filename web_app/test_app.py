import unittest, app
class T(unittest.TestCase):
    @classmethod
    def setUpClass(c): app.init_db()
    def test_dent_qty_ok_holds(self):
        r = app.inspect("PO 2001, counted 24 pieces, box has a dent", None, None)
        self.assertEqual(r["verdict"], "HOLD")
    def test_wrong_qty_fails(self):
        r = app.inspect("PO 2002 counted 8 pieces", None, None)
        self.assertEqual(r["checks"][3]["result"], "FAIL")
    def test_unknown_po_needs_supervisor(self):
        r = app.inspect("PO 9999 counted 5 pieces", None, None)
        self.assertEqual(r["verdict"], "NEEDS_SUPERVISOR")
    def test_save_needs_confirm_and_is_idempotent(self):
        d = app.inspect("PO 2003 counted 50 pieces", None, None)["draft_id"]
        self.assertEqual(app.save(d, False)[0], 400)
        self.assertEqual(app.save(d, True)[0], 200)
        self.assertTrue(app.save(d, True)[1].get("already"))
        self.assertEqual(len(app.recent()), 1)
if __name__ == "__main__": unittest.main()
