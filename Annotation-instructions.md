Instructions for the annotation tasks of MetaKat in Label Studio. Each task has its own page; the link to it is also
in the task's instructions (the info button in the labeling view).

Page names match the Label Studio project names without the visibility suffix. `pub` and `priv` versions share
the same instructions; this currently applies to **DL - knihy - titulky - VLM**.

| Task | What you do |
|---|---|
| [[DL - knihy - titulky - VLM]] | Check and correct the bibliographic metadata a model read from a book's title page (JSON), using the page image and the OCR hints. |
| [[DL - knihy - obsahy - VLM]] | Correct the complete hierarchy and printed text of a book TOC, possibly across several joined scans. |
| [[DL - perio - titulky - VLM]] | The same for the first page of an issue or the title page of a volume or annual publication of a periodical: title, volume and issue numbering, frequency, editors, imprint. |
| [[DL - články - titulky - VLM]] | Check and correct the metadata a model read from the first page of a journal article or review (JSON: one item per study or review), using the page image and the OCR hints. |
| [[DL - články - obsahy - VLM]] | Correct a complete journal TOC, including authors, reviews, hierarchy and translated title versions. |
| [[DL - knihy - kapitoly - VLM]] | Check supplied TOC entries against headings on one destination page; correct their visible content while preserving TOC hierarchy and source indexes. |
