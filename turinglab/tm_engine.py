"""
TuringLab - Tek Şeritli Deterministik Turing Makinesi Motoru

Bu modül, YAML formatında tanımlanmış Turing makinelerini
yükleyip çalıştıran SingleTapeTM ve Tape sınıflarını içerir.
"""

from __future__ import annotations

import yaml
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Veri Yapıları
# ---------------------------------------------------------------------------

@dataclass
class Configuration:
    """Turing makinesinin tek bir anlık durumunu temsil eder.

    Attributes:
        step: Adım numarası (0'dan başlar).
        state: Makinenin o anki durumu.
        tape: Şeridin o anki tam içeriği (string olarak).
        head_position: Kafanın bulunduğu hücre indisi (0'dan başlar).
    """
    step: int
    state: str
    tape: str
    head_position: int


@dataclass
class RunResult:
    """tm.run() çağrısının sonucunu taşıyan veri sınıfı.

    Attributes:
        accepted: Makine kabul durumuna ulaştıysa True.
        reason: 'accept' | 'no_transition' | 'timeout'
        final_tape: Durduğundaki şerit içeriği.
        steps: Toplam kaç adım atıldığı.
        history: Her adımın Configuration kaydı (ilk durum dahil).
    """
    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: list[Configuration] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Tape
# ---------------------------------------------------------------------------

class Tape:
    """Turing makinesi şeridini temsil eden sınıf.

    İç olarak dict[int, str] (sparse representation) kullanır;
    bu sayede sola/sağa sonsuz genişleme Python string sınırlarından
    bağımsız çalışır ve negatif indis tuzağından kaçınılır.

    Args:
        input_string: Şeride ilk yazılacak girdi.
        blank: Boş hücre sembolü (varsayılan 'B').
    """

    def __init__(self, input_string: str, blank: str = "B") -> None:
        self.blank = blank
        self._cells: dict[int, str] = {}
        for i, ch in enumerate(input_string):
            self._cells[i] = ch

    def read(self, position: int) -> str:
        """Verilen pozisyondaki sembolü döner; boş hücre için blank döner."""
        return self._cells.get(position, self.blank)

    def write(self, position: int, symbol: str) -> None:
        """Verilen pozisyona sembol yazar."""
        self._cells[position] = symbol

    def to_string(self, padding: int = 2) -> str:
        """Şeridi okunabilir bir string olarak döner.

        Kullanılan en küçük ve en büyük indis etrafına padding kadar
        boş sembol ekler.

        Args:
            padding: Her iki uca eklenen ekstra boş hücre sayısı.

        Returns:
            Şeridin string temsili.
        """
        if not self._cells:
            return self.blank * padding

        lo = min(self._cells) - padding
        hi = max(self._cells) + padding
        return "".join(self.read(i) for i in range(lo, hi + 1))

    def to_string_with_head(self, head: int) -> str:
        """Kafanın bulunduğu sembolü köşeli parantez içine alarak döner.

        Örnek: 'B[1]01B' — kafa 1. pozisyonda.

        Args:
            head: Kafanın konumu.

        Returns:
            Kafanın işaretlendiği şerit string'i.
        """
        if not self._cells and head == 0:
            lo, hi = 0, 0
        elif self._cells:
            lo = min(min(self._cells), head)
            hi = max(max(self._cells), head)
        else:
            lo = hi = head

        parts = []
        for i in range(lo, hi + 1):
            sym = self.read(i)
            if i == head:
                parts.append(f"[{sym}]")
            else:
                parts.append(sym)
        return "".join(parts)

    def snapshot(self) -> str:
        """Geçerli şerit içeriğini (sparse boşluklar dahil) döner."""
        return self.to_string(padding=0)


# ---------------------------------------------------------------------------
# SingleTapeTM
# ---------------------------------------------------------------------------

class SingleTapeTM:
    """Deterministik tek-şeritli Turing makinesini yükleyen ve çalıştıran sınıf.

    Doğrudan örneklemek yerine from_yaml() sınıf metodunu kullanın.

    Args:
        spec: YAML'dan yüklenen makine tanımı sözlüğü.

    Raises:
        ValueError: Zorunlu alan eksikse veya geçersiz değer varsa.
    """

    def __init__(self, spec: dict) -> None:
        self._validate_spec(spec)

        self.name: str = spec["name"]
        self.description: str = spec.get("description", "")
        self.states: set[str] = set(spec["states"])
        self.input_alphabet: set[str] = set(spec["input_alphabet"])
        self.tape_alphabet: set[str] = set(spec["tape_alphabet"])
        self.blank: str = spec["blank"]
        self.start_state: str = spec["start_state"]
        self.accept_states: set[str] = set(spec["accept_states"])
        self.reject_states: set[str] = set(spec.get("reject_states", []))

        # δ: (durum, okunan) → (sonraki_durum, yazılacak, hareket)
        self._delta: dict[tuple[str, str], tuple[str, str, str]] = {}
        for t in spec["transitions"]:
            key = (t["state"], t["read"])
            val = (t["next"], t["write"], t["move"].upper())
            self._delta[key] = val

    # ------------------------------------------------------------------
    # Kurulum
    # ------------------------------------------------------------------

    @classmethod
    def from_yaml(cls, path: str) -> "SingleTapeTM":
        """YAML dosyasından Turing makinesi yükler.

        Args:
            path: YAML dosyasının yolu.

        Returns:
            Yeni bir SingleTapeTM örneği.

        Raises:
            ValueError: Dosya geçersiz veya eksik alan içeriyorsa.
            FileNotFoundError: Dosya bulunamazsa.
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                spec = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            raise ValueError(f"YAML ayrıştırma hatası ({path}): {exc}") from exc

        if not isinstance(spec, dict):
            raise ValueError(f"Geçersiz YAML formatı: kök eleman dict olmalı ({path})")

        return cls(spec)

    # ------------------------------------------------------------------
    # Çalıştırma
    # ------------------------------------------------------------------

    def run(
        self,
        input_string: str,
        max_steps: int = 10_000,
        verbose: bool = False,
    ) -> RunResult:
        """Turing makinesini verilen girdi üzerinde çalıştırır.

        Args:
            input_string: Şeride yazılacak başlangıç girdisi.
            max_steps: İzin verilen maksimum adım sayısı.
            verbose: True ise her adımı stdout'a basar.

        Returns:
            RunResult nesnesi — sonuç, geçmiş ve şerit bilgilerini içerir.
        """
        tape = Tape(input_string, blank=self.blank)
        state = self.start_state
        head = 0
        history: list[Configuration] = []

        def snapshot_config(step: int) -> Configuration:
            return Configuration(
                step=step,
                state=state,
                tape=tape.snapshot(),
                head_position=head,
            )

        def verbose_print(step: int, move: Optional[str] = None) -> None:
            tape_repr = tape.to_string_with_head(head)
            move_str = move if move else "-"
            print(f"Adım {step:>4} | Durum: {state:<12} | Şerit: {tape_repr} | Hareket: {move_str}")

        # İlk konfigürasyonu kaydet
        history.append(snapshot_config(0))
        if verbose:
            verbose_print(0)

        for step in range(1, max_steps + 1):
            # Kabul durumu kontrolü
            if state in self.accept_states:
                return RunResult(
                    accepted=True,
                    reason="accept",
                    final_tape=tape.snapshot(),
                    steps=step - 1,
                    history=history,
                )

            # Ret durumu kontrolü
            if state in self.reject_states:
                return RunResult(
                    accepted=False,
                    reason="reject",
                    final_tape=tape.snapshot(),
                    steps=step - 1,
                    history=history,
                )

            # Geçerli sembolü oku
            symbol = tape.read(head)

            # δ tablosuna bak
            transition = self._delta.get((state, symbol))
            if transition is None:
                return RunResult(
                    accepted=False,
                    reason="no_transition",
                    final_tape=tape.snapshot(),
                    steps=step - 1,
                    history=history,
                )

            next_state, write_symbol, move = transition

            # Şeride yaz ve kafayı hareket ettir
            tape.write(head, write_symbol)
            state = next_state

            if move == "R":
                head += 1
            elif move == "L":
                head -= 1
                # Not: Sparse dict negatif indisleri destekler.
                # Sola taşmaya izin veriyoruz — makineler ihtiyaç duyabilir.
                # README'de bu davranış belgelenmiştir.
            # 'S' (Stay) hareketi de desteklenir

            # Konfigürasyonu kaydet
            history.append(snapshot_config(step))
            if verbose:
                verbose_print(step, move)

            # Adım sonunda kabul durumu kontrolü (son geçişten sonra)
            if state in self.accept_states:
                history.append(snapshot_config(step))  # son durumu da kaydet
                if verbose:
                    verbose_print(step, "-")
                return RunResult(
                    accepted=True,
                    reason="accept",
                    final_tape=tape.snapshot(),
                    steps=step,
                    history=history,
                )

            if state in self.reject_states:
                return RunResult(
                    accepted=False,
                    reason="reject",
                    final_tape=tape.snapshot(),
                    steps=step,
                    history=history,
                )

        # max_steps aşıldı
        return RunResult(
            accepted=False,
            reason="timeout",
            final_tape=tape.snapshot(),
            steps=max_steps,
            history=history,
        )

    # ------------------------------------------------------------------
    # Yardımcı
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_spec(spec: dict) -> None:
        """YAML spesifikasyonunu doğrular.

        Args:
            spec: Doğrulanacak sözlük.

        Raises:
            ValueError: Zorunlu alan eksikse veya tutarsız değer varsa.
        """
        required_fields = [
            "name", "states", "input_alphabet", "tape_alphabet",
            "blank", "start_state", "accept_states", "transitions",
        ]
        for field_name in required_fields:
            if field_name not in spec:
                raise ValueError(f"Zorunlu alan eksik: '{field_name}'")

        if spec["blank"] not in spec["tape_alphabet"]:
            raise ValueError(
                f"blank sembolü '{spec['blank']}' tape_alphabet içinde olmalı"
            )

        if spec["start_state"] not in spec["states"]:
            raise ValueError(
                f"start_state '{spec['start_state']}' states listesinde yok"
            )

        for s in spec["accept_states"]:
            if s not in spec["states"]:
                raise ValueError(f"accept_state '{s}' states listesinde yok")

        valid_moves = {"R", "L", "S"}
        for i, t in enumerate(spec["transitions"]):
            for key in ("state", "read", "next", "write", "move"):
                if key not in t:
                    raise ValueError(f"transitions[{i}]: '{key}' alanı eksik")
            if t["move"].upper() not in valid_moves:
                raise ValueError(
                    f"transitions[{i}]: geçersiz hareket '{t['move']}' — R/L/S olmalı"
                )

    def __repr__(self) -> str:
        return (
            f"SingleTapeTM(name={self.name!r}, "
            f"states={len(self.states)}, "
            f"transitions={len(self._delta)})"
        )
