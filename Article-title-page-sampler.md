<!-- summarizes: metakat/toc/download_articles/README.md @ 12100d8 -->

The article title page sampler collects the first pages of journal articles from Czech digital libraries and
journal websites, together with what each library records about the article. It was used to build the
[[Dataset - Article title pages]], which trains and evaluates the article-opening model. It is a development tool,
not part of the pipeline. Its commands, the supported libraries and the review workflow are documented in the
[sampler README](https://github.com/DCGM/MetaKat/blob/main/metakat/toc/download_articles/README.md).

## How it works

The goal is to cover every journal a library offers, and each journal across its whole run, because a journal's
title page layout changes over time. The sampler works in steps:

1. **Catalog.** It harvests a library's catalog of articles: Kramerius, OAI-PMH, Open Journal Systems or Crossref,
   depending on the library.
2. **Select.** It picks articles to sample, typically one per few years of every journal.
3. **Fetch.** It downloads each picked article and stores its title page image with the library's metadata.
   Requests are sequential and rate-limited.
4. **Preview.** It renders contact sheets: one title page per journal, and every stored title page of a journal in
   year order.
5. **Review.** A reviewer approves or rejects journals and individual picks in a review window, and can mark picks
   that are reviews of other works. Rejected picks are replaced in further rounds, until only approved picks remain.

It is installed with the `vis` tier and runs as:

```bash
python -m metakat.toc.download_articles catalog --source dml_cz
python -m metakat.toc.download_articles select  --source dml_cz --period 5
python -m metakat.toc.download_articles fetch   --source dml_cz
python -m metakat.toc.download_articles preview --source dml_cz
```

Supported sources include the Czech Digital Mathematics Library, the Kramerius instances of the Czech Academy of
Sciences, the National Library, the Moravian Library and the Slovak National Library, and the journals of several
Czech universities and the National Museum.
