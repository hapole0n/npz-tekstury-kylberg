# Tekst wystąpienia – NPZ, projekt 2, Lab11 (poniedziałek 21.12.2026, 10:00, PE 10)

Czas: ok. 5 minut. Oleh – slajdy 01–05, Illia – slajdy 06–10.

## Slajd 01 – Tytuł
**OLEH**
To druga część naszej pracy: Lab11. W Lab10 policzyliśmy cechy tekstury. Teraz pokażemy, jak przygotowaliśmy te dane i jak wybraliśmy najlepsze cechy.

## Slajd 02 – Zadania Lab11
**OLEH**
Mieliśmy trzy zadania. Pierwsze to wstępne przetwarzanie danych. Drugie to selekcja cech, czyli wybór tych najbardziej potrzebnych. Trzecie to ta prezentacja. Zaczęliśmy od 271 cech i zostały 64. Potem ułożyliśmy je od najlepszej do najsłabszej. Mamy dziewięć rankingów i jeden wspólny. W planie projektu to etap czwarty i piąty.

## Slajd 03 – Podział danych
**OLEH**
Najpierw podział danych. Każda klasa to cztery duże zdjęcia, pocięte na fragmenty. Fragmenty jednego zdjęcia są do siebie bardzo podobne. Dlatego trzy całe zdjęcia idą do treningu, a jedno do testu. Uważam, że tylko taki podział pokazuje, jak model zadziała na nowych zdjęciach. Mamy 1200 obrazów do uczenia i 400 do testu. Zdjęć testowych nie użyliśmy w żadnej decyzji.

## Slajd 04 – Losowo czy po zdjęciach
**OLEH**
Sprawdziłem też, czy zwykły losowy podział zawyża wynik. Spodziewałem się dużej różnicy, ale jej nie ma. Metoda kNN przy jednym losowaniu ma 99,7 procent, a po zdjęciach 98,5. Ale to jedno losowanie miało trochę szczęścia. Powtórzyłem je 200 razy i średnia to 98,6 procent. To prawie tyle samo co po zdjęciach. LDA nie myli się ani razu. To dobra wiadomość: cechy działają też na innym zdjęciu tego samego materiału. Podział po zdjęciach zostawiamy, bo jest ostrożniejszy. To tylko szybka kontrola na zdjęciach treningowych.

## Slajd 05 – Wstępne przetwarzanie
**OLEH**
Użyliśmy skryptu prowadzącego. Zmieniliśmy w nim tylko podział danych. MaZda dała 294 kolumny. Usunęliśmy 23 kolumny pomocnicze, bo nie opisują tekstury. Potem standaryzacja: każda cecha ma średnią zero i odchylenie jeden. Liczymy to tylko z danych treningowych. Tych samych liczb użyjemy potem dla nowych zdjęć. Na końcu usunęliśmy 207 cech, bo były bardzo podobne do wcześniejszych. Zostały 64 cechy. O selekcji opowie Illia.

## Slajd 06 – Sześć metod
**ILLIA**
Dziękuję. Użyliśmy sześciu metod z projektu pierwszego. Filtry nie uczą modelu i działają bardzo szybko. Wrappery sprawdzają cechy razem z modelem, więc trwają dłużej. SFS liczył się 22 minuty, a SBS 19 minut. W SFS i SBS zmieniliśmy jedną rzecz. Cechy sprawdzamy na zdjęciu, którego model nie widział. To zmniejsza ryzyko, że metoda wybierze cechy jednego zdjęcia. W filtrach Fisher i ReliefF użyliśmy wersji poprawionej w projekcie pierwszym.

## Slajd 07 – Nasze metody
**ILLIA**
Dodaliśmy trzy własne metody. mRMR szuka cech, które dużo mówią o klasie i nie powtarzają się. L1 to regresja, która zeruje zbędne cechy. Trzecia metoda miesza wartości jednej cechy i patrzy, ile traci model. Każdy ranking policzyliśmy trzy razy, zawsze bez jednego zdjęcia każdej klasy. Tak sprawdzamy, czy jest stabilny. Na końcu dodaliśmy miejsca cech ze wszystkich rankingów. To jest nasz konsensus.

## Slajd 08 – Porównanie rankingów
**ILLIA**
Tabela pokazuje, ile cech z pierwszej dziesiątki mają wspólnych dwie metody. Im ciemniejsze pole, tym więcej wspólnych cech. Fisher i ANOVA dają dokładnie ten sam ranking. Najbardziej inny jest ReliefF. Jedna cecha była w pierwszej dziesiątce zawsze, 27 razy na 27. To wariancja gradientu, czyli jak bardzo zmienia się siła przejść jasności w obrazie. Pierwsza dziesiątka konsensusu to te same cechy co w metodzie RFE.

## Slajd 09 – Szybka kontrola
**ILLIA**
Ile cech wystarczy? Sprawdziliśmy to prostym modelem LDA, tylko na zdjęciach treningowych. Niebieska linia to konsensus, żółta to SFS, a szare to pozostałe metody. Wszystkie szybko rosną i spotykają się blisko stu procent. Pięć cech z konsensusu daje 98 procent, a dziesięć cech 99,4 procent. Potem wynik już prawie nie rośnie. To nie jest wynik końcowy projektu. Przygotowaliśmy też zbiór zewnętrzny, 540 obrazów z sześciu klas, z tymi samymi parametrami. Nie sprawdzaliśmy na nim jeszcze niczego.

## Slajd 10 – Co dalej
**ILLIA**
Podsumujmy. Z 271 cech zostały 64, a w szybkiej kontroli wystarczyło około dziesięciu. Mamy rankingi i gotowe pliki do uczenia. Następny krok to Lab12: uczenie modeli. Potem sprawdzimy je na odłożonych zdjęciach i na nowym zbiorze. Dziękujemy za uwagę. Chętnie odpowiemy na pytania.
