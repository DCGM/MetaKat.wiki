Publications connected to MetaKat.

## BiblioPage: A Dataset of Scanned Title Pages for Bibliographic Metadata Extraction

Jan Kohút, Martin Dočekal, Michal Hradiš, Marek Vaško.
In *Document Analysis and Recognition – ICDAR 2025*, pp. 287–304. Springer Nature Switzerland, Cham, 2025.
DOI [10.1007/978-3-032-04624-6_17](https://doi.org/10.1007/978-3-032-04624-6_17) ·
preprint [arXiv:2503.19658](https://arxiv.org/abs/2503.19658)

The paper introduces BiblioPage, a dataset of 2,118 scanned title pages of monographs from 14 Czech libraries,
spanning 1485 to the 21st century. Each page is annotated with 16 bibliographic attributes, such as title,
contributors and publication details, together with their positions on the page. The paper compares two approaches
to reading them: object detectors (YOLO, DETR) combined with transformer-based OCR, reaching up to 52 mAP and 59 F1,
and vision-language models (Llama 3.2-Vision, GPT-4o), reaching up to 67 F1.

- **Dataset:** [Zenodo, doi:10.5281/zenodo.15683417](https://zenodo.org/records/15683417)
- **Evaluation scripts:** <https://github.com/DCGM/biblio-dataset>
- **Successor:** [[Dataset - Book title pages]] is a new JSON version of the dataset, based on BiblioPage and
  extending it: it holds more title pages, more fields, and the relationships between fields, such as which place,
  publisher and date make up one imprint, or which role and titles belong to which person.

```bibtex
@inproceedings{kohut2025bibliopage,
  author    = {Koh{\'u}t, Jan and Do{\v{c}}ekal, Martin and Hradi{\v{s}}, Michal and Va{\v{s}}ko, Marek},
  title     = {BiblioPage: A Dataset of Scanned Title Pages for Bibliographic Metadata Extraction},
  booktitle = {Document Analysis and Recognition -- ICDAR 2025},
  pages     = {287--304},
  publisher = {Springer Nature Switzerland},
  address   = {Cham},
  year      = {2025},
  isbn      = {978-3-032-04623-9},
  doi       = {10.1007/978-3-032-04624-6_17}
}
```
