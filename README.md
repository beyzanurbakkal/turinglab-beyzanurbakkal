# TuringLab

**Hesaplama Kuramı · Final Ödevi — Selçuk Üniversitesi Bilgisayar Mühendisliği**

**YouTube Video Linki:**
https://www.youtube.com/watch?v=rtRQ64GbKbs


Deterministik tek-şeritli Turing makinelerini YAML formatında tanımlayıp
Python'da çalıştıran sıfırdan yazılmış bir simülasyon motoru.

---

## Kurulum

```bash
git clone https://github.com/beyzanurbakkal/turinglab-beyzanurbakkal
cd turinglab-beyzanurbakkal
pip install -r requirements.txt
```

## Hızlı Başlangıç

```python
from turinglab import SingleTapeTM

# Makineyi yükle
tm = SingleTapeTM.from_yaml("machines/binary_increment.yaml")

# Çalıştır
result = tm.run(input_string="1011", max_steps=1000, verbose=False)

print(result.accepted)     # True
print(result.reason)       # 'accept'
print(result.final_tape.strip("B"))  # '1100'
print(result.steps)        # toplam adım sayısı

# Tek bir adımı incele
config = result.history[5]
print(config.state, config.tape, config.head_position)
```

### Verbose Mod

```python
tm.run("1011", max_steps=1000, verbose=True)
```

Örnek çıktı:

```
Adım    0 | Durum: q0           | Şerit: [1]011 | Hareket: -
Adım    1 | Durum: q0           | Şerit: 1[0]11 | Hareket: R
Adım    2 | Durum: q0           | Şerit: 10[1]1 | Hareket: R
...
```

## Testleri Çalıştırma

```bash
pytest tests/ -v
```

## Proje Yapısı

```
turinglab/
├── README.md
├── REPORT.md               # (Bölüm 3 - yakında)
├── requirements.txt
├── .gitignore
├── turinglab/
│   ├── __init__.py
│   └── tm_engine.py        # Ana motor: Tape, SingleTapeTM, RunResult
├── machines/
│   ├── binary_increment.yaml
│   ├── unary_increment.yaml
│   ├── even_a.yaml
│   └── binary_palindrome.yaml
├── tests/
│   └── test_tm_engine.py
└── docs/
```

## YAML Makine Formatı

```yaml
name: "ornek_makine"
description: "Açıklama"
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
```

## Hata Durumları

| Durum | `reason` | `accepted` |
|---|---|---|
| Kabul durumuna ulaşıldı | `accept` | `True` |
| Geçerli δ kuralı yok | `no_transition` | `False` |
| `max_steps` aşıldı | `timeout` | `False` |
| Kafa sola taştı | `head_underflow` | `False` |

---

# TuringLab - Hesaplama Kuramı Final Ödevi

**Öğrenci Bilgileri:**
* **Ad Soyad:** Beyza Nur Bakkal
* **Okul No:** 233301028
* **Üniversite:** Selçuk Üniversitesi
* **Fakülte:** Teknoloji Fakültesi
* **Bölüm:** Bilgisayar Mühendisliği (3. Sınıf)
