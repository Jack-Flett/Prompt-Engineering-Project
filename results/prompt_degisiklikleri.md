# Prompt değişiklik günlüğü

Promptlar yalnızca 10 geliştirme logu (`gelistirme.json`) üzerinde iyileştirildi. Test logları bu aşamada kullanılmadı. Kural değişiklikleri v2, v3 (ve v4) ile v5'in ilk promptuna birlikte uygulandı, böylece sürümler arasındaki tek fark eklenen teknik olarak kaldı.

## 1. tur: ilk sonuçlar

Tablo: `gelistirme_tur1.md`

- **v1:** Şemaya hiç uymadı (0/10). `kanit` hep liste olarak geldi, `cozum` listesi de çoğu cevapta kurala uymadı. Promptta alan türleri yazmıyordu.
- **v2:** Rol, tanımlar ve kurallar en büyük iyileşmeyi sağladı. Kategori 8/10'dan 10/10'a çıktı.
- **v3:** Örnekler bileşen adlarını iyileştirdi (6/10 → 8/10).
- **v4:** v3 ile aynı puanı aldı. Model biçime zaten uyuyordu, şema burada puanı artırmadı ama biçimi garanti ediyor.
- **v5:** Sınıflandırmada v3 ve v4'ü geçmedi.

## Yapılan değişiklikler

1-4 numaralı değişiklikler v5'in ilk promptunda sırayla denendi, her adımda bir öncekinin üzerine eklendi. Sütunlar 10 logdaki doğru sayısıdır.

| # | Hata | Değişiklik | Kategori | Ciddiyet | Bileşen | Karar |
|---|---|---|---|---|---|---|
| 0 | - | Başlangıç | 9 | 9 | 7 | - |
| 1 | Bileşen boş bırakılıyor (G04, G05) | "null yalnızca sorun_yok veya belirsiz için" kuralı | 9 | 9 | 8 | Kaldı, sorunu tek başına çözmedi |
| 2 | Yedekleme hatası `yuksek` sayılıyor (G04) | "Arka plan işi, kullanıcı etkilenmiyorsa dusuk" kuralı | 9 | 10 | 7 | Kaldı |
| 3 | Sağlıklı log arıza sayılıyor (G07) | "Gelecekteki değişikliği haber veren uyarı arıza değildir" kuralı | 10 | 10 | 7 | Kaldı |
| 4 | Bileşen hâlâ boş | 4. örnek (O04): düşük ciddiyetli ama bileşeni dolu | 9 | 10 | 9 | Kaldı. G07 yeniden yanlış oldu |
| 5 | v5 başarılı kayıt işlemini başarısız gibi anlatıyor (G02) | İkinci prompta "200/201 dönen istekleri başarısız gibi anlatma" kuralı | - | - | - | Kaldı, G02 düzeldi |
| 6 | "queue" için "kuyu" yazılıyor (G02) | İkinci prompta "queue için kuyruk yaz" kuralı | - | - | - | **Geri alındı** |
| 7 | İkinci promptta servis adıyla ilgili iki kural çelişiyor | "Logdaki adları aynen kullan" kuralı `olasi_neden` ve `cozum` ile sınırlandı | - | - | - | Kaldı. Prompt netleşti, ama 5 logluk kontrolde özetler belirgin biçimde sadeleşmedi |

## Çıkarılan dersler

- **Örnekler istenmeyen bir ilişki de öğretebilir.** İlk üç örnekte düşük ciddiyetli tek logun bileşeni `null` idi. Model düşük ciddiyetli loglarda bileşeni boş bırakmaya başladı. Kural yazmak yetmedi, karşı örnek eklemek düzeltti.
- **Bir düzeltme yeni bir hata doğurabilir.** "Kuyruk" kuralı G02'yi düzeltti, ama model içinde kuyruk geçmeyen yedekleme logunda da (G04) kuyruktan söz etti. Kuralı "yalnızca logda queue geçiyorsa" diye sınırlamak da işe yaramadı.
- **Tüm geliştirme loglarını düzeltmeye çalışmadık.** G05 ve G07'deki hatalar biliniyor. Promptu bu 10 loga göre ayarlamaya devam etmek, yeni loglarda işe yaramayan kurallar ekleme riskini artırırdı.

- **Test loglarına bakarak kural eklemedik.** Örneğin "ayar değişikliği bağlantı havuzunu küçülttüyse yapilandirma seç" gibi bir kural doğrudan bir test logunu (T29) tarif ederdi ve test puanını yapay olarak yükseltirdi.
- **Temperature 0 tam tekrarlanabilirlik sağlamadı.** v5'in aynı sınıflandırma promptu bir çalıştırmada G04'te, bir sonrakinde G05'te bileşeni boş bıraktı.

## 2. tur: son promptlarla sonuçlar

Tablo: `gelistirme_sonuclari.md`

## Uygulamadaki tekrar deneme mesajı

Uygulama, geçersiz veya çelişkili bir cevapta modele bir kez daha sorar. Değerlendirmede bu özellik kapalıdır, bu yüzden aşağıdaki değişiklik puanları etkilemez.

- **İlk mesaj:** "bilesen boş bırakılmış, ... adını yaz". Sağlıklı logda (G07) modeli olmayan bir arızaya bileşen bulmaya zorladı.
- **Yeni mesaj:** Arıza yoksa `sorun_yok`, neden belli değilse `belirsiz` seçilebileceğini de söylüyor. G07 düzeldi. G05'te bileşen hâlâ boş kalıyor, uygulama bu durumda "Belirlenemedi" yazıyor.
