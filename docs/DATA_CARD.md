# Data card

## What is in the repository

| Table | Rows | Origin |
|---|---|---|
| `lab10/wynik/data_full.csv` | 1600 regions, ten materials | Kylberg Texture Dataset v. 1.0, measured with MaZda 4.6 |
| `lab10/wynik/data_zewn.csv` | 540 regions, six materials | Kylberg Sintorn Rotation Dataset (KSRD), measured with MaZda 4.6 |
| `lab10/wynik/podzial_zdjec.csv` | 40 photos | one photo of every material drawn for the test on 19 December 2026, before the features were computed |

Each row holds numbers that describe a texture. The images themselves are not here, apart from small
examples in the slides and the report of December.

## Licence and source of the images

We found no licence for either dataset, only the request to cite. That is why the images are not in the data tables and why the
films show drawings (`tools/materials.py`). The slides and the report of the coursework contain small examples of the images
for illustration. The MIT licence covers the package, not the coursework in `lab09/`, `lab10/`, `lab11/` and `raport/`. It does
not cover images, logos, the fonts (SIL Open Font License) and the tables measured on the two datasets either.

- G. Kylberg, *The Kylberg Texture Dataset v. 1.0*, Centre for Image Analysis, Swedish University of Agricultural Sciences and
  Uppsala University, External report (Blue series) No. 35, 2011, https://kylberg.org/kylberg-texture-dataset-v-1-0/
- The images were taken from the Textures Classification Dataset, https://github.com/abin24/Textures-Dataset: Y. Huang et al.,
  *A Compact Convolutional Neural Network for Surface Defect Inspection*, Sensors 20(7), 1974, 2020, doi:10.3390/s20071974.
  There they were reduced to 331 x 331 pixels and stored as JPG.
- KSRD: the files and their checksums are listed in `lab10/qc/zewn_pobranie.json`.
- `docs/assets/feature_maps.webp` shows three other photos: grass, gravel and brick from scikit-image, licensed CC0.

## How a region was made

An image of 331 x 331 pixels is reduced to 75 x 75, turned to grey and levelled to mean 127 and standard deviation 40. For KSRD
squares of 576 x 576 pixels were cut from the large photos, reduced to 331 x 331 and then treated in the same way.

## What the rows share

- Kylberg: four large photos per material, each cut into 40 pieces. We found the borders between the photos by comparing the
  edges of neighbouring pieces (`lab09/qc/kylberg_styki.csv`). Two pieces of one photo are not independent.
- KSRD: one sample per material, photographed in nine rotations, ten regions from each. The 540 regions show six samples, so
  they say what happens with these six and little about others.
- Whether the lentils of KSRD are the same variety as the lentils of Kylberg is not known. The pairs are
  listed in `lab10/src/zbior_zewn.py`. Sesame is paired with the KSRD class `seeds02`.
