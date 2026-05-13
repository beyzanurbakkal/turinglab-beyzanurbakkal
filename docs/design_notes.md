# [cite_start]Bölüm 2: Tasarım Atölyesi Notları [cite: 174, 203]

## [cite_start]TM-1: Unary to Binary (13 Mayıs 2026) [cite: 179]

### [cite_start]1. Strateji ve Algoritma [cite: 211]
[cite_start]Bu makine, tekli (unary) sayı sistemindeki bir girdiyi ikili (binary) sisteme çevirmek için tasarlanmıştır[cite: 179, 181]. [cite_start]Temel strateji, şeritteki her '1' karakterini geçici bir sembolle (X) işaretleyip, şeridin sonuna giderek ikili sayacı bir artırmak üzerinedir[cite: 182, 198].

### [cite_start]2. Karşılaşılan Zorluklar ve Çözümler [cite: 215]
- [cite_start]**Sonsuz Döngü:** İlk denemelerimde kafa sola dönerken başlangıç noktasını kaçırıyordu[cite: 215]. Bunu çözmek için en başa bir işaretleyici koyma mantığını geliştirdim.
- **Paket Hataları:** `__init__.py` dosyasındaki import yollarında Pylance hataları aldım. Relative import kullanarak bu sorunu çözdüm.

### [cite_start]3. Şerit Alfabesi Seçimi [cite: 213]
[cite_start]Girdiyi bozmamak ve yerimizi kaybetmemek için `X` işaretleyicisini ve boşlukları temsil etmek için `B` sembolünü kullandım[cite: 182, 99].