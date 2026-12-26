**English** | [Polski](README.pl.md)

![Name of the project, then ten drawn materials that turn over and show the answers: right on new photos, wrong on a second dataset](docs/assets/banner.webp)

*The tiles are drawings, the answers on them are measured.*

[![CI](https://github.com/hapole0n/npz-tekstury-kylberg/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/npz-tekstury-kylberg/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-000080)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-008080)](pyproject.toml)

# Ten materials told apart by texture

In the Scientific Team Project at Lublin University of Technology Illia Lipsha and I teach a classifier to name ten materials,
from red lentils to granite, by the texture of a small grey picture. On photos that it has not seen it is right in
**395 of 400 cases, 98.8%**. On six of the same materials from a second dataset it is right in **90 of 540, 16.7%**. It calls
nearly everything white rice or lentils there. A program that always says "white rice" would do equally well, and far from its
training data this classifier is such a program ([why](#why-the-second-dataset-breaks-it)).

The usual worry with such data is that pieces of one photo land in training and in the test. We guarded against it from the
start. It turned out to cost less than a point, while the change of dataset cost 82.

![Map of the regions: the test photos fall into the groups of the training photos, most regions of the second dataset lie between them](docs/assets/map.webp)

*Each dot is one region. The photos set aside land in the right groups. Most regions of the second dataset (crosses are wrong
answers) land between them. The arrows start where the material should be. White rice only seems to be in its place: two axes do
not show how far it lies from the training photos in all ten features ([why](#why-the-second-dataset-breaks-it)).*

## Results

The images come from the [Kylberg Texture Dataset](https://kylberg.org/kylberg-texture-dataset-v-1-0/): ten materials, four
large photos of each, every photo cut into 40 pieces. In December, before we computed any feature, one photo of every material
was drawn and set aside. The second dataset is the Kylberg Sintorn Rotation Dataset (KSRD), with six matching materials. Both
were made with the same camera model at the same resolution. The distance to the material is not given.

| Test | Right | Accuracy |
|---|---|---|
| Training photos, one of three left out in turn | 1197 of 1200 | 99.8% |
| Ten photos set aside (not a blind test, see below) | 395 of 400 | 98.8%, 95% interval 96.8 to 100% |
| Each of the 40 photos unseen once | 1589 of 1600 | 99.3% |
| KSRD, six materials | 90 of 540 | 16.7% |

The interval comes from drawing the ten photos again, because 40 pieces of one photo are not 40 independent cases.

![Answers for every material on the photos set aside and on KSRD](docs/assets/confusion.png)

Sand is the hardest of the ten on new photos: 36 of 40, twice confused with sesame and twice with granite. In KSRD the lentils,
the linseed and the oatmeal become white rice, and the sesame becomes lentils.

The classifier is a support vector machine with ten features. I compared five classifiers with 5, 10, 20 and all 64 distinct
features and took the best mean on the training photos, with fewer features deciding a tie. I had seen the test columns before I
wrote this rule down, so here is the range of all 20: 90.5 to 99.3% on the photos set aside, 16.5 to 39.3% on KSRD. The best on
KSRD is a linear discriminant analysis, with 20 features or with all. No choice among them changes the conclusion.

## Does a random split flatter the result

![Accuracy with regions drawn at random and with whole photos drawn, for three classifiers](docs/assets/splits.png)

Yes, by little. With three photos per material in training the chosen classifier gets 99.8% on randomly drawn pieces and 99.5% on
whole unseen photos (means of 200 draws). With one photo per material the gap grows to 1.7 points, 99.4% against 97.7%. The
photos of one material were taken with one camera, one light and one distance, so a new photo is not very new. A split by photo
is still the right one, but it cannot show what happens with another dataset.

## Why the second dataset breaks it

![Distance of each feature from the training photos, for the photos set aside and for KSRD](docs/assets/shift.png)

![Largest kernel value of every region: the photos set aside are near 1, linseed and white rice of KSRD are near 0 and are all called white rice](docs/assets/kernel.png)

1. A large part of KSRD lies too far from the training data. The classifier compares a region with the training regions, and its
   kernel gives 1 for an equal one and almost 0 for a distant one. When all values are near 0, only the constants of the machine
   are left and the answer is always the same, here white rice. For 210 of the 540 regions the largest kernel value is below
   0.05, and all 210 are called white rice. All 90 right answers are among them. The white rice of KSRD lies 12.7 scaled units
   from the nearest support vector (a training region that the classifier keeps for comparing; median), the photos set aside
   0.87. So the 90 hits are the fixed answer, and rice was not recognised.
2. Inside the training photos the features of a material vary very little. The ten features of the photos set aside lie 0.1 to
   0.4 spreads from the training mean. The features of KSRD lie 1.3 to 10.1 spreads away.
3. The features move together. Kurtosis, S(1,0)AngScMom, S(2,2)AngScMom, S(2,2)InvDfMom and Horzl_GLevNonU go up in all six
   materials, each by at least 2.3 spreads, Kurtosis by 5 to 58. Kurtosis describes the distribution of the grey levels. Every
   region was levelled to one mean and one spread, and this distribution still has another shape in KSRD.
4. The materials can still be told apart in KSRD. Trained on eight rotations of KSRD and tested on the ninth, the same recipe
   gets 98.0%. These are the same six samples, so this number says only that the features are not empty.
5. When KSRD is scaled with its own mean and spread, without its labels, the accuracy rises from 16.7 to 46.9%. With only the
   six shared materials to choose from it goes from 40.4 to 52.0%. A part of the shift is common to all materials.
6. A common magnification is not the reason. The contrast between neighbouring pixels in KSRD is 0.81 to 1.14 of that in
   Kylberg, larger for some materials and smaller for others. Comparing distances of 1 and 2 pixels with 2 and 4 made the result
   worse. Differences of up to about 20% for single materials are possible: the magnification that fits the contrast at
   distances 1 to 5 best lies between 0.85 and 1.20, depending on the material.

Point 1 holds for the support vector machine. The best discriminant analysis has 39.3% on KSRD and makes other mistakes. I looked
for these reasons after I had seen the failure, so they explain the result and do not correct it. The cause behind the shift, for
example light, exposure, the samples or the way the files were stored, stays unknown.

## Fewer features

![Features drop out one after another: the two Kylberg curves stay high down to about nine, the KSRD curve is low all the time](docs/assets/selection.webp)

MaZda, the program used in the course, gives 271 texture features. 207 of them repeat another one (correlation above 0.9 on the
training photos), 64 are left. Nine features are enough for 98.3% on the photos set aside, three give 91.3%. On KSRD it
stays between 14 and 27% with any number of features. Scaling, the correlation filter and the ranking are repeated inside every
fold.

## The same features without MaZda

MaZda is a closed program for Windows. `kylbergtex.features` computes the 271 features in numpy, under the same names. The code
comes from our [first project](https://github.com/hapole0n/npz-zmiany-skorne), where it is compared with MaZda. Here it is checked
against the reference values of the IBSI benchmark and against scikit-image. All numbers above use the tables of MaZda, because
the images are not in the repository, apart from small examples in the slides and the report of December. I have not compared the
two programs on these images.

![Grass, gravel and bricks with a map of their local contrast](docs/assets/feature_maps.webp)

*Local contrast on three photos licensed CC0, taken from scikit-image. They are not part of the project data.*

## What went wrong and what I changed

| What was wrong | How it showed | What I did |
|---|---|---|
| One random split looked like proof of leakage. | nearest neighbours: 99.7% on one draw, 98.5% by photo, but 98.6% on average over 200 draws | every comparison of splits is repeated 200 times |
| In December we wrote that the features also work on another photo of the material, and stopped there. | 98.8% there, 16.7% on KSRD | the second dataset is the first thing on this page |
| 90 right answers looked like recognised rice. | all 90 lie where the kernel is below 0.05, and there every region is called white rice | kernel values measured, with a chart and a test |
| 540 regions of KSRD look like a large test. | they show six samples in nine rotations, and all nine give the same 16.7% | no interval for KSRD, only the counts |
| I suspected that KSRD is only magnified. | doubled distances: 3.9% instead of 19.6% (discriminant analysis) | the idea is dropped, the test stays in `results.json` |
| The scripts of the labs need MaZda, the images and files that we may not publish. | a clone could not repeat the results | package, tables, tests and one command |

## How to run it

```bash
git clone https://github.com/hapole0n/npz-tekstury-kylberg.git
cd npz-tekstury-kylberg
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
kylbergtex reproduce                                   # 395 of 400 and 90 of 540
kylbergtex features picture.jpg                        # 271 texture features of your own picture
python -m pytest
```

`kylbergtex experiments` measures everything again and writes [`results.json`](results.json), in about eight minutes on two busy
cores. `python tools/make_assets.py` draws the pictures (needs `.[notebook]`). A short tour with output is in
[`notebooks/two_datasets.ipynb`](notebooks/two_datasets.ipynb).

## Structure

| Folder | Content |
|---|---|
| `src/kylbergtex/` | tables, splits, classifiers, experiments, command line, `features/` |
| `tests/` | 54 tests: no photo on both sides, reference values, stored results, numbers of this page |
| `lab09/`, `lab10/`, `lab11/` | the coursework in Polish: choice of classes, regions and MaZda, cleaning and nine rankings |
| `raport/` | draft of the report (Polish) |
| `docs/` | [data card](docs/DATA_CARD.md), [log of the labs](docs/PRZEBIEG.md) (Polish) |

## Limitations

- Ten photos in the test and six samples in KSRD. Other samples of the same materials can give other numbers.
- The size of a region was chosen in December on the training photos, and the classifier too. The test with every photo unseen
  once uses these photos again, so its 99.3% is slightly too good.
- We do not know whether the grains of KSRD are the same variety as those of Kylberg.
- The settings of the classifiers are fixed, nothing was tuned. No neural network was tried.
- The images went through JPG in one dataset and not in the other.

Ideas for later: training on several datasets at once, features that depend less on light and sharpness, and photos of our own.

## About

Scientific Team Project (Naukowy projekt zespołowy), second project, master's degree, Lublin University of Technology, winter
2026/27. The coursework is by Oleh Kropyva and Illia Lipsha. The package, the final test and the second dataset test were added
on 26 December 2026, and I alone answer for them. The coursework commits of 11 to 19 December are unchanged.

The package, the tests and the tools (`src/`, `tests/`, `tools/`, `notebooks/`) have the [MIT licence](LICENSE). The coursework in
`lab09/`, `lab10/`, `lab11/` and `raport/` belongs to Oleh Kropyva and Illia Lipsha and has no open licence yet: please ask before
you reuse it. The images of Kylberg and KSRD, the tables measured on them, logos and fonts are not covered either. For the images
we found only the request to cite, so the films show drawings. Sources and citations are in the [data card](docs/DATA_CARD.md).

G. Kylberg, *The Kylberg Texture Dataset v. 1.0*, Centre for Image Analysis, Swedish University of Agricultural Sciences and
Uppsala University, External report (Blue series) No. 35, 2011.

Contact: mail@kropyva.com
