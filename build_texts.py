import json
import re
from pathlib import Path

import fitz


SOURCES = [
    {
        "year": "2025",
        "folder": Path("extracted2025"),
        "url": "https://pgm.adalet.gov.tr/Home/SayfaDetay/sozlesmeli-zabit-katibi-uygulamali-sinav-metinleri-ve-degerlendirme-kriterleri05092025030251",
    },
    {
        "year": "2023",
        "folder": Path("extracted2023"),
        "url": "https://pgm.adalet.gov.tr/Home/SayfaDetay/sozlesmeli-zabit-katibi-uygulamali-sinav-metinleri-ve-degerlendirme-kriterleri01062023011516",
    },
    {
        "year": "2022",
        "folder": Path("extracted2022"),
        "url": "https://pgm.adalet.gov.tr/Home/SayfaDetay/3618-sozlesmeli-zabit-katibi-uygulama-sinav-metinleri-ve-degerlendirme-kriterleri29042022120225",
    },
    {
        "year": "2021",
        "folder": Path("extracted2021"),
        "url": "https://pgm.adalet.gov.tr/Home/SayfaDetay/3605-sozlesmeli-zabit-k-tibi-uygulama-sinavi-metinleri16042021055946",
    },
]


def number_key(path):
    match = re.search(r"(\d+)", path.stem)
    return int(match.group(1)) if match else 9999


def clean_pdf(path, year):
    raw = " ".join(page.get_text("text") for page in fitz.open(path)).lower()
    text = "".join(ch if (ch.isalpha() or ch.isspace()) else " " for ch in raw)
    words = re.sub(r"\s+", " ", text).strip().split()

    heading_patterns = [
        ["yili", "zabit", "kati", "bi", "uygulamali", "sinav", "meti", "nleri"],
        ["yili", "zabit", "kâti", "bi", "uygulamali", "sinav", "meti", "nleri"],
        ["zabıt", "katibi", "uygulamalı", "sınav", "metinleri"],
        ["zabıt", "kâtibi", "uygulamalı", "sınav", "metinleri"],
        ["zabit", "katibi", "uygulamali", "sinav", "metinleri"],
        ["metin"],
        ["meti", "n"],
    ]

    if words and words[0] == year:
        words = words[1:]
    for pattern in heading_patterns:
        if words[: len(pattern)] == pattern:
            words = words[len(pattern) :]
            break
    if words and words[-1] == "metin":
        words = words[:-1]
    words = merge_split_initial_i(words)
    words = merge_known_split_words(words)
    return " ".join(words)


def merge_split_initial_i(words):
    fixed = []
    index = 0
    while index < len(words):
        if words[index] == "i" and index + 1 < len(words):
            fixed.append("i" + words[index + 1])
            index += 2
        else:
            fixed.append(words[index])
            index += 1
    return fixed


def merge_known_split_words(words):
    replacements = {
        ("fizik", "sel"): "fiziksel",
    }
    fixed = []
    index = 0
    while index < len(words):
        pair = tuple(words[index : index + 2])
        if pair in replacements:
            fixed.append(replacements[pair])
            index += 2
        else:
            fixed.append(words[index])
            index += 1
    return fixed


def main():
    items = []
    for source in SOURCES:
        for pdf in sorted(source["folder"].rglob("*.pdf"), key=number_key):
            body = clean_pdf(pdf, source["year"])
            if len(body.split()) < 120:
                continue
            number = number_key(pdf)
            items.append(
                {
                    "id": f"{source['year']}-{number:02d}",
                    "year": source["year"],
                    "title": f"{source['year']} Metin {number}",
                    "source_url": source["url"],
                    "text": body,
                }
            )

    Path("texts.json").write_text(
        json.dumps({"texts": items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"{len(items)} metin yazildi")


if __name__ == "__main__":
    main()
