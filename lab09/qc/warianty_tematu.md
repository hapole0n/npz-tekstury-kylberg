# Faza 4 – trzy warianty tematu (do wyboru przez użytkownika)

Podgląd: `qc\arkusze\warianty_tematu.png` (po 2 fragmenty na klasę: z 1. i 4. zdjęcia).

## Dlaczego wszystkie warianty z bazy Kylberg
- Jedna baza = jednakowa akwizycja (Canon EOS 550D, jedno oświetlenie, ta sama odległość) → model uczy się tekstury, a nie „której bazy/kamery”
  (lekcja z projektu 1: czarna ramka).
- Obrazy w odcieniach szarości, jasność wyrównana (średnia 127, odchylenie 40) – MaZda pracuje na jasności, więc jasność nie zdradza klasy.
- Każda klasa ma 160 obrazów (≥ 80 pod podział 70/30 i 10-krotną walidację), klasy równe.
- KTH odpada: kolor, liczności 50–513, różne próbki w klasie, duplikaty (cotton, linen). UIUC odpada: 40 obrazów na klasę (< 80).
- Ryzyko wspólne: 4 zdjęcia na klasę × 40 fragmentów → na dalszych etapach podział grupowy (całe zdjęcie w jednym zbiorze).

## A (rekomendowany): Rozpoznawanie produktów spożywczych i materiałów naturalnych na podstawie tekstury
- Po co: kontrola jakości i sortowanie surowców (np. rozpoznanie ziarna na taśmie produkcyjnej). Te same metody służą do kontroli powierzchni.
- Klasy (Kylberg, 10 × 160 = 1600): lentils1 (soczewica czerwona), linseeds1 (siemię lniane), oatmeal1 (płatki owsiane),
  pearlsugar1 (cukier perłowy), rice1 (ryż biały), rice2 (ryż arborio), sesameseeds1 (sezam), sand1 (piasek), grass1 (trawa),
  stone1 (granit).
- Plusy: najczystsze klasy (oceny wzrokowe 4–5, bez wad poza pojedynczymi fragmentami), zadanie nie banalne: rice1–rice2,
  linseeds1–sesameseeds1, pearlsugar1–sand1.
- Ryzyka: grass1 – zmienna treść (trawa i koniczyna), pojedyncze nieostre fragmenty; temat łączy żywność z powierzchniami naturalnymi.

## B: Rozpoznawanie tkanin i materiałów obiciowych na podstawie tekstury
- Po co: sortowanie tekstyliów (np. w recyklingu) i kontrola wyrobów włókienniczych.
- Klasy (Kylberg, wszystkie 10 klas tkanin, 1600): blanket1, blanket2 (koc tkany), canvas1 (płótno lniane), cushion1 (tkanina poduszki),
  rug1 (dywan z długim włosiem), scarf1, scarf2 (szalik tkany), screen1 (tkanina na parawanie), seat1, seat2 (tkanina obiciowa krzesła).
- Plusy: najbardziej spójny temat, praktyczne zastosowanie, przykład prowadzącego („tkaniny”).
- Ryzyka: blanket2 to wzór, nie tekstura (prawie identyczne fragmenty, prześwietlenia), scarf2 – proste paski (banalna),
  rug1 – nieostrość, cushion1 – dwie orientacje splotu; pary mylące screen1–seat1, seat1–seat2, blanket1–canvas1.

## C: Rozpoznawanie powierzchni budowlanych i wykończeniowych na podstawie tekstury
- Po co: inspekcja powierzchni budynków (sufit, podłoga, ściana, kamień) – najbliżej celu artykułu Huanga (kontrola powierzchni).
- Klasy (Kylberg, 1600): ceiling1 (malowany sufit betonowy), ceiling2 (sufit z blachy perforowanej), floor1 (podłoga z płyt
  plastikowych), floor2 (linoleum imitujące kamień), wall1 (tynk wapienny), stone1 (granit), stone2 (kamienny cokół budynku),
  stone3 (mur kamienny), stoneslab1 (płyta kamienna przed wejściem), sand1 (piasek).
- Plusy: związek z inspekcją powierzchni; zadanie trudne – dobry test cech MaZdy.
- Ryzyka: grupa kamienna bardzo podobna (stone1–stone3, wall1, sand1) → niższa dokładność; ceiling2 banalna (siatka, mora);
  floor1 wzór ze szwami, floor2 szwy i nierówne światło; stoneslab1 – wady (18, 103, 106).
