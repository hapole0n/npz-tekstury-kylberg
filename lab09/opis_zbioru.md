# Opis zbioru danych: Textures Classification Dataset

Grupa nr 5: Oleh Kropyva, Illia Lipsha · Naukowy projekt zespołowy, projekt 2, Lab09

Textures Classification Dataset to zbiór obrazów tekstur powierzchni przygotowany przez Y. Huanga i współpracowników do badań nad kompaktową siecią konwolucyjną wykrywającą wady powierzchni [1]. Autorzy zebrali tekstury często spotykane przy kontroli powierzchni, aby wstępnie uczyć na nich sieci (pretrening) i porównywać modele. Zbiór jest dostępny w serwisie GitHub (github.com/abin24/Textures-Dataset), skąd prowadzą odnośniki do archiwum na Google Drive i Baidu.

Pobrane archiwum zawiera 8675 obrazów JPG w 64 klasach (README i artykuł podają 8674). Wszystkie obrazy przeskalowano do 331 × 331 pikseli. Autorzy deklarują losowy podział na dwie połowy, ale w plikach numery nieparzyste trafiły do train (4335), a parzyste do valid (4340). Obrazy pochodzą z trzech publicznych baz:

- **KTH-TIPS i KTH-TIPS2** [2, 3] – 11 klas, 3195 obrazów kolorowych (np. folia aluminiowa, korek, wełna, sztruks). Każdy materiał sfotografowano w 9 skalach, 3 pozach i przy 3 lub 4 oświetleniach; w KTH-TIPS2 – po 4 fizyczne próbki materiału.
- **Kylberg Texture Dataset** [4] – 28 klas po 160 obrazów w odcieniach szarości (np. ryż, soczewica, piasek, kamień, tkaniny). Każdą klasę sfotografowano aparatem Canon EOS 550D przy jednym oświetleniu i z tej samej odległości. Cztery zdjęcia pocięto na 40 fragmentów każde, a jasność fragmentów wyrównano (średnia 127, odchylenie 40).
- **UIUC** [5] – 25 klas po 40 zdjęć w odcieniach szarości (np. kora, drewno, marmur, cegła), wykonanych przy niekontrolowanym punkcie widzenia, skali i oświetleniu.

Ograniczenia: zbiór łączy bazy o różnym sprzęcie, kolorze i warunkach zdjęć, a liczności klas są nierówne (od 40 do 513). Wiele obrazów to fragmenty tego samego zdjęcia lub tej samej próbki, a 145 par plików to identyczne kopie (głównie bawełna i len z KTH). Gdy fragmenty jednego zdjęcia trafiają jednocześnie do uczenia i testu (tak jest w podziale autorów), dokładność jest zawyżona. Dlatego na dalszych etapach podział musi uwzględniać zdjęcie źródłowe.

Do dalszych badań wybraliśmy 10 klas z jednej bazy – Kylberg (po 160 obrazów, razem 1600): soczewicę czerwoną, siemię lniane, płatki owsiane, cukier perłowy, ryż biały, ryż arborio, sezam, piasek, trawę i granit. Jedna baza daje jednakowe warunki zdjęć, a obrazy w odcieniach szarości z wyrównaną jasnością pasują do analizy tekstury w programie MaZda.

## Literatura

1. Huang Y., Qiu C., Wang X., Wang S., Yuan K.: A Compact Convolutional Neural Network for Surface Defect Inspection. Sensors, 2020, t. 20, nr 7, art. 1974. DOI: 10.3390/s20071974.
2. Hayman E., Caputo B., Fritz M., Eklundh J.-O.: On the Significance of Real-World Conditions for Material Classification. W: Pajdla T., Matas J. (red.): Computer Vision – ECCV 2004. Lecture Notes in Computer Science, t. 3024. Springer, Berlin–Heidelberg 2004, s. 253–266. DOI: 10.1007/978-3-540-24673-2_21.
3. Caputo B., Hayman E., Mallikarjuna P.: Class-Specific Material Categorisation. W: Tenth IEEE International Conference on Computer Vision (ICCV'05), Pekin 2005, s. 1597–1604. DOI: 10.1109/ICCV.2005.54.
4. Kylberg G.: The Kylberg Texture Dataset v. 1.0. External report (Blue series) No. 35. Centre for Image Analysis, Swedish University of Agricultural Sciences and Uppsala University, Uppsala 2011. https://user.it.uu.se/~gusky180/texture/.
5. Lazebnik S., Schmid C., Ponce J.: A Sparse Texture Representation Using Local Affine Regions. IEEE Transactions on Pattern Analysis and Machine Intelligence, 2005, t. 27, nr 8, s. 1265–1278. DOI: 10.1109/TPAMI.2005.151.

Źródło danych: https://github.com/abin24/Textures-Dataset (dostęp: 11.12.2026).
