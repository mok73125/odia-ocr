# Notice

## Changes to the base model

`model/final6_trim2400.traineddata` is a **modified version** of `ori.traineddata` from
[tesseract-ocr/tessdata_best](https://github.com/tesseract-ocr/tessdata_best) (Apache-2.0).
It was changed by fine-tuning the LSTM network on line images of one printed book (so far) (see `README.md`).

## Third-party software and data

- Tesseract OCR engine and `tessdata_best` data: Apache-2.0. See the Tesseract project for their copyright holders.
- `tools/trim_crop.py` and `tools/segment.py` use OpenCV, NumPy and Pillow (installed separately; not included).

## About the source book

The first model was trained on line images taken from a 1957 printing of *Artha Koili* (creator given as Jagannath Das),
scanned by Srujanika and hosted on archive.org (item `artha-koili-1957-np`; source listed there: odiabibhaba.in).
**No page images, line images or text from that scan are included in this repository**; only model weights.
The archive.org item carries no licence statement, and the Odia Bibhaba site states no reuse licence (it says some of its
books' copyright periods have not expired, and that it will remove material on proof of a rights claim). The maintainer has
not established the copyright status of the 1957 printing or the scan. If you are a rights holder and have a concern,
please open an issue on this repository.

## No warranty

Provided as is, under the Apache-2.0 terms in `LICENSE`, with no promise of accuracy (see "Read this first" in `README.md`).
