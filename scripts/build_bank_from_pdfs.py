from __future__ import annotations

import argparse
import json
from pathlib import Path

from pypdf import PdfReader


def main() -> None:
    parser = argparse.ArgumentParser(description='Extract PDF chunks into JSONL notes.')
    parser.add_argument('pdf_path', type=Path)
    parser.add_argument('--out', type=Path, default=Path('data/pdf_chunks.jsonl'))
    args = parser.parse_args()

    reader = PdfReader(str(args.pdf_path))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('w', encoding='utf-8') as fh:
        for idx, page in enumerate(reader.pages, start=1):
            text = ' '.join((page.extract_text() or '').split())
            if text:
                fh.write(json.dumps({'page': idx, 'text': text[:2000]}) + '\n')
    print(f'Wrote {len(reader.pages)} pages to {args.out}')


if __name__ == '__main__':
    main()
