# Ranking Breast Cancer Progression Risk

A case-based textbook by Vikram Singh Sankhala. Second edition, December 2026.

Part One follows a Kaggle competition: rank patients with advanced breast cancer by how soon their cancer is likely to progress. Part Two turns that ranking into a weekly service for an invented clinic, and teaches the engineering skills along the way.

## Read it

- **[textbook.md](textbook.md)** reads directly on GitHub. Figures appear there as captions only.
- **web/index.html** is the full version with diagrams. Download the repository and open the file in a browser.

## What is here

| Folder | Contents |
|---|---|
| `src/` | The chapters, the figures and the page template |
| `lab/` | `mondaylist`, the tested example code. See [its README](lab/README.md) |
| `outputs/` | Printed results of the examples, as shown in the book |
| `web/` | The finished web book |

## Change it

Edit the chapters in `src/`, not `textbook.md` or `web/index.html`, because those two are generated. Then run:

```bash
python build.py      # needs Python 3.11 or newer, and pandoc
```

Code listings are copied from `lab/` when the book is built, so the book and the code stay the same.

The workflow files in `lab/.github/` are teaching examples. GitHub runs only workflows in the top-level `.github/` folder, so these do not start by themselves.

## Data and safety

There is no competition data and no patient data here. Every patient in the code is invented. This is a teaching project. It is not medical advice or a medical device.

## The competition notebook

[`notebook/novartis_final.ipynb`](notebook/novartis_final.ipynb) is the notebook behind the 0.67 public score. It needs the competition data from Kaggle, which is not included here. Rows listing individual test patients were removed from its saved output; the code is unchanged.

Two things to know before running it:

- The XGBoost `survival:cox` scores in it (0.6015 and 0.6024 or lower) are not a fair test, because censored patients were labelled as progressed. The submitted model does not use XGBoost.
- "Run All" also adds the section 4.2 trajectory features, which gives a different submission file. Skip that cell to rebuild the submitted model.

## License

The book and the code are released under the [MIT License](LICENSE).
