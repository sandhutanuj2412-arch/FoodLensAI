import json
import re

with open('pdf_structure.json') as f:
    pages = json.load(f)

# Extract raw blocks in reading order, skipping page numbers '1', '2', '3', '4'
raw_blocks = []
for pno, blocks in enumerate(pages):
    for b in blocks:
        t = b['text'].strip()
        if t in ['1', '2', '3', '4']:
            continue
        raw_blocks.append({
            'page': pno + 1,
            'bbox': b['bbox'],
            'text': t
        })

print(f"Total raw blocks: {len(raw_blocks)}")

# Let's inspect all blocks
for i, b in enumerate(raw_blocks):
    first_line = b['text'].splitlines()[0]
    print(f"{i:2d} (P{b['page']}): {repr(first_line[:60])}")
