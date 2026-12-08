"""First names a case or a template may give a person. One shared pool, so names spread across the bank instead
of each template keeping its own five.

Rules for this list (check.py enforces the first two): no name of one or two letters, none that is also a common
English word a stem might use ("Will", "Grace", "June"), none that reads as a variable or a unit, and a spread of
origins in roughly the mix of US students. A case that names a person uses `{name}` in its text and a template
fills it from NAMES with its own rng.
"""

from __future__ import annotations

__all__ = ["NAMES", "PRONOUN"]

# name: the pronoun a stem may use for that person ("she", "he"), so a template never guesses
PRONOUN: dict[str, str] = {
    "Aaliyah": "she", "Abdul": "he", "Adriana": "she", "Aiko": "she", "Alejandro": "he", "Amara": "she",
    "Andre": "he", "Anika": "she", "Arjun": "he", "Beatriz": "she", "Bilal": "he", "Camila": "she",
    "Carlos": "he", "Chen": "he", "Chiara": "she", "Dalia": "she", "Darius": "he", "Deepa": "she",
    "Devon": "he", "Diego": "he", "Dmitri": "he", "Elena": "she", "Emeka": "he", "Esther": "she",
    "Fatima": "she", "Felipe": "he", "Gabriela": "she", "Hana": "she", "Hassan": "he", "Imani": "she",
    "Ines": "she", "Isaac": "he", "Jamal": "he", "Jasmine": "she", "Javier": "he", "Jin": "he",
    "Kaito": "he", "Kalani": "she", "Kavya": "she", "Keisha": "she", "Kofi": "he", "Laila": "she",
    "Lamar": "he", "Leila": "she", "Liam": "he", "Lucia": "she", "Malik": "he", "Mariam": "she",
    "Mateo": "he", "Mei": "she", "Nadia": "she", "Naveen": "he", "Noor": "she", "Omar": "he",
    "Owen": "he", "Priya": "she", "Rafael": "he", "Rania": "she", "Ravi": "he", "Rosa": "she",
    "Samir": "he", "Sana": "she", "Santiago": "he", "Sofia": "she", "Tariq": "he", "Tomas": "he",
    "Valentina": "she", "Wei": "he", "Yara": "she", "Yusuf": "he", "Zainab": "she", "Zoe": "she",
}
NAMES: tuple[str, ...] = tuple(sorted(PRONOUN))
