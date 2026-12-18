import csv
import json
import random
import time
import webbrowser
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


APP_DIR = Path(__file__).resolve().parent
TEXTS_FILE = APP_DIR / "texts.json"
RESULTS_FILE = APP_DIR / "sonuclar.csv"
WRONG_WORDS_FILE = APP_DIR / "hatali_kelimeler.json"
SETTINGS_FILE = APP_DIR / "ayarlar.json"

MIN_CORRECT_WORDS = 90
MAX_ERROR_RATE = 40.0
MAX_SKIPPED_WORDS = 14

WORK_MODES = {
    "1 dk": 60,
    "3 dk": 180,
    "5 dk": 300,
    "10 dk": 600,
}

KATIP_MODES = {
    "Sınav 3 dk": {"seconds": 180, "strict": True},
    "Çalışma 1 dk": {"seconds": 60, "strict": False},
    "Çalışma 3 dk": {"seconds": 180, "strict": False},
    "Çalışma 5 dk": {"seconds": 300, "strict": False},
    "Çalışma 10 dk": {"seconds": 600, "strict": False},
}

Q_LEFT = "qwertasdfgzxcvb"
Q_RIGHT = "yuıopğühjklşinmöç"
F_LEFT = "fgğıodrnhpqwuiea"
F_RIGHT = "utkmlyşxjövcçzsb"
HARD_CHARS = "ğ ü ş ı ö ç"
COMMON_WORDS = [
    "adalet", "hukuk", "mahkeme", "dosya", "kalem", "katip", "karar", "duruşma",
    "tutanak", "belge", "evrak", "hakim", "savcı", "başvuru", "süre", "işlem",
    "yazı", "görev", "inceleme", "soruşturma", "iletişim", "insan", "kurum",
    "arşiv", "dilekçe", "bilgi", "kayıt", "sistem", "uygulama", "çalışma",
]
SENTENCES = [
    "düzenli çalışma klavye hızını ve doğruluğunu artırır",
    "doğru oturuş ve sakin ritim on parmak tekniğinin temelidir",
    "her gün kısa tekrar yapmak uzun aralıklı çalışmadan daha etkilidir",
    "hatalı kelimeleri tekrar etmek gelişimi hızlandırır",
    "katiplik sınavında metne sadık kalmak çok önemlidir",
]


@dataclass
class WordIssue:
    expected: str
    typed: str
    kind: str


@dataclass
class ExamResult:
    total_typed: int
    correct: int
    wrong: int
    skipped: int
    extra: int
    extra_spaces: int
    net: int
    error_rate: float
    chars_with_spaces: int
    chars_without_spaces: int
    passed: bool
    reason: str
    issues: list[WordIssue] = field(default_factory=list)


def load_texts():
    with TEXTS_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)["texts"]


def words_of(value):
    return value.strip().split()


def load_wrong_words():
    if not WRONG_WORDS_FILE.exists():
        return Counter()
    try:
        data = json.loads(WRONG_WORDS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return Counter()
    return Counter({word: int(count) for word, count in data.items()})


def save_wrong_words(counter):
    WRONG_WORDS_FILE.write_text(
        json.dumps(dict(counter.most_common(300)), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_settings():
    if not SETTINGS_FILE.exists():
        return {"daily_goal": 15}
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"daily_goal": 15}
    return {"daily_goal": int(data.get("daily_goal", 15))}


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")


def compare_words(target_words, typed_words, raw_typed, strict=True):
    matcher = SequenceMatcher(None, target_words, typed_words, autojunk=False)
    correct = wrong = skipped = extra = 0
    issues = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        target_len = i2 - i1
        typed_len = j2 - j1
        # Metnin henüz yazılmamış sonu atlanan kelime sayılmaz.
        untyped_tail = i2 == len(target_words) and j2 == len(typed_words)
        if tag == "equal":
            correct += target_len
        elif tag == "replace":
            paired = min(target_len, typed_len)
            wrong += paired
            for offset in range(paired):
                issues.append(WordIssue(target_words[i1 + offset], typed_words[j1 + offset], "hatalı yazım"))
            if not untyped_tail:
                for word in target_words[i1 + paired : i2]:
                    skipped += 1
                    issues.append(WordIssue(word, "", "atlandı"))
            for word in typed_words[j1 + paired : j2]:
                extra += 1
                issues.append(WordIssue("", word, "fazla kelime"))
        elif tag == "delete":
            if untyped_tail:
                continue
            skipped += target_len
            for word in target_words[i1:i2]:
                issues.append(WordIssue(word, "", "atlandı"))
        elif tag == "insert":
            extra += typed_len
            for word in typed_words[j1:j2]:
                issues.append(WordIssue("", word, "fazla kelime"))

    extra_spaces = raw_typed.count("  ")
    wrong += extra_spaces
    total_typed = len(typed_words)
    error_rate = ((wrong + extra) / max(1, total_typed)) * 100

    failed_reasons = []
    if strict:
        if correct < MIN_CORRECT_WORDS:
            failed_reasons.append(f"net doğru kelime {MIN_CORRECT_WORDS} altında")
        if error_rate > MAX_ERROR_RATE:
            failed_reasons.append(f"hata oranı %{MAX_ERROR_RATE:g} üzerinde")
        if skipped >= MAX_SKIPPED_WORDS:
            failed_reasons.append(f"atlanan kelime {MAX_SKIPPED_WORDS} ve üzeri")

    passed = not failed_reasons
    reason = "Başarılı" if passed else "Başarısız: " + ", ".join(failed_reasons)
    if not strict:
        reason = "Çalışma tamamlandı"

    return ExamResult(
        total_typed=total_typed,
        correct=correct,
        wrong=wrong,
        skipped=skipped,
        extra=extra,
        extra_spaces=extra_spaces,
        net=correct,
        error_rate=error_rate,
        chars_with_spaces=len(raw_typed),
        chars_without_spaces=len(raw_typed.replace(" ", "")),
        passed=passed,
        reason=reason,
        issues=issues,
    )


class KeyboardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("KlavyeKamp")
        self.geometry("1240x820")
        self.minsize(1040, 720)

        self.texts = load_texts()
        self.wrong_words = load_wrong_words()
        self.settings = load_settings()
        self.filtered_texts = list(self.texts)

        self.current_text = None
        self.current_section = "development"
        self.current_seconds = 180
        self.current_strict = False
        self.started_at = None
        self.finished = False
        self.timer_job = None

        self.keyboard_var = tk.StringVar(value="Türkçe Q")
        self.dev_type_var = tk.StringVar(value="Temel harf çalışması")
        self.dev_time_var = tk.StringVar(value="3 dk")
        self.katip_mode_var = tk.StringVar(value="Sınav 3 dk")
        self.year_var = tk.StringVar(value="Tümü")
        self.text_var = tk.StringVar()
        self.goal_var = tk.IntVar(value=self.settings["daily_goal"])

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.configure(bg="#e7ebef")
        self._configure_style()
        self.show_splash()

    def _configure_style(self):
        self.style.configure("TFrame", background="#e7ebef")
        self.style.configure("Panel.TFrame", background="#ffffff", relief="solid", borderwidth=1)
        self.style.configure("Header.TFrame", background="#26313d")
        self.style.configure("TLabel", background="#e7ebef", foreground="#17212b", font=("Segoe UI", 10))
        self.style.configure("Panel.TLabel", background="#ffffff", foreground="#17212b", font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", background="#26313d", foreground="#ffffff", font=("Segoe UI", 11, "bold"))
        self.style.configure("SmallHeader.TLabel", background="#26313d", foreground="#dce3ea", font=("Segoe UI", 9))
        self.style.configure("Title.TLabel", background="#26313d", foreground="#ffffff", font=("Segoe UI", 20, "bold"))
        self.style.configure("SplashTitle.TLabel", background="#26313d", foreground="#ffffff", font=("Segoe UI", 25, "bold"))
        self.style.configure("SplashText.TLabel", background="#26313d", foreground="#e6edf3", font=("Segoe UI", 12))
        self.style.configure("SplashLink.TLabel", background="#26313d", foreground="#a9d6ff", font=("Segoe UI", 11, "bold"))
        self.style.configure("Stat.TLabel", background="#ffffff", foreground="#17212b", font=("Segoe UI", 14, "bold"))
        self.style.configure("Timer.TLabel", background="#ffffff", foreground="#9b1c1c", font=("Segoe UI", 30, "bold"))
        self.style.configure("TButton", font=("Segoe UI", 10), padding=(10, 6))
        self.style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 7))

    def clear(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        for child in self.winfo_children():
            child.destroy()
        self.started_at = None
        self.finished = False

    def show_splash(self):
        self.clear()
        frame = ttk.Frame(self, style="Header.TFrame", padding=36)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        content = ttk.Frame(frame, style="Header.TFrame")
        content.grid(row=1, column=0)
        ttk.Label(content, text="KlavyeKamp", style="SplashTitle.TLabel").pack(pady=(0, 14))
        ttk.Label(content, text="Bu uygulama Yusuf Tarlak tarafından geliştirildi.", style="SplashText.TLabel").pack(pady=(0, 8))
        github_link = ttk.Label(content, text="https://github.com/Yusuf-Tarlak", style="SplashLink.TLabel", cursor="hand2")
        github_link.pack(pady=(0, 26))
        github_link.bind("<Button-1>", lambda _event: webbrowser.open_new("https://github.com/Yusuf-Tarlak"))
        ttk.Button(content, text="Uygulamaya Başla", style="Accent.TButton", command=self.show_dashboard).pack()

    def show_dashboard(self):
        self.clear()
        self.current_section = "dashboard"
        stats = self.read_summary()

        header = ttk.Frame(self, style="Header.TFrame", padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="KlavyeKamp", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Hız, doğruluk ve katiplik sınavı hazırlığı tek ekranda.", style="SmallHeader.TLabel").pack(anchor="w")

        body = ttk.Frame(self, padding=18)
        body.pack(fill="both", expand=True)
        body.columnconfigure((0, 1, 2, 3), weight=1)
        body.rowconfigure(2, weight=1)

        cards = [
            ("Günlük hedef", f"{stats['today_minutes']} / {self.settings['daily_goal']} dk"),
            ("Son skor", stats["last_score"]),
            ("En iyi net", str(stats["best_net"])),
            ("Gelişim", stats["trend"]),
        ]
        for col, (title, value) in enumerate(cards):
            card = ttk.Frame(body, style="Panel.TFrame", padding=14)
            card.grid(row=0, column=col, sticky="ew", padx=6, pady=(0, 14))
            ttk.Label(card, text=title, style="Panel.TLabel").pack(anchor="w")
            ttk.Label(card, text=value, style="Stat.TLabel").pack(anchor="w", pady=(6, 0))

        goal = ttk.Frame(body, padding=(0, 0))
        goal.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(0, 14))
        ttk.Label(goal, text="Günlük hedef dakika:").pack(side="left")
        ttk.Spinbox(goal, from_=5, to=180, width=6, textvariable=self.goal_var, command=self.save_goal).pack(side="left", padx=8)
        ttk.Button(goal, text="Hedefi Kaydet", command=self.save_goal).pack(side="left")

        left = ttk.Frame(body, style="Panel.TFrame", padding=18)
        left.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=(0, 8))
        ttk.Label(left, text="10 Parmak Çalış", style="Stat.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text="Temel harf, sol el, sağ el, zor harf, kelime, cümle ve süreli test çalışmaları.",
            style="Panel.TLabel",
            wraplength=430,
        ).pack(anchor="w", pady=(8, 18))
        ttk.Button(left, text="10 Parmak Çalışmaya Başla", style="Accent.TButton", command=self.show_development).pack(anchor="w")

        right = ttk.Frame(body, style="Panel.TFrame", padding=18)
        right.grid(row=2, column=2, columnspan=2, sticky="nsew", padx=(8, 0))
        ttk.Label(right, text="Katiplik Sınavına Hazırlan", style="Stat.TLabel").pack(anchor="w")
        ttk.Label(
            right,
            text="Resmi çıkmış metinler, 3 dakika sınav simülasyonu, 90 kelime hedefi ve sonuç tutanağı.",
            style="Panel.TLabel",
            wraplength=430,
        ).pack(anchor="w", pady=(8, 18))
        ttk.Button(right, text="Katiplik Ekranına Geç", style="Accent.TButton", command=self.show_katiplik).pack(anchor="w")
        ttk.Button(right, text="Hatalı Kelime Antrenmanı", command=self.start_wrong_word_training_from_dashboard).pack(anchor="w", pady=(10, 0))

    def save_goal(self):
        self.settings["daily_goal"] = max(1, int(self.goal_var.get()))
        save_settings(self.settings)
        self.show_dashboard()

    def read_summary(self):
        rows = []
        if RESULTS_FILE.exists():
            with RESULTS_FILE.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                rows = list(reader)
        today = date.today().isoformat()
        today_seconds = sum(int(row.get("sure_saniye") or 0) for row in rows if (row.get("tarih") or "").startswith(today))
        best_net = max([int(row.get("dogru_kelime") or 0) for row in rows] or [0])
        last = rows[-1] if rows else None
        last_score = "-" if not last else f"{last.get('dogru_kelime', '0')} net / %{last.get('hata_orani', '0')}"
        if len(rows) >= 2:
            diff = int(rows[-1].get("dogru_kelime") or 0) - int(rows[-2].get("dogru_kelime") or 0)
            trend = "artış" if diff > 0 else "sabit" if diff == 0 else "düşüş"
        else:
            trend = "veri bekleniyor"
        return {"today_minutes": today_seconds // 60, "best_net": best_net, "last_score": last_score, "trend": trend}

    def show_development(self):
        self.clear()
        self.current_section = "development"
        header = self.make_header("10 Parmak Çalışma", "Temel teknikten süreli teste kadar günlük gelişim çalışmaları.")

        controls = ttk.Frame(self, padding=(14, 12, 14, 10))
        controls.pack(fill="x")
        ttk.Label(controls, text="Çalışma:").pack(side="left")
        ttk.Combobox(
            controls,
            textvariable=self.dev_type_var,
            state="readonly",
            width=24,
            values=[
                "Temel harf çalışması",
                "Sol el çalışması",
                "Sağ el çalışması",
                "Zor harfler",
                "Kelime çalışması",
                "Cümle çalışması",
                "Süreli test",
                "Hata antrenmanı",
            ],
        ).pack(side="left", padx=(6, 12))
        self.add_keyboard_and_time_controls(controls, self.dev_time_var)
        ttk.Button(controls, text="Metin Oluştur", command=self.prepare_development_text).pack(side="left", padx=3)
        ttk.Button(controls, text="Başlat", style="Accent.TButton", command=self.start_session).pack(side="left", padx=3)
        ttk.Button(controls, text="Ana Menü", command=self.show_dashboard).pack(side="right")

        self.build_typing_area()
        self.prepare_development_text()
        header.update()

    def show_katiplik(self):
        self.clear()
        self.current_section = "katiplik"
        self.make_header("Katiplik Sınavına Hazırlık", "Resmi çıkmış metinlerle isteğe bağlı sınav simülasyonu.")

        controls = ttk.Frame(self, padding=(14, 12, 14, 10))
        controls.pack(fill="x")
        ttk.Label(controls, text="Yıl:").pack(side="left")
        years = ["Tümü"] + sorted({item["year"] for item in self.texts}, reverse=True)
        year_combo = ttk.Combobox(controls, textvariable=self.year_var, state="readonly", width=10, values=years)
        year_combo.pack(side="left", padx=(6, 12))
        year_combo.bind("<<ComboboxSelected>>", lambda _event: self.apply_year_filter())

        ttk.Label(controls, text="Metin:").pack(side="left")
        self.text_combo = ttk.Combobox(controls, textvariable=self.text_var, state="readonly", width=28)
        self.text_combo.pack(side="left", padx=(6, 12))
        self.text_combo.bind("<<ComboboxSelected>>", self.pick_selected_text)

        ttk.Label(controls, text="Mod:").pack(side="left")
        ttk.Combobox(controls, textvariable=self.katip_mode_var, state="readonly", width=14, values=list(KATIP_MODES)).pack(side="left", padx=(6, 12))
        ttk.Button(controls, text="Rastgele", command=self.pick_random_text).pack(side="left", padx=3)
        ttk.Button(controls, text="Başlat", style="Accent.TButton", command=self.start_session).pack(side="left", padx=3)
        ttk.Button(controls, text="Ana Menü", command=self.show_dashboard).pack(side="right")

        self.build_typing_area()
        self.apply_year_filter()

    def make_header(self, title, subtitle):
        header = ttk.Frame(self, style="Header.TFrame", padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text=title, style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text=subtitle, style="SmallHeader.TLabel").pack(anchor="w", pady=(4, 0))
        return header

    def add_keyboard_and_time_controls(self, parent, time_var):
        ttk.Label(parent, text="Klavye:").pack(side="left")
        ttk.Combobox(parent, textvariable=self.keyboard_var, state="readonly", width=10, values=["Türkçe Q", "Türkçe F"]).pack(side="left", padx=(6, 12))
        ttk.Label(parent, text="Süre:").pack(side="left")
        ttk.Combobox(parent, textvariable=time_var, state="readonly", width=8, values=list(WORK_MODES)).pack(side="left", padx=(6, 12))

    def build_typing_area(self):
        main = ttk.Frame(self, padding=(14, 0, 14, 14))
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        left = ttk.Frame(main, style="Panel.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.rowconfigure(3, weight=1)
        left.columnconfigure(0, weight=1)

        self.source_label = ttk.Label(left, text="", style="Panel.TLabel")
        self.source_label.grid(row=0, column=0, sticky="w")
        self.target = tk.Text(left, height=10, wrap="word", font=("Segoe UI", 15), padx=12, pady=10)
        self.target.grid(row=1, column=0, sticky="nsew", pady=(6, 12))
        self.target.configure(state="disabled", bg="#f7f9fb", relief="solid", borderwidth=1)

        ttk.Label(left, text="Yazım alanı", style="Panel.TLabel").grid(row=2, column=0, sticky="w")
        self.input = tk.Text(left, height=10, wrap="word", font=("Segoe UI", 15), padx=12, pady=10)
        self.input.grid(row=3, column=0, sticky="nsew", pady=(6, 0))
        self.input.configure(state="disabled", bg="#ffffff", relief="solid", borderwidth=1)
        self.input.bind("<KeyPress>", self.on_keypress)
        for sequence in ("<Control-v>", "<Control-V>", "<Control-c>", "<Control-C>", "<Control-x>", "<Control-X>"):
            self.input.bind(sequence, lambda _event: "break")
        self.input.bind("<Button-3>", lambda _event: "break")

        right = ttk.Frame(main, style="Panel.TFrame", padding=14)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        self.timer_label = ttk.Label(right, text="03:00", style="Timer.TLabel", anchor="center")
        self.timer_label.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.status_label = ttk.Label(right, text="Başlat düğmesine basın. Süre ilk tuş vuruşunda başlar.", style="Panel.TLabel", wraplength=290, justify="center")
        self.status_label.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        self.stats = {}
        labels = [
            ("total_typed", "Yazılan kelime"),
            ("correct", "Doğru kelime"),
            ("wrong", "Hatalı/Fazla"),
            ("skipped", "Atlanan kelime"),
            ("error_rate", "Hata oranı"),
            ("chars", "Vuruş"),
        ]
        for index, (key, title) in enumerate(labels, start=2):
            frame = ttk.Frame(right, style="Panel.TFrame")
            frame.grid(row=index, column=0, sticky="ew", pady=4)
            frame.columnconfigure(0, weight=1)
            ttk.Label(frame, text=title, style="Panel.TLabel").grid(row=0, column=0, sticky="w")
            value = ttk.Label(frame, text="0", style="Stat.TLabel", anchor="e")
            value.grid(row=0, column=1, sticky="e")
            self.stats[key] = value

        ttk.Label(right, text="Sonuç ve hata özeti", style="Panel.TLabel").grid(row=8, column=0, sticky="w", pady=(12, 4))
        self.result_box = tk.Text(right, height=12, wrap="word", font=("Segoe UI", 10), padx=8, pady=8)
        self.result_box.grid(row=9, column=0, sticky="nsew")
        self.result_box.configure(state="disabled", bg="#f7f9fb", relief="solid", borderwidth=1)
        right.rowconfigure(9, weight=1)

    def prepare_development_text(self):
        exercise = self.dev_type_var.get()
        keyboard = self.keyboard_var.get()
        if exercise == "Temel harf çalışması":
            chars = "asdf jklş" if keyboard == "Türkçe Q" else "uiea ütkm"
            text = self.repeat_groups(chars.split(), 45)
        elif exercise == "Sol el çalışması":
            text = self.repeat_groups(list(Q_LEFT if keyboard == "Türkçe Q" else F_LEFT), 90)
        elif exercise == "Sağ el çalışması":
            text = self.repeat_groups(list(Q_RIGHT if keyboard == "Türkçe Q" else F_RIGHT), 90)
        elif exercise == "Zor harfler":
            text = self.repeat_groups(HARD_CHARS.split(), 100)
        elif exercise == "Kelime çalışması":
            text = self.random_words(COMMON_WORDS, 170)
        elif exercise == "Cümle çalışması":
            text = " ".join(random.choice(SENTENCES) for _ in range(30))
        elif exercise == "Hata antrenmanı":
            if not self.wrong_words:
                messagebox.showinfo("Hata antrenmanı", "Henüz kayıtlı hatalı kelime yok. Önce bir çalışma tamamlayın.")
                text = self.random_words(COMMON_WORDS, 120)
            else:
                text = self.random_words([word for word, _count in self.wrong_words.most_common(50)], 160)
        else:
            text = self.random_words(COMMON_WORDS + " ".join(SENTENCES).split(), 220)
        self.set_current_text("10 Parmak", exercise, "Gelişim çalışması", text)
        self.current_seconds = WORK_MODES[self.dev_time_var.get()]
        self.current_strict = False
        self.reset_session()

    def repeat_groups(self, groups, count):
        values = []
        for _ in range(count):
            values.append(random.choice(groups))
        return " ".join(values)

    def random_words(self, source, count):
        return " ".join(random.choice(source) for _ in range(count))

    def start_wrong_word_training_from_dashboard(self):
        self.show_development()
        self.dev_type_var.set("Hata antrenmanı")
        self.prepare_development_text()

    def apply_year_filter(self):
        selected_year = self.year_var.get()
        self.filtered_texts = list(self.texts) if selected_year == "Tümü" else [item for item in self.texts if item["year"] == selected_year]
        self.text_combo.configure(values=[item["title"] for item in self.filtered_texts])
        self.pick_random_text()

    def pick_random_text(self):
        if self.filtered_texts:
            self.set_katip_text(random.choice(self.filtered_texts))

    def pick_selected_text(self, _event=None):
        selected = self.text_var.get()
        for item in self.filtered_texts:
            if item["title"] == selected:
                self.set_katip_text(item)
                return

    def set_katip_text(self, item):
        self.text_var.set(item["title"])
        self.set_current_text(item["year"], item["title"], item["source_url"], item["text"])
        mode = KATIP_MODES[self.katip_mode_var.get()]
        self.current_seconds = mode["seconds"]
        self.current_strict = mode["strict"]
        self.reset_session()

    def set_current_text(self, year, title, source, text):
        self.current_text = {"year": year, "title": title, "source_url": source, "text": text}
        if hasattr(self, "source_label"):
            self.source_label.configure(text=f"Yazılacak metin: {title} | Kaynak: {source}")
            self.target.configure(state="normal")
            self.target.delete("1.0", "end")
            self.target.insert("1.0", text)
            self.target.configure(state="disabled")

    def reset_session(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        self.started_at = None
        self.finished = False
        self.timer_label.configure(text=self.format_time(self.current_seconds))
        self.status_label.configure(text="Başlat düğmesine basın. Süre ilk tuş vuruşunda başlar.")
        self.input.configure(state="normal")
        self.input.delete("1.0", "end")
        self.input.configure(state="disabled")
        self.clear_result_box()
        self.update_stats(compare_words([], [], "", self.current_strict))

    def start_session(self):
        if self.current_section == "development":
            self.prepare_development_text()
        elif self.current_section == "katiplik":
            mode = KATIP_MODES[self.katip_mode_var.get()]
            self.current_seconds = mode["seconds"]
            self.current_strict = mode["strict"]
        self.finished = False
        self.started_at = None
        self.input.configure(state="normal")
        self.input.delete("1.0", "end")
        self.input.focus_set()
        self.status_label.configure(text=f"Hazır. {self.keyboard_var.get()} seçili. İlk harfi yazdığınız anda süre başlar.")
        self.clear_result_box()
        self.update_stats(compare_words(words_of(self.current_text["text"]), [], "", self.current_strict))
        self.timer_label.configure(text=self.format_time(self.current_seconds))

    def on_keypress(self, event):
        if self.finished:
            return "break"
        if event.keysym in {"Control_L", "Control_R", "Shift_L", "Shift_R", "Alt_L", "Alt_R"}:
            return None
        if self.input.cget("state") == "disabled":
            return "break"
        if self.started_at is None and event.char:
            self.started_at = time.monotonic()
            self.status_label.configure(text="Uygulama devam ediyor.")
            self.tick()
        self.after(1, self.refresh_live_stats)
        return None

    def tick(self):
        if not self.started_at or self.finished:
            return
        elapsed = int(time.monotonic() - self.started_at)
        remaining = max(0, self.current_seconds - elapsed)
        self.timer_label.configure(text=self.format_time(remaining))
        self.refresh_live_stats()
        if remaining <= 0:
            self.finish_session()
            return
        self.timer_job = self.after(250, self.tick)

    def refresh_live_stats(self):
        if not self.current_text:
            return
        raw = self.input.get("1.0", "end-1c")
        result = compare_words(words_of(self.current_text["text"]), words_of(raw), raw, self.current_strict)
        self.update_stats(result)

    def finish_session(self):
        self.finished = True
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        self.input.configure(state="disabled")
        raw = self.input.get("1.0", "end-1c")
        result = compare_words(words_of(self.current_text["text"]), words_of(raw), raw, self.current_strict)
        self.update_stats(result)
        self.status_label.configure(text=result.reason)
        self.record_wrong_words(result)
        self.write_result(result)
        self.show_result(result)

    def record_wrong_words(self, result):
        for issue in result.issues:
            if issue.expected:
                self.wrong_words[issue.expected] += 1
        if result.extra_spaces:
            self.wrong_words["fazla boşluk"] += result.extra_spaces
        save_wrong_words(self.wrong_words)

    def update_stats(self, result):
        self.stats["total_typed"].configure(text=str(result.total_typed))
        self.stats["correct"].configure(text=str(result.correct))
        self.stats["wrong"].configure(text=str(result.wrong + result.extra))
        self.stats["skipped"].configure(text=str(result.skipped))
        self.stats["error_rate"].configure(text=f"%{result.error_rate:.1f}")
        self.stats["chars"].configure(text=f"{result.chars_with_spaces} / {result.chars_without_spaces}")

    def show_result(self, result):
        issue_lines = []
        for issue in result.issues[:12]:
            issue_lines.append(f"{issue.kind}: {issue.expected or '-'} -> {issue.typed or '-'}")
        if len(result.issues) > 12:
            issue_lines.append(f"... {len(result.issues) - 12} hata daha")
        lines = [
            "SONUÇ",
            f"Bölüm: {self.current_section}",
            f"Metin: {self.current_text['title']}",
            f"Yazılan kelime: {result.total_typed}",
            f"Doğru/Net kelime: {result.net}",
            f"Hatalı + fazla kelime: {result.wrong + result.extra}",
            f"Atlanan kelime: {result.skipped}",
            f"Fazla boşluk hatası: {result.extra_spaces}",
            f"Hata oranı: %{result.error_rate:.2f}",
            f"Vuruş: {result.chars_with_spaces} boşluklu, {result.chars_without_spaces} boşluksuz",
            result.reason,
        ]
        if issue_lines:
            lines += ["", "HATA ÖZETİ", *issue_lines]
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", "\n".join(lines))
        self.result_box.configure(state="disabled")

    def write_result(self, result):
        fieldnames = [
            "tarih", "bolum", "mod", "klavye", "metin", "sure_saniye", "yazilan_kelime",
            "dogru_kelime", "hatali_kelime", "atlanan_kelime", "hata_orani", "basarili",
        ]
        rows = []
        if RESULTS_FILE.exists():
            with RESULTS_FILE.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                rows = list(reader)
        row = {
            "tarih": time.strftime("%Y-%m-%d %H:%M:%S"),
            "bolum": self.current_section,
            "mod": self.dev_type_var.get() if self.current_section == "development" else self.katip_mode_var.get(),
            "klavye": self.keyboard_var.get(),
            "metin": self.current_text["title"],
            "sure_saniye": self.current_seconds,
            "yazilan_kelime": result.total_typed,
            "dogru_kelime": result.net,
            "hatali_kelime": result.wrong + result.extra,
            "atlanan_kelime": result.skipped,
            "hata_orani": f"{result.error_rate:.2f}",
            "basarili": "evet" if result.passed else "hayir",
        }
        rows.append(row)
        with RESULTS_FILE.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for old in rows:
                writer.writerow({key: old.get(key, "") for key in fieldnames})

    def clear_result_box(self):
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.configure(state="disabled")

    def format_time(self, seconds):
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"


if __name__ == "__main__":
    if not TEXTS_FILE.exists():
        raise SystemExit("texts.json bulunamadı. Önce build_texts.py çalıştırılmalı.")
    app = KeyboardApp()
    app.mainloop()
