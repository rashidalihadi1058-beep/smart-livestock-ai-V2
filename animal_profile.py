import csv
from pathlib import Path
import streamlit as st

DATA_FILE = Path("animals.csv")
FIELDNAMES = ["tag_id", "name", "animal_type", "breed", "age", "weight_kg", "notes"]

TEXTS = {
    "en": {
        "lang_label": "Language",
        "title": "Single Animal Profile",
        "tag_id": "Tag ID",
        "tag_placeholder": "COW-01",
        "animal_type": "Animal Type",
        "types": ["Cow", "Buffalo", "Goat", "Sheep", "Other"],
        "age": "Age",
        "age_placeholder": "e.g. 3 years",
        "name": "Name (Optional)",
        "name_placeholder": "e.g. Rani",
        "breed": "Breed",
        "breed_placeholder": "e.g. Sahiwal",
        "weight": "Weight (kg)",
        "weight_placeholder": "e.g. 320",
        "notes": "Health / Vaccination Notes",
        "notes_placeholder": "Last vaccine, checkup, milk notes...",
        "save": "Save Animal Profile",
        "missing_tag": "Please enter a Tag ID.",
        "saved": "Saved profile for {tag_id}.",
        "saved_heading": "Saved Animals",
        "empty": "No animal profiles saved yet.",
    },
    "ur": {
        "lang_label": "زبان",
        "title": "جانور کی انفرادی پروفائل",
        "tag_id": "ٹیگ آئی ڈی",
        "tag_placeholder": "COW-01",
        "animal_type": "جانور کی قسم",
        "types": ["گائے", "بھینس", "بکری", "بھیڑ", "دیگر"],
        "age": "عمر",
        "age_placeholder": "مثلاً 3 سال",
        "name": "نام (اختیاری)",
        "name_placeholder": "مثلاً رانی",
        "breed": "نسل",
        "breed_placeholder": "مثلاً ساہیوال",
        "weight": "وزن (کلوگرام)",
        "weight_placeholder": "مثلاً 320",
        "notes": "صحت / ویکسینیشن نوٹس",
        "notes_placeholder": "آخری ویکسین، معائنہ، دودھ کے نوٹس...",
        "save": "پروفائل محفوظ کریں",
        "missing_tag": "براہ کرم ٹیگ آئی ڈی درج کریں۔",
        "saved": "{tag_id} کی پروفائل محفوظ ہو گئی۔",
        "saved_heading": "محفوظ شدہ جانور",
        "empty": "ابھی تک کوئی پروفائل محفوظ نہیں ہوئی۔",
    },
    "roman": {
        "lang_label": "Zaban",
        "title": "Single Animal Profile",
        "tag_id": "Tag ID",
        "tag_placeholder": "COW-01",
        "animal_type": "Janwar ki Qisam",
        "types": ["Gaaye", "Bhains", "Bakri", "Bher", "Digar"],
        "age": "Umar",
        "age_placeholder": "maslan 3 saal",
        "name": "Naam (Ikhtiyari)",
        "name_placeholder": "maslan Rani",
        "breed": "Nasal",
        "breed_placeholder": "maslan Sahiwal",
        "weight": "Wazan (kg)",
        "weight_placeholder": "maslan 320",
        "notes": "Sehat / Vaccination Notes",
        "notes_placeholder": "Aakhri vaccine, checkup, doodh ke notes...",
        "save": "Profile Mehfooz Karein",
        "missing_tag": "Barah-e-karam Tag ID likhein.",
        "saved": "{tag_id} ki profile mehfooz ho gayi.",
        "saved_heading": "Mehfooz Shuda Janwar",
        "empty": "Abhi tak koi profile mehfooz nahi hui.",
    },
}

TYPE_MAP = {
    "گائے": "Cow",
    "Gaaye": "Cow",
    "Cow": "Cow",
    "بھینس": "Buffalo",
    "Bhains": "Buffalo",
    "Buffalo": "Buffalo",
    "بکری": "Goat",
    "Bakri": "Goat",
    "Goat": "Goat",
    "بھیڑ": "Sheep",
    "Bher": "Sheep",
    "Sheep": "Sheep",
    "دیگر": "Other",
    "Digar": "Other",
    "Other": "Other",
}


def _detect_initial_lang() -> str:
    for key in ("lang", "language", "selected_language"):
        val = str(st.session_state.get(key, "")).lower()
        if "roman" in val:
            return "roman"
        if "ur" in val or "اردو" in val:
            return "ur"
        if "en" in val or "eng" in val:
            return "en"
    return "ur"


def _load_animals() -> list[dict[str, str]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _save_animal(row: dict[str, str]) -> None:
    file_exists = DATA_FILE.exists()
    with DATA_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def render_animal_profiles() -> None:
    options = ["ur", "roman", "en"]
    labels = {"ur": "اردو", "roman": "Roman Urdu", "en": "English"}
    default_lang = _detect_initial_lang()

    top_left, top_right = st.columns([3, 1])
    with top_right:
        lang = st.selectbox(
            TEXTS[default_lang]["lang_label"],
            options=options,
            index=options.index(default_lang),
            format_func=lambda x: labels[x],
            key="animal_profile_lang",
        )

    t = TEXTS[lang]

    with top_left:
        st.subheader(t["title"])

    with st.form("animal_profile_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            tag_id = st.text_input(t["tag_id"], placeholder=t["tag_placeholder"])
            animal_type = st.selectbox(t["animal_type"], t["types"])
            age = st.text_input(t["age"], placeholder=t["age_placeholder"])
        with col2:
            name = st.text_input(t["name"], placeholder=t["name_placeholder"])
            breed = st.text_input(t["breed"], placeholder=t["breed_placeholder"])
            weight_kg = st.text_input(t["weight"], placeholder=t["weight_placeholder"])

        notes = st.text_area(t["notes"], placeholder=t["notes_placeholder"])
        submitted = st.form_submit_button(t["save"])

    if submitted:
        clean_tag = tag_id.strip()
        if not clean_tag:
            st.error(t["missing_tag"])
            return
        _save_animal({
            "tag_id": clean_tag,
            "name": name.strip(),
            "animal_type": TYPE_MAP.get(animal_type, animal_type),
            "breed": breed.strip(),
            "age": age.strip(),
            "weight_kg": weight_kg.strip(),
            "notes": notes.strip(),
        })
        st.success(t["saved"].format(tag_id=clean_tag))

    animals = _load_animals()
    if animals:
        st.markdown(f"### {t['saved_heading']}")
        st.dataframe(animals, use_container_width=True)
    else:
        st.info(t["empty"])
