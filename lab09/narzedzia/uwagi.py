"""Faza 2: kolumna „uwagi” w qc\\klasy.csv – z raportów qc\\raporty\\weryfikacja_A.md, weryfikacja_B.md, zrodla.md i z duplikatów."""
from pathlib import Path

import pandas as pd

QC = Path(__file__).resolve().parent.parent / "qc"
U = {
    # Kylberg (G = czytelność w szarości, H = jednorodność; oceny wzrokowe z arkuszy)
    "Kyberge_blanket1": "G3 H5; drobny splot, niski kontrast; mylony z canvas1",
    "Kyberge_blanket2": "G5 H3; wzór zygzaka (1 okres na fragment), prześwietlenia, prawie identyczne układy (0≈8≈40≈48) – odradzana",
    "Kyberge_canvas1": "G3 H5; naturalne zgrubienia nici; mylony z blanket1",
    "Kyberge_ceiling1": "G5 H4; 121–159 gładsze",
    "Kyberge_ceiling2": "G5 H5; ściśle okresowa siatka, fragmenty prawie identyczne, mora – banalna, odradzana",
    "Kyberge_cushion1": "G5 H3; splot pionowy 0–39, poziomy od 40 (dwie orientacje)",
    "Kyberge_floor1": "G5 H4; wzór płytek ze szwami – odradzana",
    "Kyberge_floor2": "G3 H2; szwy, nierówne światło (126, 134), szum – odradzana",
    "Kyberge_grass1": "G5 H3; zmienny udział trawy i koniczyny, 144 częściowo nieostry",
    "Kyberge_lentils1": "G5 H5; bez wad",
    "Kyberge_linseeds1": "G4 H5; bez wad; mylony z sesameseeds1",
    "Kyberge_oatmeal1": "G5 H5; bez wad",
    "Kyberge_pearlsugar1": "G5 H4; ciemne fałdy 13, 15, 109, 111; ziarna większe ~81–119",
    "Kyberge_rice1": "G5 H5; prześwietlenia 13, 101; mylony z rice2",
    "Kyberge_rice2": "G5 H5; bez wad; mylony z rice1",
    "Kyberge_rug1": "G4 H2; nieostry 40, miękkie 0, 48, 81, 88, 96, 144 – odradzana",
    "Kyberge_sand1": "G4 H5; możliwy dryf skali (0–40 grubsze); mylony ze stone3",
    "Kyberge_scarf1": "G5 H5; 63 nitka, 111 fałd",
    "Kyberge_scarf2": "G5 H5; proste paski – banalna",
    "Kyberge_screen1": "G5 H5; ukośny splot; mylony z seat1",
    "Kyberge_seat1": "G4 H4; słabe paski w części fragmentów (jak seat2)",
    "Kyberge_seat2": "G4 H4; zagniecenia, ciemne rogi 38, 159",
    "Kyberge_sesameseeds1": "G5 H5; bez wad; mylony z linseeds1",
    "Kyberge_stone1": "G4 H5; mylony ze stone2/stone3/wall1",
    "Kyberge_stone2": "G3 H4; duże plamy, nierówna jasność",
    "Kyberge_stone3": "G4 H4; ciemne wżery 33, 73, 121; mylony ze stone1, sand1, stoneslab1",
    "Kyberge_stoneslab1": "G3 H3; biała plama 18, rysy 8, 103, 106",
    "Kyberge_wall1": "G3 H4; mieszanka fragmentów szorstkich i gładkich",
    # KTH (kolor; bloki 108 = próbki KTH-TIPS2)
    "KTH_aluminium_foil": "kolor; prześwietlenia i odbicia barw; 4 próbki × 108",
    "KTH_brown_bread": "kolor; 81 = KTH-TIPS (1 próbka)",
    "KTH_corduroy": "kolor; 512 (KTH-TIPS + KTH-TIPS2); próbka czarna niedoświetlona; H2",
    "KTH_cork": "kolor; 4 różne próbki × 108; silne zabarwienia oświetleniem",
    "KTH_cotton": "kolor; 513 = 432 + 81; 72 pary identycznych plików; 4 niepowiązane próbki (H1) – odradzana",
    "KTH_cracker": "kolor; tylko 68 obrazów (< 80)",
    "KTH_linen": "kolor; 513 = 432 + 81; 72 pary identycznych plików; H2",
    "KTH_orange_peel": "kolor; tylko 50 obrazów (< 80)",
    "KTH_sponge": "kolor; 81 = KTH-TIPS (1 próbka)",
    "KTH_styrofoam": "kolor; 81 = KTH-TIPS (1 próbka)",
    "KTH_wool": "kolor; 4 zupełnie różne dzianiny (H1); 1 para duplikatów – odradzana",
}
k = pd.read_csv(QC / "klasy.csv", sep=";")
k["uwagi"] = k.klasa.map(U).fillna("40 osobnych zdjęć (< 80 na klasę); szare; perspektywa, nierówne światło")
k.to_csv(QC / "klasy.csv", sep=";", index=False, encoding="utf-8")
assert k.uwagi.notna().all() and len(k) == 64
print("ok", k.uwagi.str.contains("odradzana").sum(), "odradzanych")
