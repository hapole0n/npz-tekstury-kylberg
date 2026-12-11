# Tekst wystąpienia – NPZ, projekt 2, Lab09 (poniedziałek 14.12.2026, 10:00, PE 10)

Czas: ok. 5 minut. **Oleh** – slajdy 01–05 (150 s), **Illia** – slajdy 06–10 (150 s). Tempo ok. 2 słowa na sekundę.
Przy każdym slajdzie: kto mówi i ile czasu, tekst polski (PL) i tłumaczenie rosyjskie (RU).

## Slajd 01 – Tytuł
**OLEH (20 s)**
PL: Dzień dobry. Jesteśmy grupą numer pięć: Oleh Kropyva i Illia Lipsha. Pokażemy pierwszy krok drugiego projektu. Nasz temat to rozpoznawanie produktów spożywczych i materiałów naturalnych na podstawie tekstury. Tekstura to powtarzający się układ jasnych i ciemnych miejsc na powierzchni.
RU: Добрый день. Мы — группа номер пять: Олег Кропива и Илья Липша. Покажем первый шаг второго проекта. Наша тема — распознавание пищевых продуктов и природных материалов по текстуре. Текстура — это повторяющийся рисунок светлых и тёмных участков на поверхности.

## Slajd 02 – Zadania Lab09 i plan
**OLEH (30 s)**
PL: Na Lab09 mieliśmy pięć zadań: pobrać zbiór danych, opisać go, zaproponować temat, wybrać od sześciu do dziesięciu klas i przygotować prezentację. Wszystko jest gotowe, a klas wybraliśmy dziesięć. Dalej projekt pójdzie tymi samymi etapami co pierwszy: obrazy, kadry, cechy w programie MaZda, przygotowanie danych, selekcja cech, trenowanie, ewaluacja i predykcja. Teraz jesteśmy na etapie pierwszym.
RU: На Lab09 было пять заданий: скачать набор данных, описать его, предложить тему, выбрать от шести до десяти классов и подготовить презентацию. Всё готово, а классов мы выбрали десять. Дальше проект пойдёт теми же этапами, что и первый: изображения, кадры, признаки в программе MaZda, подготовка данных, отбор признаков, обучение, оценка и прогноз. Сейчас мы на первом этапе.

## Slajd 03 – Zbiór danych
**OLEH (30 s)**
PL: Nasz zbiór to Textures Classification Dataset z serwisu GitHub. Przygotowali go Huang i współpracownicy do artykułu w czasopiśmie Sensors z 2020 roku. Autorzy wykrywali wady powierzchni i na tym zbiorze wstępnie uczyli sieć. Pobraliśmy archiwum o rozmiarze 563 megabajtów. Są w nim 64 klasy i 8675 obrazów, każdy ma 331 na 331 pikseli. README podaje 8674, dlatego liczymy pliki sami.
RU: Наш набор — Textures Classification Dataset с сервиса GitHub. Его подготовили Хуан и соавторы для статьи в журнале Sensors 2020 года. Авторы искали дефекты поверхностей и на этом наборе предварительно обучали сеть. Мы скачали архив размером 563 мегабайта. В нём 64 класса и 8675 изображений, каждое 331 на 331 пиксель. В README указано 8674, поэтому файлы мы считаем сами.

## Slajd 04 – Trzy bazy źródłowe
**OLEH (35 s)**
PL: Zbiór powstał z trzech baz. KTH-TIPS to 11 klas i 3195 kolorowych zdjęć: każdy materiał sfotografowano w dziewięciu skalach, z trzech kierunków i przy różnym świetle. Baza Kylberga to 28 klas i 4480 obrazów w odcieniach szarości: w każdej klasie stałe światło i odległość, a każde duże zdjęcie pocięto na 40 fragmentów. UIUC to 25 klas po 40 zdjęć, robionych pod różnym kątem, w różnej skali i przy niekontrolowanym świetle.
RU: Набор собран из трёх баз. KTH-TIPS — это 11 классов и 3195 цветных снимков: каждый материал сняли в девяти масштабах, с трёх направлений и при разном освещении. База Кильберга — это 28 классов и 4480 изображений в оттенках серого: в каждом классе постоянные освещение и расстояние, а каждую большую фотографию разрезали на 40 фрагментов. UIUC — это 25 классов по 40 снимков, сделанных под разным углом, в разном масштабе и при неконтролируемом освещении.

## Slajd 05 – Kontrola zbioru
**OLEH (35 s)**
PL: Sprawdziliśmy każdy plik. Klasy są nierówne: w KTH od 50 do 513 obrazów, w bazie Kylberga zawsze 160, a w UIUC tylko 40. Kolor jest tylko w KTH. Szukaliśmy też kopii, czyli duplikatów: dla każdego pliku policzyliśmy skrót, taki „odcisk palca”. Znaleźliśmy 145 par identycznych plików, wszystkie w KTH, i żadnej kopii między klasami. Teraz Illia powie, jakie z tego wynikają ryzyka.
RU: Мы проверили каждый файл. Классы неравные: в KTH от 50 до 513 изображений, в базе Кильберга всегда 160, а в UIUC только 40. Цвет есть только в KTH. Ещё мы искали копии, то есть дубликаты: для каждого файла посчитали хеш, своего рода «отпечаток пальца». Нашли 145 пар одинаковых файлов, все в KTH, и ни одной копии между классами. Теперь Илья расскажет, какие из этого следуют риски.

## Slajd 06 – Ryzyko
**ILLIA (35 s)**
PL: Dziękuję. Pierwsze ryzyko: każda baza ma inny aparat, kolor i skalę. Model mógłby rozpoznawać bazę, a nie teksturę, jak czarną ramkę w pierwszym projekcie. Drugie ryzyko widać na rysunku: 40 fragmentów ryżu składa się w jedno zdjęcie. Autorzy podzielili zbiór według numerów parzystych i nieparzystych, więc sąsiednie fragmenty trafiają i do uczenia, i do testu. Wtedy dokładność jest zawyżona.
RU: Спасибо. Первый риск: у каждой базы своя камера, цвет и масштаб. Модель могла бы распознавать базу, а не текстуру, как чёрную рамку в первом проекте. Второй риск виден на рисунке: 40 фрагментов риса складываются в одну фотографию. Авторы разделили набор по чётным и нечётным номерам, поэтому соседние фрагменты попадают и в обучение, и в тест. Тогда точность получается завышенной.

## Slajd 07 – Temat
**ILLIA (30 s)**
PL: Dlatego nasz temat to rozpoznawanie produktów spożywczych i materiałów naturalnych na podstawie tekstury. Po co? Na przykład do kontroli jakości i sortowania surowców, gdy kamera patrzy na ziarno na taśmie. Wszystkie klasy bierzemy z jednej bazy, Kylberga: ten sam aparat, stałe światło w każdej klasie, obrazy szare i po 160 w klasie. Warianty z tkaninami i z powierzchniami budowlanymi odrzuciliśmy.
RU: Поэтому наша тема — распознавание пищевых продуктов и природных материалов по текстуре. Зачем? Например, для контроля качества и сортировки сырья, когда камера смотрит на зерно на ленте. Все классы мы берём из одной базы, Кильберга: та же камера, постоянный свет в каждом классе, серые изображения и по 160 в классе. Варианты с тканями и со строительными поверхностями мы отклонили.

## Slajd 08 – Wybrane klasy
**ILLIA (25 s)**
PL: Oto nasze dziesięć klas: soczewica, siemię lniane, płatki owsiane, cukier perłowy, ryż biały, ryż arborio, sezam, piasek, trawa i granit. Każda klasa ma cztery duże zdjęcia. Na mozaice jest po jednym fragmencie z każdego zdjęcia, więc widać, jak bardzo różnią się zdjęcia jednej klasy.
RU: Вот наши десять классов: чечевица, льняное семя, овсяные хлопья, жемчужный сахар, белый рис, рис арборио, кунжут, песок, трава и гранит. В каждом классе четыре большие фотографии. На мозаике по одному фрагменту с каждой фотографии, поэтому видно, насколько различаются снимки одного класса.

## Slajd 09 – Dlaczego te klasy
**ILLIA (30 s)**
PL: Dlaczego te klasy? Mamy dziesięć klas po 160 obrazów, razem 1600. Wszystkie pochodzą z jednej bazy i są w odcieniach szarości. Nie ma w nich kopii, a wady są tylko w pojedynczych fragmentach. Sprawdziliśmy to na arkuszach miniatur. Zadanie nie jest za łatwe: ryż biały jest podobny do ryżu arborio, a siemię lniane do sezamu. To dobry test, czy cechy tekstury naprawdę rozróżniają materiały.
RU: Почему эти классы? У нас десять классов по 160 изображений, всего 1600. Все они из одной базы и в оттенках серого. Копий в них нет, а брак есть только в отдельных фрагментах. Мы проверили это на листах миниатюр. Задача не слишком лёгкая: белый рис похож на рис арборио, а льняное семя — на кунжут. Это хорошая проверка, действительно ли признаки текстуры различают материалы.

## Slajd 10 – Co dalej i pytania
**ILLIA (30 s)**
PL: Podsumujmy. Zbiór jest pobrany i sprawdzony, opis ma pięć sprawdzonych źródeł, a temat i dziesięć klas są wybrane. Dalej przygotujemy kadry, policzymy cechy tekstury w programie MaZda i podzielimy dane w proporcji 70 do 30. Proponujemy dzielić całymi zdjęciami, żeby fragmenty jednego zdjęcia nie trafiły jednocześnie do uczenia i do testu. Dziękujemy za uwagę i czekamy na pytania.
RU: Подведём итог. Набор скачан и проверен, в описании пять проверенных источников, тема и десять классов выбраны. Дальше мы подготовим кадры, посчитаем признаки текстуры в программе MaZda и разделим данные в пропорции 70 к 30. Мы предлагаем делить целыми фотографиями, чтобы фрагменты одной фотографии не попадали одновременно в обучение и в тест. Спасибо за внимание, ждём ваших вопросов.
