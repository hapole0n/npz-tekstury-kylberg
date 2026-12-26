[English](README.md) | **Polski**

![Nazwa projektu, a obok dziesięć rysowanych materiałów, które się odwracają i pokazują odpowiedzi: dobre na nowych zdjęciach, złe na drugim zbiorze](docs/assets/banner.webp)

*Kafelki są rysunkami, a odpowiedzi na nich są zmierzone.*

[![CI](https://github.com/hapole0n/npz-tekstury-kylberg/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/npz-tekstury-kylberg/actions/workflows/ci.yml)
[![Kod: MIT](https://img.shields.io/badge/kod-MIT-000080)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-008080)](pyproject.toml)

# Dziesięć materiałów rozpoznawanych po teksturze

Na przedmiocie Naukowy projekt zespołowy na Politechnice Lubelskiej uczymy z Illią Lipshą klasyfikator, który po teksturze małego
szarego obrazu nazywa jeden z dziesięciu materiałów, od czerwonej soczewicy po granit. Na zdjęciach, których nie widział, ma rację
w **395 przypadkach na 400, czyli 98,8%**. Na sześciu z tych materiałów z drugiego zbioru ma rację w **90 przypadkach na 540, czyli
16,7%**. Prawie wszystko nazywa tam białym ryżem albo soczewicą. Program, który zawsze odpowiada "biały ryż", miałby ten sam wynik,
a daleko od danych treningowych ten klasyfikator tak właśnie działa ([dlaczego](#dlaczego-drugi-zbiór-psuje-wynik)).

Przy takich danych zwykle trzeba uważać, żeby kawałki jednego zdjęcia nie trafiły i do uczenia, i do testu. Pilnowaliśmy tego od
początku. Okazało się, że ten błąd kosztowałby mniej niż punkt procentowy, a zmiana zbioru kosztuje 82.

![Mapa obrazów: zdjęcia testowe trafiają w grupy zdjęć treningowych, a większość obrazów z drugiego zbioru leży między nimi](docs/assets/map.webp)

*Każda kropka to jeden obraz. Odłożone zdjęcia trafiają we właściwe grupy. Większość obrazów z drugiego zbioru (krzyżyk oznacza złą
odpowiedź) leży między grupami. Strzałki zaczynają się tam, gdzie materiał powinien się znaleźć. Biały ryż tylko pozornie jest na
swoim miejscu: dwie osie nie pokazują, jak daleko leży od zdjęć treningowych we wszystkich dziesięciu cechach
([dlaczego](#dlaczego-drugi-zbiór-psuje-wynik)).*

## Wyniki

Obrazy pochodzą z bazy [Kylberg Texture Dataset](https://kylberg.org/kylberg-texture-dataset-v-1-0/): dziesięć materiałów, po cztery
duże zdjęcia, każde pocięte na 40 części. W grudniu, zanim policzyliśmy cechy, wylosowaliśmy i odłożyliśmy po jednym zdjęciu
każdego materiału. Drugi zbiór to Kylberg Sintorn Rotation Dataset (KSRD), z którego pasuje sześć materiałów. Oba zbiory
powstały tym samym modelem aparatu, w tej samej rozdzielczości. Odległość od materiału nie jest podana.

| Test | Dobre odpowiedzi | Dokładność |
|---|---|---|
| Zdjęcia treningowe, kolejno odkładane jedno z trzech | 1197 z 1200 | 99,8% |
| Dziesięć odłożonych zdjęć (to nie jest ślepy test, patrz niżej) | 395 z 400 | 98,8%, przedział 95% od 96,8 do 100% |
| Każde z 40 zdjęć raz jako nieznane | 1589 z 1600 | 99,3% |
| KSRD, sześć materiałów | 90 z 540 | 16,7% |

Przedział policzyłem, losując ponownie całe zdjęcia, bo 40 części jednego zdjęcia nie jest 40 niezależnymi przypadkami.

![Odpowiedzi dla każdego materiału na odłożonych zdjęciach i w KSRD](docs/assets/confusion.png)

Na nowych zdjęciach najtrudniejszy jest piasek: 36 z 40, dwa razy pomylony z sezamem i dwa razy z granitem. W KSRD soczewica, siemię
lniane i płatki owsiane są dla programu białym ryżem, a sezam soczewicą.

Klasyfikator to maszyna wektorów nośnych z dziesięcioma cechami. Porównałem pięć klasyfikatorów z 5, 10, 20 i wszystkimi 64 różnymi
cechami i wybrałem najlepszą średnią na zdjęciach treningowych, a przy remisie mniejszą liczbę cech. Zanim zapisałem tę regułę,
widziałem już wyniki testów, dlatego podaję zakres dla wszystkich 20 wariantów: od 90,5 do 99,3% na odłożonych zdjęciach i od 16,5 do
39,3% na KSRD. Na KSRD najlepsza jest liniowa analiza dyskryminacyjna, z 20 cechami albo ze wszystkimi. Żaden wybór nie zmienia
wniosku.

## Czy losowy podział zawyża wynik

![Dokładność przy losowaniu pojedynczych obrazów i całych zdjęć dla trzech klasyfikatorów](docs/assets/splits.png)

Zawyża, ale mało. Przy trzech zdjęciach materiału w uczeniu wybrany klasyfikator osiąga 99,8% na losowo wybranych częściach i 99,5% na
całych nieznanych zdjęciach (średnie z 200 losowań). Przy jednym zdjęciu różnica rośnie do 1,7 punktu: 99,4% i 97,7%. Zdjęcia jednego
materiału zrobiono tym samym aparatem, w tym samym świetle i z tej samej odległości, więc nowe zdjęcie niewiele się różni od
poprzednich. Podział po zdjęciach nadal jest właściwy, ale nie pokaże, co się stanie na innym zbiorze.

## Dlaczego drugi zbiór psuje wynik

![Odległość każdej cechy od zdjęć treningowych dla odłożonych zdjęć i dla KSRD](docs/assets/shift.png)

![Największa wartość jądra dla każdego obrazu: odłożone zdjęcia są blisko 1, siemię lniane i biały ryż z KSRD blisko 0 i wszystkie zostały nazwane białym ryżem](docs/assets/kernel.png)

1. Duża część KSRD leży za daleko od danych treningowych. Klasyfikator porównuje obraz z obrazami treningowymi, a jego jądro daje 1
   dla takiego samego i prawie 0 dla odległego. Gdy wszystkie wartości są bliskie 0, zostają same stałe maszyny i odpowiedź jest
   zawsze ta sama, tutaj biały ryż. Dla 210 z 540 obrazów największa wartość jądra jest mniejsza niż 0,05 i wszystkie 210 program
   nazwał białym ryżem. Należą do nich wszystkie dobre odpowiedzi, czyli 90. Odległość od najbliższego wektora nośnego
   (obrazu treningowego, który klasyfikator zachował do porównań), liczona po skalowaniu cech, ma dla białego ryżu z KSRD medianę
   12,7, a dla odłożonych zdjęć 0,87. Te 90 trafień to więc stała odpowiedź, a ryżu program nie rozpoznał.
2. W zdjęciach treningowych cechy jednego materiału zmieniają się bardzo mało. Średnie dziesięciu cech na odłożonych zdjęciach leżą
   0,1 do 0,4 odchylenia od średniej treningowej, a w KSRD 1,3 do 10,1 odchylenia.
3. Cechy przesuwają się razem. Kurtosis, S(1,0)AngScMom, S(2,2)AngScMom, S(2,2)InvDfMom i Horzl_GLevNonU rosną we wszystkich sześciu
   materiałach, każda co najmniej o 2,3 odchylenia, a Kurtosis o 5 do 58. Kurtosis opisuje rozkład poziomów szarości. Każdy obraz miał
   wyrównaną średnią i odchylenie, a mimo to ten rozkład ma w KSRD inny kształt.
4. W samym KSRD materiały da się odróżnić. Ten sam przepis uczony na ośmiu obrotach i sprawdzany na dziewiątym daje 98,0%. To wciąż te
   same sześć próbek, więc ta liczba mówi tylko tyle, że cechy coś o materiale niosą.
5. Gdy KSRD przeskaluję jego własną średnią i odchyleniem, bez etykiet, dokładność rośnie z 16,7 do 46,9%. Gdy do wyboru jest tylko
   sześć wspólnych materiałów, rośnie z 40,4 do 52,0%. Część przesunięcia jest więc wspólna dla wszystkich materiałów.
6. Wspólne powiększenie nie jest przyczyną. Kontrast sąsiednich pikseli w KSRD wynosi od 0,81 do 1,14 kontrastu w bazie Kylberg, dla
   jednych materiałów mniej, dla innych więcej. Porównanie odległości 1 i 2 pikseli z 2 i 4 pogorszyło wynik. Dla pojedynczych
   materiałów możliwe są różnice do około 20%: powiększenie, które najlepiej pasuje do kontrastu w odległościach od 1 do 5, wynosi
   zależnie od materiału od 0,85 do 1,20.

Punkt 1 dotyczy maszyny wektorów nośnych. Najlepsza analiza dyskryminacyjna ma na KSRD 39,3% i myli się inaczej. Tych przyczyn
szukałem, gdy znałem już zły wynik, więc wyjaśniają go, ale nie poprawiają. Nie wiem, skąd bierze się samo przesunięcie: może to być
na przykład światło, ekspozycja, próbki albo sposób zapisu plików.

## Mniej cech

![Kolejne cechy odpadają: obie krzywe dla bazy Kylberg są wysoko do około dziewięciu cech, krzywa dla KSRD cały czas nisko](docs/assets/selection.webp)

MaZda, program używany na zajęciach, daje 271 cech tekstury. 207 z nich powtarza inną cechę (korelacja powyżej 0,9 na zdjęciach
treningowych), zostają 64. Dziewięć cech wystarcza, żeby na odłożonych zdjęciach mieć 98,3%, a trzy dają 91,3%. Na KSRD dokładność
wynosi od 14 do 27% przy każdej liczbie cech. Skalowanie, filtr korelacji i ranking są powtarzane w każdym foldzie.

## Te same cechy bez programu MaZda

MaZda to zamknięty program dla Windows. `kylbergtex.features` liczy te same 271 cech w numpy, pod tymi samymi nazwami. Kod pochodzi z
naszego [pierwszego projektu](https://github.com/hapole0n/npz-zmiany-skorne) i tam jest porównany z programem MaZda. Tutaj testy
sprawdzają go na wartościach wzorcowych IBSI i z biblioteką scikit-image. Wszystkie liczby powyżej są z tabel programu MaZda, bo
obrazów nie ma w repozytorium, poza małymi przykładami w slajdach i raporcie z grudnia. Na tych obrazach obu programów nie
porównywałem.

![Trawa, żwir i cegły z mapą lokalnego kontrastu](docs/assets/feature_maps.webp)

*Lokalny kontrast na trzech zdjęciach na licencji CC0 z biblioteki scikit-image. Nie należą do danych projektu.*

## Co poszło źle i co zmieniłem

| Co było źle | Po czym to widać | Co zrobiłem |
|---|---|---|
| Jeden losowy podział wyglądał jak dowód na przeciek danych. | najbliżsi sąsiedzi: 99,7% w jednym losowaniu, 98,5% po zdjęciach, ale 98,6% średnio z 200 losowań | każde porównanie podziałów powtarzam 200 razy |
| W grudniu napisaliśmy, że cechy działają też na innym zdjęciu materiału, i na tym skończyliśmy. | tam 98,8%, na KSRD 16,7% | drugi zbiór jest na początku tej strony |
| 90 dobrych odpowiedzi wyglądało na rozpoznany ryż. | wszystkie 90 leżą tam, gdzie jądro jest mniejsze niż 0,05, a tam każdy obraz dostaje odpowiedź "biały ryż" | zmierzyłem wartości jądra, jest wykres i test |
| 540 obrazów z KSRD wygląda na duży test. | to sześć próbek w dziewięciu obrotach, a każdy obrót daje te same 16,7% | dla KSRD podaję same liczby, bez przedziału |
| Podejrzewałem, że KSRD jest tylko powiększony. | podwojone odległości: 3,9% zamiast 19,6% (analiza dyskryminacyjna) | odrzuciłem ten pomysł, a test został w `results.json` |
| Skrypty z zajęć wymagają programu MaZda, obrazów i plików, których nie możemy opublikować. | po sklonowaniu nie dało się powtórzyć wyników | pakiet, tabele, testy i jedno polecenie |

## Jak uruchomić

```bash
git clone https://github.com/hapole0n/npz-tekstury-kylberg.git
cd npz-tekstury-kylberg
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
kylbergtex reproduce                                   # 395 z 400 i 90 z 540
kylbergtex features zdjecie.jpg                        # 271 cech tekstury własnego zdjęcia
python -m pytest
```

`kylbergtex experiments` mierzy wszystko od nowa i zapisuje [`results.json`](results.json). Na dwóch zajętych rdzeniach trwa to około
ośmiu minut. `python tools/make_assets.py` rysuje obrazki (wymaga `.[notebook]`). Krótki przegląd z wynikami jest w
[`notebooks/two_datasets.ipynb`](notebooks/two_datasets.ipynb).

## Struktura

| Folder | Zawartość |
|---|---|
| `src/kylbergtex/` | tabele, podziały, klasyfikatory, eksperymenty, wiersz poleceń, `features/` |
| `tests/` | testy (54): żadnego zdjęcia po obu stronach, wartości wzorcowe, zapisane wyniki, liczby z tej strony |
| `lab09/`, `lab10/`, `lab11/` | prace z zajęć: wybór klas, obrazy i MaZda, czyszczenie i dziewięć rankingów |
| `raport/` | szkic raportu |
| `docs/` | [karta danych](docs/DATA_CARD.md) (po angielsku), [przebieg zajęć](docs/PRZEBIEG.md) |

## Ograniczenia

- W teście jest dziesięć zdjęć, a w KSRD sześć próbek. Inne próbki tych samych materiałów mogą dać inne liczby.
- Rozmiar obrazu i klasyfikator wybraliśmy na zdjęciach treningowych. Test, w którym każde zdjęcie jest raz nieznane, używa ich
  ponownie, więc jego 99,3% jest trochę za dobre.
- Nie wiemy, czy ziarna w KSRD są tej samej odmiany co w bazie Kylberg.
- Ustawienia klasyfikatorów są stałe, niczego nie stroiłem. Nie sprawdzałem sieci neuronowej.
- Obrazy z jednego zbioru były zapisane jako JPG, z drugiego nie.

Pomysły na później: uczenie na kilku zbiorach naraz, cechy mniej zależne od światła i ostrości oraz własne zdjęcia.

## O projekcie

Naukowy projekt zespołowy, projekt drugi, studia magisterskie, Politechnika Lubelska, semestr zimowy 2026/27. Prace z zajęć
przygotowali Oleh Kropyva i Illia Lipsha. Pakiet, test końcowy i test na drugim zbiorze doszły 26 grudnia 2026 i odpowiadam za nie
tylko ja. Commity z zajęć, od 11 do 19 grudnia, są bez zmian.

Pakiet, testy i narzędzia (`src/`, `tests/`, `tools/`, `notebooks/`) są na [licencji MIT](LICENSE). Prace z zajęć w `lab09/`,
`lab10/`, `lab11/` i `raport/` należą do Oleha Kropyvy i Illii Lipshy i nie mają jeszcze otwartej licencji, przed użyciem proszę
zapytać. Licencja nie obejmuje też obrazów z baz Kylberg i KSRD, policzonych z nich tabel, znaków i czcionek. Dla obrazów
znaleźliśmy tylko prośbę o cytowanie, dlatego w filmach są rysunki. Źródła i cytowania są w [karcie danych](docs/DATA_CARD.md).

G. Kylberg, *The Kylberg Texture Dataset v. 1.0*, Centre for Image Analysis, Swedish University of Agricultural Sciences and
Uppsala University, External report (Blue series) No. 35, 2011.

Kontakt: mail@kropyva.com
