# TuringLab — Tasarım Notları

Bu dosya her TM için tasarım sürecini, kararları ve karşılaşılan zorlukları belgeler.

---

## TM-1: Unary → Binary Çevirici (`unary_to_binary.yaml`)

### 1. Strateji
Makine, binary sayacı şerit **başında** tutar; unary bölgesi ise '#' ayracının sağında yer alır. Her turda unary bölgesinden işaretlenmemiş bir '1' bulunur, X ile işaretlenir ve binary sayacı 1 artırılır. Bu işlem unary bölgesindeki tüm '1'ler tükenene kadar tekrar eder. Son adımda '#' ayracı ve X'ler temizlenerek yalnızca binary sonuç şeritte kalır.

### 2. Durum Sayısı
Toplam **9 durum** kullanıldı: `q_init`, `q_place_sep`, `q_place_zero`, `q_find1`, `q_mark1`, `q_inc`, `q_carry`, `q_done`, `q_accept`. Daha az durum mümkün olabilirdi — örneğin `q_place_sep` ve `q_place_zero` tek bir durumda birleştirilebilir. Ancak okunabilirlik ve hata ayıklama kolaylığı için ayrı tutuldu.

### 3. Şerit Alfabesi Seçimi
`{1, 0, B, X, #}` seçildi. `X` işaretleyici olarak unary bölgesindeki ziyaret edilen hücreleri gösterir. `#` ise binary ve unary bölgelerini ayırır. Alternatif olarak tek bölge kullanılabilirdi fakat bu, kafanın nerede olduğunu takip etmeyi çok zorlaştırırdı.

### 4. Karmaşıklık
Girdi uzunluğu n için her '1' işaretlemesi, binary sayacını güncellemek amacıyla şerit üzerinde O(log n) adım gerektirir (binary sayacın genişliği log n'dir). Toplamda **O(n log n)** adım gerekir.

### 5. Hata Ayıklama Hikayesi
İlk tasarımda "tekrarlı ikiye bölme" stratejisi denendi: her turda unary'i ikiye bölerek LSB'yi bulmak. Ancak X'lerin silinmesiyle oluşan boşluklar (`B` hücreleri) unary bölgesini parçaladı; `q_even`/`q_odd` durumları bu boşluklarda geçiş tanımlamadığı için `no_transition` hatası aldı. Üç farklı yaklaşım sonrasında "binary sayaç" fikrine geçildi — unary'den her '1' için sayacı artırmak çok daha temiz ve hatasız çalıştı. Verbose mod çıktısını inceleyerek hangi durumda takıldığımızı bulmak kritik öneme sahip oldu.

---

## TM-2: İki İkili Sayıyı Karşılaştıran TM

*(15 Mayıs'ta eklenecek)*

---

## TM-3: Dizgi Kopyalayıcı

*(15-16 Mayıs'ta eklenecek)*

---

## TM-4: Parantez Denge Kontrolü

*(17 Mayıs'ta eklenecek)*
