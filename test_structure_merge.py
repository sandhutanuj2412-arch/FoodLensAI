import json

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

# Let's inspect raw_blocks indices 0 to 7 (header)
# 0, 1: Title
# 2-7: Authors
title_text = raw_blocks[0]['text'] + "\n" + raw_blocks[1]['text']
print("Title:", repr(title_text))

body_blocks = raw_blocks[8:]
print(f"Total body blocks: {len(body_blocks)}")

# Check word count of body blocks + header
all_text = " ".join(b['text'] for b in raw_blocks)
print("Total words in all blocks:", len(all_text.split()))
