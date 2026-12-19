# Tekst wystąpienia – NPZ, projekt 2, Lab10 (poniedziałek 21.12.2026, 10:00, PE 10)

Czas: ok. 5 minut. Oleh – slajdy 01–05, Illia – slajdy 06–10.

## Slajd 01 – Tytuł
**OLEH**
Dzień dobry. Jesteśmy grupą numer pięć: Oleh Kropyva i Illia Lipsha. Rozpoznajemy produkty spożywcze i materiały naturalne na podstawie tekstury. Dziś pokażemy, jak z obrazów zrobiliśmy liczby, czyli cechy tekstury.

## Slajd 02 – Zadania Lab10
**OLEH**
W Lab10 mieliśmy sześć zadań. Trzeba było wybrać rozmiar ROI, czyli fragmentu obrazu do analizy. Potem wykadrować obrazy, zmniejszyć je, zamienić na skalę szarości i policzyć cechy tekstury. Szóste zadanie to ta prezentacja. Wszystkie zadania są zrobione. W planie projektu to etap drugi i trzeci.

## Slajd 03 – Wielkość wzorców
**OLEH**
Najpierw sprawdziliśmy, jak duży jest wzór na każdej teksturze. Niebieska kropka to okres, czyli co ile pikseli wzór się powtarza. Żółty kwadrat to rozmiar ziarna. Każdą klasę zmierzyliśmy na 160 obrazach. Najmniejszy okres ma sezam, 26 pikseli. Największy ma ryż biały, 112 pikseli. W ROI musi zmieścić się kilka powtórzeń. Warianty do sprawdzenia dobraliśmy tylko według zdjęć treningowych. Mały wycinek stu pikseli z dużego obrazu nie wystarczy.

## Slajd 04 – Rozmiar ROI
**OLEH**
Prowadzący powiedział, że 331 pikseli to za dużo obliczeń dla naszego komputera. Zalecił 50, 75 albo 100 pikseli i tak zrobiliśmy. Sprawdziliśmy pięć wariantów, po 300 obrazów każdy. Użyliśmy tylko zdjęć treningowych: model uczył się na dwóch zdjęciach klasy, a trzecie służyło do sprawdzenia. Cały obraz zmniejszony do 100 pikseli dał wynik 0,985, a zmniejszony do 75 pikseli 0,981. To praktycznie to samo. Zasadę ustaliliśmy wcześniej: przy różnicy poniżej jednego punktu procentowego bierzemy mniejszy rozmiar, czyli 75. Najgorszy był mały wycinek bez zmniejszania.

## Slajd 05 – Kadrowanie
**OLEH**
Na górze widać cały obraz, a pod nim gotowe ROI. Kadr obejmuje cały obraz, 331 pikseli, i zmniejszamy go do 75. Dlatego z jednego obrazu mamy jeden ROI, a razem 1600. Wzór po zmniejszeniu nadal jest dobrze widoczny. Nie dodajemy sztucznych kopii obrazów. Teraz Illia powie, co robimy dalej z każdym ROI.

## Slajd 06 – Skala szarości i jasność
**ILLIA**
Dziękuję. Każdy ROI zapisujemy w skali szarości, 8 bitów na piksel. Potem wyrównujemy jasność: średnia 127 i odchylenie 40, tak jak w bazie Kylberg. Po co? Nowe zdjęcie może być jaśniejsze albo ciemniejsze. Po wyrównaniu jasność mniej przeszkadza i model patrzy głównie na teksturę. Na końcu zapisujemy plik BMP dla programu MaZda i sprawdzamy każdy plik piksel po pikselu.

## Slajd 07 – Uczciwy test
**ILLIA**
To ważna decyzja Oleha. Każda klasa to cztery duże zdjęcia, pocięte na 40 fragmentów. Oleh mówi tak: „Uważam, że fragmenty jednego zdjęcia nie mogą być i w uczeniu, i w teście. Są bardzo podobne, więc wynik byłby za dobry”. Dlatego jedno całe zdjęcie z każdej klasy odłożyliśmy do testu. Wylosowaliśmy je przed eksperymentami. Mamy 1200 obrazów do uczenia i 400 do testu.

## Slajd 08 – Cechy tekstury
**ILLIA**
Cechy policzył program MaZda, z tymi samymi ustawieniami co w projekcie pierwszym. Dla każdego ROI mamy 271 cech. Najwięcej, bo 220, pochodzi z macierzy współwystępowania. Ona mówi, jak często obok siebie leżą dane poziomy szarości. Obliczenia trwały 49 minut, bez żadnej awarii. Wszystkie raporty połączył skrypt prowadzącego. Wyniki są w jednym pliku: 1600 wierszy i 295 kolumn.

## Slajd 09 – Zbiór zewnętrzny
**ILLIA**
Chcemy też sprawdzić model na zupełnie nowych zdjęciach. Znaleźliśmy drugi zbiór, który współtworzył Gustaf Kylberg. Zdjęcia są z 2012 roku. Ma sześć z naszych dziesięciu klas, po jednej próbce. Sezam rozpoznaliśmy sami, na oko. Brakuje ryżu arborio, piasku, trawy i granitu. Na rysunku po lewej jest nasz zbiór, a po prawej nowe zdjęcia. Siemię lniane wygląda tam inaczej, więc to będzie trudny test. Tego zbioru użyjemy dopiero na samym końcu. Nie pomaga nam w żadnej decyzji.

## Slajd 10 – Co dalej
**ILLIA**
Podsumujmy. Mamy rozmiar ROI, 1600 obrazów i 271 cech dla każdego z nich. Mamy też uczciwy test i zbiór zewnętrzny. Następny krok to Lab11: przygotowanie danych i selekcja cech, czyli wybór tych najbardziej potrzebnych. Potem będziemy uczyć modele. Dziękujemy za uwagę. Chętnie odpowiemy na pytania.
