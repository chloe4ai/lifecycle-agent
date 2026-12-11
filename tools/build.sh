#!/bin/sh
# Rebuild the web page, Word and PDF from docs/case-study.md.
# Needs python3 with python-docx, and LibreOffice (soffice) for the PDF.
set -e
cd "$(dirname "$0")/.."
python3 -I tools/build_site.py docs/case-study.md index.html
python3 -I tools/md2docx.py docs/case-study.md docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.docx 10.25
soffice --headless --convert-to pdf --outdir docs docs/Chloe_Tan_Pebl_Case_Study_Lifecycle_Time.docx >/dev/null
