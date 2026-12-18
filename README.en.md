# KlavyeKamp

[Türkçe](README.md) · **English**

A Turkish touch-typing trainer with a simulator for the court clerk (zabıt kâtibi) typing exam, built on 160 official exam texts. Written in Python with Tkinter: no third-party packages, fully offline.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)
![Dependencies](https://img.shields.io/badge/dependencies-none-green)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

![Exam simulation](docs/02-katiplik-sinav.png)

The interface is in Turkish.

## Running

Python 3.9 or newer is enough. Tkinter ships with Python on Windows and macOS.

```
git clone https://github.com/Yusuf-Tarlak/KlavyeKamp.git
cd KlavyeKamp
python app.py
```

> On Linux, Tkinter may be a separate package: `sudo apt install python3-tk`

## Features

### Court clerk exam preparation
- **160 official texts** from the 2021, 2022, 2023 and 2025 contracted court clerk practical exams.
- **Exam simulation**: 3 minutes, a 90 correct word target, and the same error-rate and skipped-word checks as the real exam.
- **Practice modes**: free practice on the same texts for 1, 3, 5 or 10 minutes, without the pass criteria.
- **Pick by year and text**, or let the app choose one at random.
- **Result report**: typed, correct, wrong and skipped word counts, error rate, keystrokes and the list of mistyped words.

### Touch-typing practice
- **Eight exercise types**: home row, left hand, right hand, hard letters (ğ ü ş ı ö ç), words, sentences, timed test and mistake training.
- **Turkish Q and Turkish F** layouts; letter drills are generated for the selected layout.
- **Mistake training**: words you mistype or skip are recorded and turned into a dedicated exercise.

### Progress tracking
- **Dashboard**: daily goal, last score, best net score and trend.
- **Live stats** while you type.
- **History**: every session is appended to `sonuclar.csv`, which opens in Excel.

| Dashboard | Touch-typing practice |
|---|---|
| ![Dashboard](docs/01-ana-panel.png) | ![Touch-typing practice](docs/03-on-parmak.png) |

## Exam rules

The **Sınav 3 dk** (3-minute exam) mode applies the practical exam's evaluation criteria:

| Rule | Value |
|---|---|
| Duration | 180 seconds, starting on the first keystroke |
| Minimum to pass | 90 correct (net) words |
| Error rate | fail above 40% |
| Skipped words | fail at 14 or more |
| Text format | lowercase, no punctuation |
| Cut / copy / paste | blocked |

When time runs out, the part of the text you have not reached yet is not counted as skipped; only words you jumped over while typing are.

## Text sources

The exam texts were extracted from the PDFs published by the Turkish Ministry of Justice, General Directorate of Personnel ([pgm.adalet.gov.tr](https://pgm.adalet.gov.tr/)): 30 texts each for 2025, 2023 and 2022, and 70 for 2021. Links to each announcement are in the [Turkish README](README.md#metin-kaynakları).

The texts ship ready to use in `texts.json`. `build_texts.py` regenerates that file from the downloaded PDF archives and is the only script that needs [PyMuPDF](https://pymupdf.readthedocs.io/).

## Files

| File | Purpose |
|---|---|
| `app.py` | The whole application |
| `texts.json` | The 160 exam texts |
| `build_texts.py` | Builds `texts.json` from the PDF archives |
| `sonuclar.csv` | Session history (created automatically) |
| `hatali_kelimeler.json` | Word counters for mistake training (created automatically) |
| `ayarlar.json` | Daily goal setting (created automatically) |

The automatically created files stay on your computer; the app never connects to the internet.

## License

The code is licensed under [MIT](LICENSE). The exam texts are official texts published by the Ministry of Justice and are not covered by this license.

---

This is not an official product of any institution; it is an independent practice tool for exam candidates.
