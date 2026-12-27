# Veri

Bu klasördeki loglar proje için hazırlanmış **sentetik** (yapay) sunucu loglarıdır. Gerçek bir sisteme, kişiye veya şirkete ait bilgi içermez.

| Dosya | Log sayısı | Kullanım amacı |
|---|---|---|
| `ornekler.json` | 4 | Few-shot promptlarında gösterilen örnekler |
| `gelistirme.json` | 10 | Model seçimi ve prompt iyileştirme |
| `test.json` | 32 | Yalnızca son değerlendirme |

Test logları promptlarda veya prompt iyileştirme aşamasında kullanılmaz.

## Alanlar

| Alan | Açıklama |
|---|---|
| `id` | Log numarası |
| `zorluk` | `normal` veya `zor` |
| `log` | Log satırları |
| `beklenen` | Doğru cevap: `kategori`, `ciddiyet`, `bilesen` |
| `kabul_edilen_bilesenler` | Doğru sayılan bileşen adları |
| `aciklama` | Cevabın gerekçesi |

## Kategoriler

| Kategori | Kapsam |
|---|---|
| `veritabani` | Bağlantı havuzu, sorgu, kilitlenme, eşitleme hatası veya veritabanının çökmesi |
| `ag` | DNS, zaman aşımı, bağlantı kopması veya dış servise ulaşamama |
| `bellek` | Bellek yetersizliği veya bellek dolduğu için yavaşlama |
| `disk` | Dolu veya arızalı disk, dosya yazma hatası |
| `kimlik` | Kimlik doğrulama (giriş, parola, token) veya yetkilendirme (erişim izni, `AccessDenied`) hatası |
| `yapilandirma` | Eksik veya yanlış ayar |
| `sorun_yok` | Logda arıza belirtisi yok |
| `belirsiz` | Sorun var ama log nedenini göstermiyor |

## Kurallar

- **Ciddiyet:** `yuksek` = servis çalışmıyor veya isteklerin çoğu hata alıyor; `orta` = servis çalışıyor ama yavaş, ya da yalnızca bir özellik veya bazı kullanıcılar etkileniyor; `dusuk` = kullanıcıya etkisi yok.
- Bir logda birden fazla arıza varsa cevap, sorunu başlatan arızadır.
- **Bileşen**, sorunun başladığı servis, dosya yolu, disk veya ağ arayüzüdür. Servisin ulaşamadığı veya kullanamadığı kaynak da kabul edilir. Yalnızca belirtiyi gösteren parça kabul edilmez.
- Arıza yoksa veya nedeni anlaşılmıyorsa `bilesen` değeri `null` olur. `belirsiz` loglarda hatayı bildiren servis de kabul edilir.
- Modele yalnızca `log` alanı gönderilir. `beklenen`, `zorluk` ve `aciklama` gönderilmez.
