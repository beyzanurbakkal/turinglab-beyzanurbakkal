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
        return result.final_tape.strip("B") or "0"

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


# ===========================================================================
# TM-2: İki İkili Sayıyı Karşılaştırma
# ===========================================================================
class TestBinaryCompare:
    """binary_compare.yaml — A#B formatında, A > B ise kabul"""

    @pytest.fixture(autouse=True)
    def load(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("binary_compare.yaml"))

    def test_12_buyuk_11(self):
        """1100 > 1011 (12 > 11) → kabul"""
        r = self.tm.run("1100#1011", max_steps=1000)
        assert r.accepted is True

    def test_15_buyuk_1(self):
        """1111 > 0001 (15 > 1) → kabul, farklı uzunluk"""
        r = self.tm.run("1111#0001", max_steps=1000)
        assert r.accepted is True

    def test_1_buyuk_0(self):
        """1 > 0 → kabul"""
        r = self.tm.run("1#0", max_steps=200)
        assert r.accepted is True

    def test_11_kucuk_12(self):
        """1011 < 1100 (11 < 12) → ret"""
        r = self.tm.run("1011#1100", max_steps=1000)
        assert r.accepted is False

    def test_esit_ret(self):
        """1010 == 1010 → ret (eşit)"""
        r = self.tm.run("1010#1010", max_steps=1000)
        assert r.accepted is False

    def test_0_kucuk_1(self):
        """0 < 1 → ret, tek bit"""
        r = self.tm.run("0#1", max_steps=200)
        assert r.accepted is False

    def test_uzun_kisa(self):
        """1#10 → 1 < 2 → ret, B daha uzun"""
        r = self.tm.run("1#10", max_steps=200)
        assert r.accepted is False


# ===========================================================================
# TM-3: Dizgi Kopyalayıcı
# ===========================================================================
class TestStringCopy:
    """string_copy.yaml — abba → abba#abba"""

    @pytest.fixture(autouse=True)
    def load(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("string_copy.yaml"))

    def _tape(self, result):
        return result.final_tape.strip("B")

    def test_abba_kopyala(self):
        """abba → abba#abba"""
        r = self.tm.run("abba", max_steps=2000)
        assert r.accepted is True
        assert self._tape(r) == "abba#abba"

    def test_ab_kopyala(self):
        """ab → ab#ab"""
        r = self.tm.run("ab", max_steps=500)
        assert r.accepted is True
        assert self._tape(r) == "ab#ab"

    def test_tek_a_kopyala(self):
        """a → a#a"""
        r = self.tm.run("a", max_steps=200)
        assert r.accepted is True
        assert self._tape(r) == "a#a"

    def test_tek_b_kopyala(self):
        """b → b#b"""
        r = self.tm.run("b", max_steps=200)
        assert r.accepted is True
        assert self._tape(r) == "b#b"

    def test_aabb_kopyala(self):
        """aabb → aabb#aabb"""
        r = self.tm.run("aabb", max_steps=2000)
        assert r.accepted is True
        assert self._tape(r) == "aabb#aabb"

    def test_bos_girdi(self):
        """Boş girdi → kabul (kopya yok)"""
        r = self.tm.run("", max_steps=50)
        assert r.accepted is True

    def test_ba_kopyala(self):
        """ba → ba#ba"""
        r = self.tm.run("ba", max_steps=500)
        assert r.accepted is True
        assert self._tape(r) == "ba#ba"

        
# ===========================================================================
# TM-4: Parantez Denge Kontrolü (Öğrenci Seçimi)
# ===========================================================================
class TestParenBalance:
    """student_choice.yaml — parantezler dengeli mi?"""

    @pytest.fixture(autouse=True)
    def load(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("student_choice.yaml"))

    def test_basit_kabul(self):
        """() → kabul"""
        r = self.tm.run("()", max_steps=200)
        assert r.accepted is True

    def test_ic_ice_kabul(self):
        """(()()) → kabul"""
        r = self.tm.run("(()())", max_steps=500)
        assert r.accepted is True

    def test_tek_acik_ret(self):
        """( → ret, kapanış yok"""
        r = self.tm.run("(", max_steps=200)
        assert r.accepted is False

    def test_kapanis_once_ret(self):
        """) → ret, açılış yok"""
        r = self.tm.run(")", max_steps=200)
        assert r.accepted is False

    def test_eksik_kapanis_ret(self):
        """(() → ret"""
        r = self.tm.run("(()", max_steps=200)
        assert r.accepted is False

    def test_bos_girdi_kabul(self):
        """Boş girdi → kabul (0 parantez dengeli)"""
        r = self.tm.run("", max_steps=50)
        assert r.accepted is True

    def test_cift_kabul(self):
        """()() → kabul"""
        r = self.tm.run("()()", max_steps=300)
        assert r.accepted is True

