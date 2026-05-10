"""
tests/test_tm_engine.py

TuringLab TM Motoru Test Paketi
--------------------------------
Ödev gereksinimi: en az 8 test fonksiyonu,
3 farklı TM × 5'er girdi, timeout, hatalı YAML ve verbose modu testleri.
"""

import io
import os
import sys
import tempfile
import pytest

# Proje kökünü path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from turinglab import SingleTapeTM, RunResult, Configuration, Tape

# ---------------------------------------------------------------------------
# Sabitler — YAML yolları
# ---------------------------------------------------------------------------
MACHINES_DIR = os.path.join(os.path.dirname(__file__), "..", "machines")

def machine_path(name: str) -> str:
    return os.path.join(MACHINES_DIR, name)


# ===========================================================================
# TEST 1: YAML yükleme — geçerli makine
# ===========================================================================
class TestYAMLLoading:

    def test_gecerli_yaml_yuklenir(self):
        """Geçerli bir YAML dosyası hatasız yüklenmeli."""
        tm = SingleTapeTM.from_yaml(machine_path("binary_increment.yaml"))
        assert tm.name == "binary_increment"
        assert "q0" in tm.states
        assert tm.blank == "B"

    def test_eksik_alan_value_error(self):
        """Zorunlu alan (states) eksik YAML → ValueError fırlatmalı."""
        bad_yaml = """
name: "kötü_makine"
input_alphabet: ["0"]
tape_alphabet: ["0", "B"]
blank: "B"
start_state: q0
accept_states: [q_accept]
transitions: []
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml",
                                         delete=False, encoding="utf-8") as f:
            f.write(bad_yaml)
            tmp_path = f.name

        try:
            with pytest.raises(ValueError, match="states"):
                SingleTapeTM.from_yaml(tmp_path)
        finally:
            os.unlink(tmp_path)

    def test_bozuk_yaml_value_error(self):
        """Ayrıştırılamayan YAML içeriği → ValueError fırlatmalı."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml",
                                         delete=False, encoding="utf-8") as f:
            f.write("{bozuk: [yaml: content")
            tmp_path = f.name

        try:
            with pytest.raises(ValueError):
                SingleTapeTM.from_yaml(tmp_path)
        finally:
            os.unlink(tmp_path)

    def test_blank_tape_alphabet_disinda_hata(self):
        """blank sembolü tape_alphabet'te yoksa ValueError fırlatmalı."""
        bad_yaml = """
name: "test"
states: [q0, q_accept]
input_alphabet: ["0"]
tape_alphabet: ["0", "1"]
blank: "B"
start_state: q0
accept_states: [q_accept]
transitions: []
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml",
                                         delete=False, encoding="utf-8") as f:
            f.write(bad_yaml)
            tmp_path = f.name

        try:
            with pytest.raises(ValueError, match="blank"):
                SingleTapeTM.from_yaml(tmp_path)
        finally:
            os.unlink(tmp_path)


# ===========================================================================
# TEST 2: binary_increment — 5 farklı girdi
# ===========================================================================
class TestBinaryIncrement:
    """binary_increment.yaml: ikili sayıyı bir artırır."""

    @pytest.fixture(autouse=True)
    def load_tm(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("binary_increment.yaml"))

    def test_1011_to_1100(self):
        """1011 (11) + 1 = 1100 (12)"""
        result = self.tm.run("1011", max_steps=500)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "1100"

    def test_0_to_1(self):
        """0 + 1 = 1"""
        result = self.tm.run("0", max_steps=100)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "1"

    def test_1111_to_10000(self):
        """1111 (15) + 1 = 10000 (16) — carry zinciri"""
        result = self.tm.run("1111", max_steps=500)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "10000"

    def test_100_to_101(self):
        """100 (4) + 1 = 101 (5)"""
        result = self.tm.run("100", max_steps=200)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "101"

    def test_1_to_10(self):
        """1 + 1 = 10 (binary)"""
        result = self.tm.run("1", max_steps=100)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "10"


# ===========================================================================
# TEST 3: unary_increment — 5 farklı girdi
# ===========================================================================
class TestUnaryIncrement:
    """unary_increment.yaml: tekli sayıyı bir artırır."""

    @pytest.fixture(autouse=True)
    def load_tm(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("unary_increment.yaml"))

    def test_uc_to_dort(self):
        """111 → 1111"""
        result = self.tm.run("111", max_steps=100)
        assert result.accepted is True
        assert result.final_tape.strip("B").count("1") == 4

    def test_bir_to_iki(self):
        """1 → 11"""
        result = self.tm.run("1", max_steps=50)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "11"

    def test_bes_to_alti(self):
        """11111 → 111111"""
        result = self.tm.run("11111", max_steps=100)
        assert result.accepted is True
        assert result.final_tape.strip("B").count("1") == 6

    def test_sifir_unary(self):
        """Boş girdi (0 sayısı) → 1"""
        result = self.tm.run("", max_steps=50)
        assert result.accepted is True
        assert result.final_tape.strip("B") == "1"

    def test_on_to_onbir(self):
        """10 tane 1 → 11 tane 1"""
        result = self.tm.run("1" * 10, max_steps=200)
        assert result.accepted is True
        assert result.final_tape.strip("B").count("1") == 11


# ===========================================================================
# TEST 4: even_a — 5 farklı girdi (kabul + ret + kenar)
# ===========================================================================
class TestEvenA:
    """even_a.yaml: çift sayıda 'a' içeren dizgileri kabul eder."""

    @pytest.fixture(autouse=True)
    def load_tm(self):
        self.tm = SingleTapeTM.from_yaml(machine_path("even_a.yaml"))

    def test_aa_kabul(self):
        """İki 'a' → kabul (çift)."""
        result = self.tm.run("aa", max_steps=100)
        assert result.accepted is True

    def test_bab_kabul(self):
        """'bab' → iki 'a' yok, iki... hayır bir 'a' var. Düzeltme: 'baab' → kabul."""
        result = self.tm.run("baab", max_steps=100)
        assert result.accepted is True

    def test_tek_a_ret(self):
        """Tek 'a' → ret (tek sayı)."""
        result = self.tm.run("a", max_steps=100)
        assert result.accepted is False

    def test_uc_a_ret(self):
        """aaa → ret (tek sayı)."""
        result = self.tm.run("aaa", max_steps=100)
        assert result.accepted is False

    def test_bos_girdi_kabul(self):
        """Boş girdi → 0 tane 'a' → çift → kabul."""
        result = self.tm.run("", max_steps=50)
        assert result.accepted is True


# ===========================================================================
# TEST 5: Timeout
# ===========================================================================
class TestTimeout:

    def test_sonsuz_dongu_timeout(self):
        """Sonsuz döngüye giren bir TM max_steps'te durmalı."""
        # Sonsuz döngü makinesi: sürekli sağa gider
        loop_yaml = """
name: "sonsuz_dongu"
description: "Sonsuz döngü testi"
states: [q0]
input_alphabet: ["0"]
tape_alphabet: ["0", "B"]
blank: "B"
start_state: q0
accept_states: []
reject_states: []
transitions:
  - {state: q0, read: "0", next: q0, write: "0", move: R}
  - {state: q0, read: "B", next: q0, write: "B", move: R}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml",
                                         delete=False, encoding="utf-8") as f:
            f.write(loop_yaml)
            tmp_path = f.name

        try:
            tm = SingleTapeTM.from_yaml(tmp_path)
            result = tm.run("0", max_steps=50)
            assert result.accepted is False
            assert result.reason == "timeout"
            assert result.steps == 50
        finally:
            os.unlink(tmp_path)


# ===========================================================================
# TEST 6: History kaydı
# ===========================================================================
class TestHistory:

    def test_history_ilk_durum_kaydedilir(self):
        """History'nin ilk elemanı başlangıç konfigürasyonu olmalı."""
        tm = SingleTapeTM.from_yaml(machine_path("unary_increment.yaml"))
        result = tm.run("1", max_steps=50)
        assert len(result.history) > 0
        assert result.history[0].step == 0
        assert result.history[0].state == tm.start_state

    def test_history_configuration_alanlari(self):
        """Her Configuration: step, state, tape, head_position içermeli."""
        tm = SingleTapeTM.from_yaml(machine_path("even_a.yaml"))
        result = tm.run("aa", max_steps=100)
        for config in result.history:
            assert isinstance(config, Configuration)
            assert isinstance(config.step, int)
            assert isinstance(config.state, str)
            assert isinstance(config.tape, str)
            assert isinstance(config.head_position, int)

    def test_history_adim_sayisi_tutarli(self):
        """result.steps ile history uzunluğu tutarlı olmalı."""
        tm = SingleTapeTM.from_yaml(machine_path("binary_increment.yaml"))
        result = tm.run("1011", max_steps=500)
        # history en az steps kadar eleman içermeli
        assert len(result.history) >= result.steps


# ===========================================================================
# TEST 7: Verbose modu
# ===========================================================================
class TestVerboseMode:

    def test_verbose_cikti_adim_iceriyor(self, capsys):
        """verbose=True → stdout'a 'Adım' içeren satırlar basılmalı."""
        tm = SingleTapeTM.from_yaml(machine_path("unary_increment.yaml"))
        tm.run("11", max_steps=50, verbose=True)
        captured = capsys.readouterr()
        assert "Adım" in captured.out

    def test_verbose_durum_iceriyor(self, capsys):
        """verbose=True → stdout'ta durum adı görünmeli."""
        tm = SingleTapeTM.from_yaml(machine_path("even_a.yaml"))
        tm.run("aa", max_steps=100, verbose=True)
        captured = capsys.readouterr()
        assert "Durum" in captured.out

    def test_verbose_false_sessiz(self, capsys):
        """verbose=False → stdout'ta hiçbir şey basılmamalı."""
        tm = SingleTapeTM.from_yaml(machine_path("binary_increment.yaml"))
        tm.run("101", max_steps=200, verbose=False)
        captured = capsys.readouterr()
        assert captured.out == ""


# ===========================================================================
# TEST 8: Kenar durumlar ve RunResult alanları
# ===========================================================================
class TestEdgeCasesAndRunResult:

    def test_no_transition_reason(self):
        """Geçerli δ kuralı yoksa reason='no_transition' olmalı."""
        # Sadece '0' biliyor, '1' görünce takılır
        stuck_yaml = """
name: "takili"
description: "Sadece 0 geçişi var"
states: [q0, q_accept]
input_alphabet: ["0", "1"]
tape_alphabet: ["0", "1", "B"]
blank: "B"
start_state: q0
accept_states: [q_accept]
reject_states: []
transitions:
  - {state: q0, read: "0", next: q0,       write: "0", move: R}
  - {state: q0, read: "B", next: q_accept, write: "B", move: R}
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml",
                                         delete=False, encoding="utf-8") as f:
            f.write(stuck_yaml)
            tmp_path = f.name

        try:
            tm = SingleTapeTM.from_yaml(tmp_path)
            result = tm.run("01", max_steps=100)
            assert result.accepted is False
            assert result.reason == "no_transition"
        finally:
            os.unlink(tmp_path)

    def test_result_alanlari_tamam(self):
        """RunResult: accepted, reason, final_tape, steps, history alanları var."""
        tm = SingleTapeTM.from_yaml(machine_path("even_a.yaml"))
        result = tm.run("aa", max_steps=100)
        assert hasattr(result, "accepted")
        assert hasattr(result, "reason")
        assert hasattr(result, "final_tape")
        assert hasattr(result, "steps")
        assert hasattr(result, "history")

    def test_bos_girdi_sonucu(self):
        """Boş girdi ile TM çalışabilmeli, hata fırlatmamalı."""
        tm = SingleTapeTM.from_yaml(machine_path("even_a.yaml"))
        result = tm.run("", max_steps=50)
        # even_a: boş girdi → 0 'a' → çift → kabul
        assert result.accepted is True

    def test_final_tape_string(self):
        """final_tape bir string olmalı."""
        tm = SingleTapeTM.from_yaml(machine_path("binary_increment.yaml"))
        result = tm.run("1", max_steps=100)
        assert isinstance(result.final_tape, str)
