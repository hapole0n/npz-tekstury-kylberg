# Przebieg zajęć: rozpoznawanie produktów spożywczych i materiałów naturalnych na podstawie tekstury

Opis projektu z zajęć w stanie z 19 grudnia 2026. Opis pakietu i wyniki testu końcowego: [README.pl.md](../README.pl.md).

Naukowy projekt zespołowy, projekt 2 - Politechnika Lubelska, Wydział Elektrotechniki i Informatyki, semestr zimowy 2026/27.
Grupa nr 5: **Oleh Kropyva, Illia Lipsha**.

## Zbiór danych
10 klas z bazy Kylberg (po 160 obrazów 331 × 331 px, odcienie szarości), pobranych w ramach
[Textures Classification Dataset](https://github.com/abin24/Textures-Dataset): soczewica czerwona, siemię lniane, płatki owsiane,
cukier perłowy, ryż biały, ryż arborio, sezam, piasek, trawa, granit. Każda klasa to 4 duże zdjęcia pocięte na 40 fragmentów.

Autorzy bazy nie podają licencji, proszą o cytowanie: G. Kylberg, *The Kylberg Texture Dataset v. 1.0*, Centre for Image Analysis,
Swedish University of Agricultural Sciences and Uppsala University, External report (Blue series) No. 35, 2011
([strona bazy](https://kylberg.org/kylberg-texture-dataset-v-1-0/)). Dlatego zdjęć nie ma w repozytorium.

## Etapy
| Etap | Folder | Stan |
|---|---|---|
| Lab09 - zbiór, temat, wybór klas | `lab09/` | gotowe |
| Lab10 - ROI, skala szarości, cechy tekstury (MaZda) | `lab10/` | gotowe |
| Lab11 - przetwarzanie danych, selekcja cech | `lab11/` | gotowe |

## Jak odtworzyć (Windows, Python 3.13)
```powershell
cd lab10
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
```
Zdjęcia trzeba pobrać osobno do `lab09\zbior_roboczy\` (układ folderów: `lab09\narzedzia\faza5.py`). Cechy liczy program MaZda 4.6.
Skrypty prowadzącego (m.in. `ekstrakcjaDanych.py`, który łączy raporty w `data_full.csv`) nie są publikowane.
