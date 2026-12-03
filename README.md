# KON 307E Dönem Projesi: Batarya Sıvı Soğutma Kontrolü

Bir elektrikli araç batarya paketini, soğuk plakadan geçen sıvının debisini ayarlayarak 30 °C'de tutan kontrol sisteminin MATLAB/Simulink ve Simscape modeli.

İki kontrolcü karşılaştırılıyor:

- **Temel:** debiyi doğrudan hesaplayan PI (`model/btms_model_pi.slx`)
- **Son:** çekilecek ısıyı hesaplayan PI + akımdan ileri besleme + ısıyı debiye çeviren model tersleme (`model/btms_model.slx`)

**Ekip için başlangıç noktası:** [`docs/BTMS_teknik_dogrulama.pdf`](docs/BTMS_teknik_dogrulama.pdf). Her hesabı ara değerleriyle anlatır ve bölüm bölüm kontrol listeleri içerir.

## Klasörler

| Klasör / dosya | İçerik |
| --- | --- |
| `model/` | Simulink modelleri, parametreler (`btms_params.m`), doğrulama ve analiz betikleri |
| `feasibility/` | İlk fizibilite ve kontrolcü karşılaştırma betikleri |
| `figures/` | Rapor ve doğrulama belgesindeki grafikler |
| `docs/` | Doğrulama belgesi (PDF) ve onu üreten Python betiği |
| `parameters.md` | Parametrelerin değeri, kaynağı ve doğrulama durumu |
| `topic_proposal.md` | Hocaya sunulan konu önerisi |

## Çalıştırma

MATLAB R2026b, Simulink, Simscape ve Simulink Control Design gerekir.

```matlab
cd model
btms_validate        % Simscape modelini bağımsız RK4 çözümüyle karşılaştırır, testleri çalıştırır
btms_robustness      % kararlılık payları ve birleşik ±%10 durumları
btms_analysis        % temel PI için Bode, kök yer eğrisi, Nyquist
btms_report_figures  % karşılaştırma grafikleri ve sensör hatası testi
```

Model açılınca `btms_params.m` kendiliğinden çalışır.

## Açık noktalar

- Hücre direnci (1,8 mΩ) bir kaynaktan doğrulanmadı.
- Parametreler farklı bataryalardan derlendi; model tek bir gerçek aracı temsil etmez.
- Kaynakların PDF'leri telif nedeniyle depoda yok; künyeleri `parameters.md` dosyasında.

## Yapay zekâ kullanımı

Bu çalışmada konu seçimi, literatür taraması, modelleme, test ve belge hazırlığı için Claude (Anthropic), Opus 5.5 kullanıldı. Sonuçların doğruluğundan proje ekibi sorumludur.
