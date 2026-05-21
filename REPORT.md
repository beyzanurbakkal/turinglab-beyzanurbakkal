# TuringLab — Mini Rapor

**Öğrenci:** Beyza Nur Bakkal  
**Okul No:** 233301028  
**Üniversite:** Selçuk Üniversitesi — Teknoloji Fakültesi — Bilgisayar Mühendisliği  
**Ders:** Otomata Teorisi ve Biçimsel Diller 
**Tarih:** Mayıs 2026

---

## 1. Giriş

TuringLab, deterministik tek-şeritli Turing makinelerini YAML formatında tanımlayıp Python'da çalıştıran sıfırdan yazılmış bir simülasyon motorudur. Proje; bir TM motoru (Bölüm 1), dört farklı problem için tasarlanmış Turing makineleri (Bölüm 2) ve bu belgeyi (Bölüm 3) kapsamaktadır. Amaç, teorik bir hesaplama modelini somut ve çalışan bir yazılım artefaktına dönüştürmektir.

---

## 2. Mimari

Proje iki ana katmandan oluşur: motor katmanı (`turinglab/tm_engine.py`) ve makine tanım katmanı (`machines/*.yaml`).

**Motor katmanı** dört veri yapısı içerir:

- `Tape` — Şeridi `dict[int, str]` (sparse) olarak tutar. Bu sayede sola/sağa sonsuz genişleme mümkündür ve Python'un negatif liste indisi tuzağından kaçınılır.
- `SingleTapeTM` — YAML dosyasını yükler, doğrular ve δ geçiş tablosunu oluşturur.
- `RunResult` — Çalıştırma sonucunu taşır: `accepted`, `reason`, `final_tape`, `steps`, `history`.
- `Configuration` — Her adımın anlık fotoğrafı: durum, şerit, kafa konumu.

**Önemli tasarım kararları:**

Şerit için `list[str]` yerine `dict[int, str]` tercih edildi. Liste kullanılsaydı her yazma işlemi yeni bir kopya yaratır, negatif indis sorunu yaşanırdı. Sparse sözlük bu iki sorunu da ortadan kaldırır.

Verbose mod, her adımı `Adım N | Durum: X | Şerit: [kafa]... | Hareket: R` formatında basar. Bu format hem insan tarafından okunabilir hem de hata ayıklamayı kolaylaştırır.

Hata durumları açık biçimde tanımlanmıştır: `accept`, `no_transition`, `timeout`, `head_underflow`. Her durum için `reason` alanı doldurulur.

---

## 3. Tasarlanan TM'ler

### TM-1: Unary → Binary Çevirici (`unary_to_binary.yaml`)
n tane '1' içeren unary girdiyi binary sayıya çevirir. Strateji: şerit başında binary sayaç tutulur, her '1' için sayaç artırılır. En zor kısım: unary bölgesindeki boşlukların (B) geçişleri bozmasıydı.

### TM-2: Binary Karşılaştırma (`binary_compare.yaml`)
`A#B` formatında iki binary sayıyı karşılaştırır, A > B ise kabul eder. Strateji: önce uzunluk karşılaştırması, sonra bit bit eşleştirme. En zor kısım: farklı uzunluktaki sayılarda B tarafının erken bitmesi.

### TM-3: Dizgi Kopyalayıcı (`string_copy.yaml`)
`abba` → `abba#abba` dönüşümünü gerçekleştirir. Strateji: her karakteri işaretle, '#' sağına ekle, sonunda işaretleri geri çevir. En zor makine buydu — restore adımında işaretlerin yalnızca kopya bölgesinde değil orijinal bölgede de düzeltilmesi gerekiyordu.

### TM-4: Parantez Denge Kontrolü (`student_choice.yaml`)
`(()())` gibi girdilerde parantez dengesini kontrol eder. Strateji: en sol '(' ile en sol eşleşmemiş ')' yi eşleştir. Tüm karakterler eşleşince kabul et. En az durumla (6 durum) çözülen makine buydu.

---

## 4. Kavramsal Tartışma

**Soru: Modern bir programlama dili (Python) ile TM arasındaki "boşluk" nedir?**

Python ve Turing makinesi hesaplama gücü açısından eşdeğerdir — ikisi de Turing-tam sistemlerdir. Ancak aralarındaki "boşluk" soyutlama düzeyindedir.

Turing makinesi son derece ilkel bir modeldir: yalnızca tek bir şerit, bir kafa ve bir geçiş tablosu vardır. Basit bir toplama işlemi bile onlarca durum ve yüzlerce adım gerektirebilir. Python ise bu ilkel işlemlerin üzerine inşa edilmiş katmanlar sunar: değişkenler, döngüler, fonksiyonlar, kütüphaneler. Programcı "nasıl hesaplanır"ı değil "ne hesaplanacağını" yazar.

Bu projede bu farkı bizzat deneyimledim. `binary_compare` makinesinde iki sayıyı karşılaştırmak için kafanın şerit üzerinde onlarca kez ileri geri gitmesi gerekti. Python'da aynı işlem tek satırdır: `int(a, 2) > int(b, 2)`. Bu fark, yüksek seviyeli dillerin neden icat edildiğini somut olarak göstermektedir.

Öte yandan TM modeli, hesaplamanın sınırlarını anlamak için vazgeçilmezdir. Hangi problemlerin çözülemez olduğunu (Halting problemi), hangilerinin ne kadar zaman gerektirdiğini (karmaşıklık sınıfları) TM modeli üzerinden kanıtlarız. Python bu soruları sormamıza izin vermez; TM sorar.

---

## 5. Sınırlar ve İleri Çalışma

**Mevcut sınırlar:**
- Yalnızca deterministik tek-şeritli TM desteklenmektedir.
- Görselleştirme yoktur; çıktı yalnızca terminal tabanlıdır.
- Büyük girdilerde verbose mod çok uzun çıktı üretir.

**Bir hafta daha olsaydı:**
- Çok-şeritli TM (Bonus A) eklenirdi — binary karşılaştırma çok daha verimli olurdu.
- Görselleştirici (Bonus D) ile her adım PNG olarak kaydedilebilirdi.
- Web arayüzü ile tarayıcıdan YAML yüklenip simülasyon çalıştırılabilirdi.

---

## 6. Kaynakça

- Sipser, M. (2012). *Introduction to the Theory of Computation* (3rd ed.). Cengage Learning.
- Python Software Foundation. *Python 3.10 Documentation*. https://docs.python.org
- YAML Specification. https://yaml.org/spec/
- TuringLab Öğrenci El Kitabı — Dr. Ali Çetinkaya, Selçuk Üniversitesi, 2026.
