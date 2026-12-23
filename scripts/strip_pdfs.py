#!/usr/bin/env python3
"""
strip_pdfs.py
Extract specific pages from all PDFs in a folder.

Usage:
  python3 strip_pdfs.py <input-dir> --pages <ranges>

Range syntax (1-indexed, inclusive):
  3-      pages 3 to end
  -5      pages 1 to 5
  3-5     pages 3 to 5
  3-5,8-  pages 3–5 and 8 to end

Output: <input-dir>/stripped/

Behavior:
  - Encrypted PDFs (e.g. Chase statements) are handled automatically
  - Ranges exceeding page count are clamped to last page
  - Out-of-bounds pages within a range are silently skipped
  - PDFs where all ranges are entirely out of bounds are skipped
"""

import argparse
import os
import sys
from pathlib import Path
import pikepdf


def parse_ranges(s):
    """Parse a comma-separated range string into list of (start, end) tuples.
    Values are 1-indexed. None means open-ended (start=1 or end=last page).
    """
    ranges = []
    for part in s.split(','):
        part = part.strip()
        if not part:
            continue
        if part.isdigit():
            n = int(part)
            ranges.append((n, n))
        elif part.startswith('-'):
            ranges.append((1, int(part[1:])))
        elif part.endswith('-'):
            ranges.append((int(part[:-1]), None))
        else:
            a, b = part.split('-', 1)
            ranges.append((int(a), int(b)))
    return ranges


def resolve_indices(ranges, page_count):
    """Convert parsed ranges to a sorted, deduplicated list of 0-indexed page indices."""
    indices = set()
    for start, end in ranges:
        s = start if start is not None else 1
        e = end if end is not None else page_count
        # Clamp
        s = max(1, s)
        e = min(page_count, e)
        if s > page_count or e < 1 or s > e:
            continue  # entirely out of bounds
        for i in range(s, e + 1):
            indices.add(i - 1)  # 0-indexed
    return sorted(indices)


def main():
    parser = argparse.ArgumentParser(description='Extract pages from PDFs.')
    parser.add_argument('input_dir', help='Folder containing PDF files')
    parser.add_argument('--pages', required=True,
                        help='Page ranges, e.g. "3-" or "3-5,8-"')
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    if not input_dir.is_dir():
        print(f'Error: "{input_dir}" is not a valid directory', file=sys.stderr)
        sys.exit(1)

    ranges = parse_ranges(args.pages)
    if not ranges:
        print(f'Error: could not parse ranges from: {args.pages}', file=sys.stderr)
        sys.exit(1)

    from datetime import date
    output_dir = input_dir / f'stripped-{date.today().isoformat()}'
    output_dir.mkdir(exist_ok=True)

    pdf_files = sorted(input_dir.glob('*.pdf'))
    if not pdf_files:
        print(f'No PDF files found in {input_dir}')
        return

    print(f'Found {len(pdf_files)} PDF(s). Extracting pages: {args.pages}\n')

    processed = skipped = errors = 0

    for pdf_path in pdf_files:
        try:
            with pikepdf.open(pdf_path, allow_overwriting_input=False) as pdf:
                page_count = len(pdf.pages)
                indices = resolve_indices(ranges, page_count)

                if not indices:
                    print(f'  SKIP  {pdf_path.name} ({page_count}p — ranges entirely out of bounds)')
                    skipped += 1
                    continue

                out = pikepdf.Pdf.new()
                for i in indices:
                    out.pages.append(pdf.pages[i])

                out.save(output_dir / pdf_path.name)
                page_labels = ', '.join(str(i + 1) for i in indices)
                print(f'  OK    {pdf_path.name} ({page_count}p → extracted pages [{page_labels}])')
                processed += 1

        except Exception as e:
            print(f'  ERROR {pdf_path.name}: {e}')
            errors += 1

    print(f'\nDone. {processed} extracted, {skipped} skipped, {errors} errors.')
    print(f'Output: {output_dir.resolve()}')


if __name__ == '__main__':
    main()
