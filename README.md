# Sunucu Log Analiz Asistanı

Sunucu loglarını inceleyip **arıza kaydı** ve teknik bilgisi olmayanlar için **sade bir Türkçe özet** hazırlayan, büyük dil modeli (LLM) tabanlı web uygulaması. Prompt Engineering dersi dönem projesidir.

- **Model:** Qwen 3.5 (4B), [Ollama](https://ollama.com) ile yerel çalışır. Log internete gönderilmez, API anahtarı gerekmez.
- **Teknikler:** Role prompting, few-shot, structured output (JSON şeması). Zero-shot ve prompt chaining karşılaştırma için denendi.
- **Tematik alan:** Yazılım geliştirme, akıllı asistanlar
- **Ayrıntılı rapor:** [report/rapor.pdf](report/rapor.pdf)

![Arıza kaydı ve sade özet](report/sekiller/uygulama_sonuc.jpg)

## Problem

Bir site hata verdiğinde ilk bakılan yer loglardır, ancak log okumak deneyim ister. İlk göze çarpan hata çoğu zaman sorunun nedeni değil, sonucudur. Uygulama, küçük bir ekipteki deneyimsiz bir geliştirici veya destek görevlisinin sorunu başlatan arızayı bulmasına ve durumu başkalarına anlatmasına yardımcı olur.

## Sonuçlar

Beş prompt sürümü, promptlar iyileştirilirken kullanılmayan 32 test logunda karşılaştırıldı. Her sürüm bir öncekine tek bir teknik ekler.

| Sürüm | Eklenen teknik | Kategori | Ciddiyet | Bileşen | Toplam | Süre |
|---|---|---|---|---|---|---|
| v1 | Zero-shot | 22/32 | 21/32 | 11/32 | %56 | 13,6 sn |
| v2 | Rol ve kurallar | 27/32 | 27/32 | 17/32 | %74 | 12,0 sn |
| v3 | Few-shot | 28/32 | 28/32 | 26/32 | %85 | 12,8 sn |
| **v4 (kullanılan)** | **JSON şeması** | **28/32** | **28/32** | **26/32** | **%85** | **12,9 sn** |
| v5 | Prompt zinciri | 28/32 | 26/32 | 27/32 | %84 | 19,1 sn |

Prompt zinciri doğruluğu artırmadı ve süreyi yaklaşık %50 uzattı. Açıklama kalitesi de LLM hakem değerlendirmesinde v4'ten anlamlı biçimde farklı çıkmadı. Bu yüzden uygulamada v4 kullanılıyor.

## Nasıl çalışır?

1. Python kodu parola, anahtar, e-posta, IP adresi gibi bilgileri gizler.
2. Maskelenmiş log, sistem promptuyla birlikte modele gönderilir.
3. Model, zorunlu JSON şemasına uygun bir cevap üretir.
4. Kod cevabı doğrular; geçersiz veya çelişkiliyse bir kez daha sorar.
5. Arıza kaydı ve özet, kontrol uyarısıyla birlikte gösterilir.

## Kurulum

Python 3.15 ve Ollama 0.40 ile macOS üzerinde test edilmiştir. Model yaklaşık 4 GB yer kaplar.

**1. Ollama'yı kurun:** https://ollama.com/download (macOS'ta `brew install ollama` da kullanılabilir)

**2. Modeli indirin** (Ollama çalışırken):

```bash
ollama pull qwen3.5:4b
```

**3. Python paketlerini kurun:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma

Ollama çalışmıyorsa ayrı bir terminalde başlatın:

```bash
ollama serve
```

Proje kök klasöründen uygulamayı açın:

```bash
streamlit run app/app.py
```

Uygulama `http://localhost:8501` adresinde açılır ve iki sayfadan oluşur:

1. **Log Analizi:** Log yapıştırılır veya hazır örneklerden biri seçilir. Kategori, ciddiyet, bileşen, kanıt, olası neden, önerilen adımlar ve sade özet gösterilir. Kayıt JSON olarak indirilebilir.
2. **Prompt Karşılaştırma:** Beş sürümün puanları, prompt metinleri ve aynı loga verdikleri cevaplar.

## Proje yapısı

```
app/                    Streamlit uygulaması
  app.py                Giriş noktası
  yardimci.py           Etiketler, hazır örnekler, sonuç dosyalarını okuma
  sayfalar/             Uygulama sayfaları
src/
  maskeleme.py          Hassas bilgileri gizler
  llm.py                Ollama'ya istek gönderir
  sema.py               JSON şeması ve doğrulama
  analiz.py             Analiz adımları ve prompt sürümleri
prompts/                Kullanılan bütün promptlar
  v1_zero_shot.md
  v2_rol_ve_kurallar.md
  v3_few_shot.md        v4 de bu promptu kullanır
  v4_sema.json          v4'te zorunlu tutulan JSON şeması
  v5a_siniflandirma.md  Zincirin 1. adımı
  v5b_aciklama.md       Zincirin 2. adımı
data/                   Örnek, geliştirme ve test logları (sentetik)
tests/
  test_birim.py         Model gerektirmeyen hızlı testler
  degerlendir.py        Prompt sürümlerini çalıştırır ve puanlar
  model_karsilastir.py  Aday modelleri karşılaştırır
  llm_hakem.py          LLM hakem puanlarını özetler
results/                Ham cevaplar, puan tabloları, prompt değişiklik günlüğü
report/                 Proje raporu (Markdown ve PDF)
```

## Testler

Hızlı testler (model gerekmez):

```bash
python -m unittest tests.test_birim
```

Prompt değerlendirmesi (yaklaşık 40 dakika sürer ve `results/` altındaki test sonuçlarının üzerine yazar):

```bash
python tests/degerlendir.py test
```

- Test sonuçları: [results/test_sonuclari.md](results/test_sonuclari.md)
- Prompt iyileştirme süreci: [results/prompt_degisiklikleri.md](results/prompt_degisiklikleri.md)
- LLM hakem değerlendirmesi: [results/llm_hakem_sonuclari.md](results/llm_hakem_sonuclari.md)

## Sınırlılıklar

- Loglar sentetiktir ve test kümesi küçüktür. Gerçek loglarda doğruluğun daha düşük olması beklenir.
- Model bazen asıl neden yerine belirtiyi seçer; örneğin yanlış bir ayarı veritabanı arızası sanabilir.
- Maskeleme desenlere dayanır, alışılmadık biçimdeki gizli bilgileri kaçırabilir.
- Sonuçlar karar desteği içindir. Önerilen adımlar uygulanmadan önce yetkili bir kişi tarafından kontrol edilmelidir.
