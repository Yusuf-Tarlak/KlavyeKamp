# KlavyeKamp

Python/Tkinter ile çalışan yerel 10 parmak gelişim ve isteğe bağlı katiplik sınavı hazırlık uygulaması.

## Çalıştırma

```powershell
python app.py
```

## Ana özellikler

- Başlangıç ekranı:
  - "Bu uygulama Yusuf Tarlak tarafından geliştirildi."
  - `https://github.com/Yusuf-Tarlak`
- Ana gelişim paneli:
  - Günlük hedef
  - Son skor
  - En iyi net
  - Gelişim durumu
- 10 parmak çalışma ekranı:
  - Temel harf çalışması
  - Sol el çalışması
  - Sağ el çalışması
  - Zor harfler
  - Kelime çalışması
  - Cümle çalışması
  - Süreli test
  - Hata antrenmanı
- Türkçe Q / Türkçe F seçimi.
- 1, 3, 5 ve 10 dakikalık çalışma süreleri.
- Hatalı yazılan/atlanan kelimelerden özel antrenman üretme.
- Katiplik sınavına hazırlık ekranı:
  - Resmi çıkmış metinler
  - Yıl/metin seçimi
  - 3 dakika sınav simülasyonu
  - 90 doğru kelime hedefi
  - Hata oranı ve atlanan kelime kontrolü
  - Sonuç tutanağı

## Katiplik formatı

- Sınav modunda süre 180 saniyedir.
- Süre ilk tuş vuruşunda başlar.
- Metinler küçük harf ve noktalamasızdır.
- Başarı için en az 90 doğru/net kelime gerekir.
- Hata oranı yüzde 40'ı geçerse başarısız sayılır.
- 14 ve üzeri atlanan kelime başarısız sayılır.
- Kes, kopyala, yapıştır engellenmiştir.

## Metin kaynakları

Uygulamadaki katiplik metinleri resmi Adalet Bakanlığı Personel Genel Müdürlüğü duyurularındaki PDF metinlerinden çıkarılmıştır.

- 2025 sözleşmeli zabıt kâtibi uygulamalı sınav metinleri
- 2023 sözleşmeli zabıt kâtibi uygulamalı sınav metinleri
- 2022 sözleşmeli zabıt kâtibi uygulamalı sınav metinleri
- 2021 3.605 sözleşmeli zabıt kâtibi uygulama sınavı metinleri

Toplam katiplik metni: 160.

## Dosyalar

- `app.py`: Uygulama.
- `texts.json`: Katiplik metin verisi.
- `build_texts.py`: PDF arşivlerinden `texts.json` üretir ve metin temizliği yapar.
- `sonuclar.csv`: Sonuç geçmişi otomatik oluşur.
- `hatali_kelimeler.json`: Hata antrenmanı için otomatik oluşur.
- `ayarlar.json`: Günlük hedef ayarı otomatik oluşur.
