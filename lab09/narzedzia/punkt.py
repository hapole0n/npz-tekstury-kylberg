"""Aktualizacja bloku „Punkt kontrolny” w POSTEP.md (+ wpis w dzienniku, opcjonalnie stan fazy).
Użycie: punkt.py FAZA "gotowe" "następny krok" "wpis do dziennika" [NR_FAZY_ZROBIONEJ "uwagi"] [--pytania "..."]"""
import re
import sys
from datetime import datetime
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "POSTEP.md"
a = sys.argv[1:]
pytania = "–"
if "--pytania" in a:
    i = a.index("--pytania"); pytania = a[i + 1]; del a[i:i + 2]
faza, gotowe, nastepny, wpis = a[:4]
teraz = datetime.now().strftime("%Y-%m-%d %H:%M")
t = p.read_text(encoding="utf-8")
blok = (f"## Punkt kontrolny\n- Data i godzina: {teraz}\n- Bieżąca faza: {faza}\n- Gotowe: {gotowe}\n"
        f"- **Następny krok:** {nastepny}\n- Otwarte pytania do użytkownika: {pytania}\n\n")
t = re.sub(r"## Punkt kontrolny\n.*?\n\n", lambda m: blok, t, count=1, flags=re.S)
if len(a) >= 6:
    nr, uwagi = a[4], a[5]
    t = re.sub(rf"^\| {nr}\. ([^|]*)\| [^|]*\| [^|]*\|$", lambda m: f"| {nr}. {m.group(1)}| ✅ | {uwagi} |", t, count=1, flags=re.M)
if wpis:
    t = t.rstrip("\n") + f"\n- {teraz} – {wpis}\n"
p.write_text(t, encoding="utf-8")
