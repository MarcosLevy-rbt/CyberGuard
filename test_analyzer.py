"""Testes simples das regras de detecção. Rode com: py -m unittest -v"""
import unittest
from datetime import datetime, timedelta

from analyzer import max_failures_in_window, classify_risk

BASE = datetime(2026, 12, 1, 12, 0, 0)


class TestDetection(unittest.TestCase):
    def test_fast_failures_are_counted(self):
        times = [BASE + timedelta(seconds=10 * i) for i in range(6)]
        self.assertEqual(max_failures_in_window(times, 10), 6)

    def test_slow_attack_is_missed(self):
        # Limitação conhecida: 1 falha a cada 30 min não passa de 1 na janela
        times = [BASE + timedelta(minutes=30 * i) for i in range(6)]
        self.assertEqual(max_failures_in_window(times, 10), 1)

    def test_risk_levels(self):
        self.assertEqual(classify_risk(2, False), "NONE")
        self.assertEqual(classify_risk(3, False), "LOW")      # possível falso positivo
        self.assertEqual(classify_risk(5, False), "MEDIUM")
        self.assertEqual(classify_risk(10, False), "HIGH")

    def test_success_after_failures_raises_risk(self):
        self.assertEqual(classify_risk(7, True), "HIGH")


if __name__ == "__main__":
    unittest.main()
