import csv
from pathlib import Path
import streamlit as st

DATA_FILE = Path("animals.csv")
FIELDNAMES = ["tag_id", "name", "animal_type", "breed", "age", "weight_kg", "notes"]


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
    st.subheader("Single Animal Profile")

    with st.form("animal_profile_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            tag_id = st.text_input("Tag ID", placeholder="COW-01")
            animal_type = st.selectbox("Animal Type", ["Cow", "Buffalo", "Goat", "Sheep", "Other"])
            age = st.text_input("Age", placeholder="e.g. 3 years")
        with col2:
            name = st.text_input("Name (Optional)", placeholder="e.g. Rani")
            breed = st.text_input("Breed", placeholder="e.g. Sahiwal")
            weight_kg = st.text_input("Weight (kg)", placeholder="e.g. 320")

        notes = st.text_area("Health / Vaccination Notes", placeholder="Last vaccine, checkup, milk notes...")
        submitted = st.form_submit_button("Save Animal Profile")

    if submitted:
        if not tag_id.strip():
            st.error("Please enter a Tag ID.")
            return
        _save_animal({
            "tag_id": tag_id.strip(),
            "name": name.strip(),
            "animal_type": animal_type,
            "breed": breed.strip(),
            "age": age.strip(),
            "weight_kg": weight_kg.strip(),
            "notes": notes.strip(),
        })
        st.success(f"Saved profile for {tag_id.strip()}.")

    animals = _load_animals()
    if animals:
        st.markdown("### Saved Animals")
        st.dataframe(animals, use_container_width=True)
    else:
        st.info("No animal profiles saved yet.")
