"""Run with KiCad Python. Export ir_mod once and inject faults into copies."""
import sys
import unittest

sys.dont_write_bytecode = True
import check_connector as check


class ConnectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = check.table_map("J8")
        cls.board = check.board_map("J8")
        cls.module = check.module_map(check.ROOT / "modules/ir_mod/ir_mod.kicad_sch")
        cls.baseline = check.compare(cls.table, cls.board, cls.module, "J8", "ir_mod.kicad_sch")

    def assert_fault(self, module, *pins):
        results = check.compare(self.table, self.board, module, "J8", "ir_mod.kicad_sch")
        changed = {p for p in results if results[p] != self.baseline[p]}
        self.assertEqual(changed, set(pins))
        for pin in pins:
            self.assertFalse(self.baseline[pin].startswith("ERROR"))
            self.assertTrue(results[pin].startswith("ERROR"), results[pin])

    def test_swap_uart(self):
        module = self.module.copy()
        module[5], module[6] = module[6], module[5]
        self.assert_fault(module, 5, 6)

    def test_5v_on_3v3(self):
        self.assert_fault({**self.module, 1: "+5V"}, 1)

    def test_open_ground(self):
        results = check.compare(self.table, self.board, {**self.module, 4: None},
                                "J8", "ir_mod.kicad_sch")
        self.assertEqual(results[4], "WARNING open GND")

    def test_wrong_ground(self):
        self.assert_fault({**self.module, 4: "+5V"}, 4)

    def test_all_ground_open(self):
        grounds = {p: None for p, signal in self.table.items() if signal == "GND"}
        results = check.compare(self.table, self.board, {**self.module, **grounds},
                                "J8", "ir_mod.kicad_sch")
        for pin in grounds:
            self.assertEqual(results[pin], "ERROR open GND")

    def test_open_display_ground(self):
        table = check.table_map("J4")
        board = check.board_map("J4")
        results = check.compare(table, board, {**board, 3: None},
                                "J4", "display_adapter.kicad_sch")
        self.assertEqual(results[3], "ERROR open GND")

    def test_display_alias_on_ir(self):
        pin = next(p for p, signal in self.table.items() if signal == "I2C3_SDA")
        self.assert_fault({**self.module, pin: "/TP_SDA"}, pin)

    def test_only_one_slash(self):
        self.assert_fault({**self.module, 4: "//GND"}, 4)

    def test_connected_nc(self):
        self.assert_fault({**self.module, 23: "GND"}, 23)

    def test_missing_unused_pin(self):
        module = self.module.copy()
        del module[14]
        self.assert_fault(module, 14)

    def test_unknown_name(self):
        self.assert_fault({**self.module, 9: "/UNKNOWN"}, 9)

    def test_main_fault_on_unused_pin(self):
        board = {**self.board, 14: "GND"}
        self.assertEqual(check.compare(self.table, board, self.module, "J8", "ir_mod.kicad_sch")[14], "ERROR main/table")

    def test_routed_tables(self):
        for ref in ("J3", "J4", "J5", "J8"):
            with self.subTest(ref=ref):
                table = check.table_map(ref)
                board = check.board_map(ref)
                results = check.compare(table, board, board, ref, "test.kicad_sch")
                self.assertEqual({p: r for p, r in results.items() if r != "OK"}, {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
