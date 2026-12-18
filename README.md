# KlavyeKamp

**Türkçe** · [English](README.en.md)

Türkçe on parmak klavye eğitmeni ve zabıt kâtibi uygulama sınavı simülatörü. 160 resmi sınav metniyle gerçek sınav koşullarında çalışmanı sağlar. Python ve Tkinter ile yazıldı, hiçbir ek kütüphane gerektirmez ve tamamen çevrimdışı çalışır.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![Bağımlılık](https://img.shields.io/badge/ba%C4%9F%C4%B1ml%C4%B1l%C4%B1k-yok-green)
[![Lisans](https://img.shields.io/badge/lisans-MIT-green)](LICENSE)

![Katiplik sınavı simülasyonu](docs/02-katiplik-sinav.png)

## Çalıştırma

Python 3.9 veya üzeri yeterli. Tkinter, Windows ve macOS'ta Python ile birlikte gelir.

```powershell
git clone https://github.com/Yusuf-Tarlak/KlavyeKamp.git
cd KlavyeKamp
python app.py
```

Git yoksa sayfanın üstündeki **Code → Download ZIP** ile indirip `app.py` dosyasını çalıştırabilirsin.

> Linux'ta Tkinter ayrı bir paket olabilir: `sudo apt install python3-tk`

## Özellikler

### Katiplik sınavına hazırlık
- **160 resmi metin**: 2021, 2022, 2023 ve 2025 sözleşmeli zabıt kâtibi uygulama sınavı metinleri.
- **Sınav simülasyonu**: 3 dakika süre, 90 doğru kelime hedefi; hata oranı ve atlanan kelime kontrolü gerçek sınavdaki gibi yapılır.
- **Çalışma modları**: Aynı metinlerle 1, 3, 5 ve 10 dakikalık, başarı ölçütü uygulanmayan serbest çalışma.
- **Yıl ve metin seçimi**: İstediğin metni seç ya da **Rastgele** ile karışık çalış.
- **Sonuç tutanağı**: Yazılan, doğru, hatalı ve atlanan kelime sayıları, hata oranı, vuruş sayısı ve hatalı yazılan kelimelerin listesi.

### 10 parmak çalışma
- **Sekiz çalışma türü**: temel harf, sol el, sağ el, zor harfler (ğ ü ş ı ö ç), kelime, cümle, süreli test ve hata antrenmanı.
- **Türkçe Q ve Türkçe F** klavye seçimi; harf çalışmaları seçilen klavyeye göre üretilir.
- **Hata antrenmanı**: Yanlış yazdığın ya da atladığın kelimeler kaydedilir ve onlardan özel çalışma metni üretilir.

### Gelişim takibi
- **Ana panel**: günlük hedef, son skor, en iyi net ve gelişim yönü.
- **Canlı istatistik**: Yazarken kelime sayıları, hata oranı ve vuruş anlık güncellenir.
- **Sonuç geçmişi**: Her çalışma `sonuclar.csv` dosyasına eklenir; Excel ile açıp kendi analizini yapabilirsin.

| Ana panel | 10 parmak çalışma |
|---|---|
| ![Ana panel](docs/01-ana-panel.png) | ![10 parmak çalışma](docs/03-on-parmak.png) |

## Sınav kuralları

**Sınav 3 dk** modu, uygulama sınavının değerlendirme ölçütlerini uygular:

| Kural | Değer |
|---|---|
| Süre | 180 saniye; ilk tuş vuruşunda başlar |
| Başarı için en az | 90 doğru (net) kelime |
| Hata oranı | %40'ı geçerse başarısız |
| Atlanan kelime | 14 ve üzeri başarısız |
| Metin biçimi | küçük harf, noktalamasız |
| Kes / kopyala / yapıştır | engelli |

Süre dolduğunda metnin henüz yazılmamış kısmı atlanan kelime sayılmaz; yalnızca yazarken arada geçilen kelimeler sayılır.

## Metin kaynakları

Katiplik metinleri, Adalet Bakanlığı Personel Genel Müdürlüğü'nün resmi duyurularındaki PDF'lerden çıkarıldı:

| Yıl | Metin sayısı | Kaynak |
|---|---|---|
| 2025 | 30 | [Sözleşmeli zabıt kâtibi uygulamalı sınav metinleri](https://pgm.adalet.gov.tr/Home/SayfaDetay/sozlesmeli-zabit-katibi-uygulamali-sinav-metinleri-ve-degerlendirme-kriterleri05092025030251) |
| 2023 | 30 | [Sözleşmeli zabıt kâtibi uygulamalı sınav metinleri](https://pgm.adalet.gov.tr/Home/SayfaDetay/sozlesmeli-zabit-katibi-uygulamali-sinav-metinleri-ve-degerlendirme-kriterleri01062023011516) |
| 2022 | 30 | [3.618 sözleşmeli zabıt kâtibi uygulama sınav metinleri](https://pgm.adalet.gov.tr/Home/SayfaDetay/3618-sozlesmeli-zabit-katibi-uygulama-sinav-metinleri-ve-degerlendirme-kriterleri29042022120225) |
| 2021 | 70 | [3.605 sözleşmeli zabıt kâtibi uygulama sınavı metinleri](https://pgm.adalet.gov.tr/Home/SayfaDetay/3605-sozlesmeli-zabit-k-tibi-uygulama-sinavi-metinleri16042021055946) |

Metinler `texts.json` dosyasında hazır gelir. Yeniden üretmek istersen `build_texts.py`, indirdiğin PDF arşivlerini (`extracted2025/` gibi klasörlerde) okuyup metinleri temizler ve `texts.json` dosyasını yazar. Yalnızca bu betik için [PyMuPDF](https://pymupdf.readthedocs.io/) gerekir:

```powershell
pip install pymupdf
python build_texts.py
```

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `app.py` | Uygulamanın tamamı |
| `texts.json` | 160 katiplik metni |
| `build_texts.py` | PDF arşivlerinden `texts.json` üretir |
| `sonuclar.csv` | Sonuç geçmişi (otomatik oluşur) |
| `hatali_kelimeler.json` | Hata antrenmanı için kelime sayaçları (otomatik oluşur) |
| `ayarlar.json` | Günlük hedef ayarı (otomatik oluşur) |

Otomatik oluşan dosyalar yalnızca senin bilgisayarında kalır; uygulama internete bağlanmaz.

## Lisans

Kod [MIT](LICENSE) lisanslıdır. Sınav metinleri Adalet Bakanlığı'nın yayımladığı resmi metinlerdir ve bu lisansın kapsamında değildir.

---

Bu uygulama resmi bir kurum ürünü değildir; sınava hazırlananlar için bağımsız bir çalışma aracıdır.
