"""
tests/test_machines.py

Bölüm 2 — Tasarlanmış TM'lerin Test Paketi
Her TM için en az 5 girdi: 2 kabul, 2 ret, 1 kenar durum.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from turinglab import SingleTapeTM

MACHINES_DIR = os.path.join(os.path.dirname(__file__), "..", "machines")

def machine_path(name):
    return os.path.join(MACHINES_DIR, name)


# ===========================================================================
# TM-1: Unary → Binary Çevirici
# ===========================================================================
class TestUnaryToBinary:
    """unary_to_binary.yaml — n tane '1' → n'in binary gösterimi"""

    @pytest.fixture(autouse=True)
    def load(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("unary_to_binary.yaml"))

    def _binary(self, result):
        """Şeritten binary sonucu çıkar."""
        return result.final_tape.strip("B") or "0"

    # ── Kabul: doğru binary çevrim ──────────────────────────────────
    def test_3_to_11(self):
        """111 (3) → '11'"""
        r = self.tm.run("111", max_steps=500)
        assert r.accepted is True
        assert self._binary(r) == "11"

    def test_5_to_101(self):
        """11111 (5) → '101'"""
        r = self.tm.run("11111", max_steps=500)
        assert r.accepted is True
        assert self._binary(r) == "101"

    def test_4_to_100(self):
        """1111 (4) → '100'"""
        r = self.tm.run("1111", max_steps=500)
        assert r.accepted is True
        assert self._binary(r) == "100"

    def test_8_to_1000(self):
        """11111111 (8) → '1000'"""
        r = self.tm.run("11111111", max_steps=2000)
        assert r.accepted is True
        assert self._binary(r) == "1000"

    # ── Kenar durum ─────────────────────────────────────────────────
    def test_bos_girdi_sifir(self):
        """Boş girdi (0) → '0'"""
        r = self.tm.run("", max_steps=50)
        assert r.accepted is True
        assert self._binary(r) == "0"

    def test_tek_1(self):
        """1 (1) → '1'"""
        r = self.tm.run("1", max_steps=100)
        assert r.accepted is True
        assert self._binary(r) == "1"

    def test_2_to_10(self):
        """11 (2) → '10'"""
        r = self.tm.run("11", max_steps=200)
        assert r.accepted is True
        assert self._binary(r) == "10"
