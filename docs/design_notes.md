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

## TM-2: İki İkili Sayıyı Karşılaştıran TM (`binary_compare.yaml`)

### 1. Strateji
Şerit `A#B` formatında gelir. Makine iki aşamada çalışır. Önce A ve B'nin uzunluklarını karşılaştırır: daha uzun olan sayı daha büyüktür (önde sıfır olmadığı varsayılır). Uzunluklar eşitse soldan sağa (MSB'den LSB'ye) bit bit karşılaştırılır. A'nın her biti X ile, B'nin karşılık gelen biti Y ile işaretlenir. İlk farklı bit çiftinde karar verilir: A'nın biti 1, B'ninkı 0 ise A büyüktür (kabul). Tüm bitler eşitse ret döner.

### 2. Durum Sayısı
Toplam **12 durum** kullanıldı. `q_got0`/`q_got1` A'dan hangi bitin alındığını taşır; `q_cmp0`/`q_cmp1` B tarafında karşılaştırma yapar; `q_Agt`/`q_Bgt` kararı şerit başına kadar geri taşır. Daha az durumla da yazılabilirdi ancak her rol için ayrı durum okunabilirliği artırdı.

### 3. Şerit Alfabesi Seçimi
`{0, 1, #, B, X, Y}` kullanıldı. `X` A tarafındaki işlenmiş bitleri, `Y` B tarafındaki işlenmiş bitleri işaretler. Bu sayede hangi bitin karşılaştırıldığı takip edilebilir. Tek bir işaretçi sembolü yetseydi A ve B taraflarını ayırt etmek için ek durumlara ihtiyaç duyulurdu.

### 4. Karmaşıklık
A ve B n bit uzunluğundaysa her bit turu için kafa ~2n adım gider (A'dan # a, #'den B'ye). Toplam **O(n²)** adım gerekir. Ödev kitabındaki pedagojik notta belirtildiği gibi çok-şeritli TM bu işlemi O(n)'e indirebilirdi.

### 5. Hata Ayıklama Hikayesi
İlk tasarımda farklı uzunluktaki sayıları karşılaştırırken hata oluştu. `1111#0001` (15 > 1) testinde makine B tarafında Y ile işaretli bitleri atladıktan sonra B'nin boş (`B`) olduğunu görmesi gerekiyordu; ancak bu durum için geçiş tanımlanmamıştı. `q_cmp0` ve `q_cmp1` durumlarına `read: "B" → q_accept` geçişi eklenerek düzeltildi. Verbose mod çıktısı bu hatayı bulmayı kolaylaştırdı.

---
## TM-3: Dizgi Kopyalayıcı (`string_copy.yaml`)

### 1. Strateji
Şerit iki bölgeye ayrılır: [orijinal] # [kopya]. Her turda orijinal bölgedeki en sol işaretlenmemiş karakter alınır: 'a' ise A, 'b' ise C ile işaretlenir. Ardından '#' ayracının sağ tarafına gidilip aynı karakter eklenir. Tüm karakterler işaretlenince başa dönülür ve A→a, C→b geri çevrilerek makine kabul eder.

### 2. Durum Sayısı
Toplam **11 durum** kullanıldı. `q_carry_a` ve `q_carry_b` taşınan karakteri (a mı b mi) ayrı tutar; bu sayede '#' sonrasında doğru karakteri yazmak için ekstra sembole gerek kalmaz. Daha az durumla yazılabilirdi ancak okunabilirlik için ayrı tutuldu.

### 3. Şerit Alfabesi Seçimi
`{a, b, B, #, A, C}` kullanıldı. `A` işaretli 'a', `C` işaretli 'b' anlamına gelir. 'B' harfi hem blank hem işaretli 'b' için kullanılamazdı — çakışma olurdu. Bu yüzden 'b' için `C` seçildi. `#` ise orijinal ve kopya bölgelerini ayırır.

### 4. Karmaşıklık
n uzunluğunda girdi için her karakter turu ~2n adım gerektirir (baştan sona ve geri). n tur yapıldığından toplam **O(n²)** adım gerekir.

### 5. Hata Ayıklama Hikayesi
İlk versiyonda `q_restore` durumu sadece sağa doğru çalışıyordu — orijinal bölgedeki A ve C'leri geri çevirmiyordu, yalnızca '#' sağındaki kopya bölgesini tarıyordu. Verbose mod çıktısında `ACCA#abba` gibi sonuçlar görülünce sorun anlaşıldı. Çözüm: önce başa sar (`q_restore` sola gider), sonra sağa doğru A→a, C→b çevir (`q_restore2`), '#' görününce dur.

---

## TM-4: Parantez Denge Kontrolü (`student_choice.yaml`)

### 1. Strateji
Soldan sağa taranır. Her turda en sol işaretlenmemiş '(' bulunur, X ile işaretlenir. Ardından sağa doğru bu '('e karşılık gelen ilk ')' aranır, bulununca Y ile işaretlenir ve başa dönülür. Tüm karakterler X ve Y ile işaretlenince şerit tamamen eşleşmiş demektir → kabul. Eşleştirilemeyen ')' görülürse (yani '(' bulamadan ')' ile karşılaşılırsa) → ret. '(' kalıp ')' bulunamazsa → ret.

### 2. Durum Sayısı
Toplam **6 durum** kullanıldı: `q_find_open`, `q_find_close`, `q_rewind`, `q_check_done`, `q_accept`, `q_reject`. Bu problem için minimum denecek kadar az durum yeterli oldu — çünkü eşleştirme mantığı temiz ve tek yönlü.

### 3. Şerit Alfabesi Seçimi
`{(, ), B, X, Y}` kullanıldı. `X` işaretli '(' için, `Y` işaretli ')' için. İki ayrı sembol kullanmak, eşleşmiş çiftleri takip etmeyi kolaylaştırdı. Tek sembol kullansaydık hangi tarafın işaretlendiğini ayırt etmek zorlaşırdı.

### 4. Karmaşıklık
n karakter için her eşleştirme turu O(n) adım gerektirir ve n/2 tur yapılır. Toplam **O(n²)** adım gerekir.

### 5. Hata Ayıklama Hikayesi
İlk tasarımda `q_check_done` durumu yalnızca X ve Y'yi atlıyordu; ancak şeritte artık ')' kalıp kalmadığını kontrol etmiyordu. `())` gibi girdilerde hatalı kabul verdi. `q_check_done`'a `read: ")" → q_reject` geçişi eklenerek düzeltildi. Kenar durumları test etmek bu hatayı ortaya çıkardı.
