#!/usr/bin/env python3
"""
Build a stroke auxiliary code database from rime-stroke data.
Convert: h→1(横) s→2(竖) p→3(撇) n→4(捺/点) z→5(折)
Aux code = first 2 strokes of each character as 2 digits.

Cross-references with the existing dictionary to only include needed chars.
"""

import json
import os
import re

STROKE_DICT_PATH = r'C:\Users\HorRyan4\AppData\Local\Temp\rime-stroke\stroke.dict.yaml'
OUTPUT_STROKE_DB = r'C:\claude\proj\stroke_aux_db.json'

STROKE_TO_DIGIT = {'h': '1', 's': '2', 'p': '3', 'n': '4', 'z': '5'}


def build_aux_db(input_dict_path=None):
    """Build char → aux_code mapping from rime-stroke dictionary."""
    aux_db = {}

    with open(STROKE_DICT_PATH, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('---') or line.startswith('...'):
                continue
            # Skip YAML header lines
            if ':' in line and line.index(':') < 5:
                continue

            parts = line.split('\t')
            if len(parts) >= 2:
                char = parts[0]
                strokes = parts[1].strip()
                if strokes and len(strokes) >= 2:
                    # Take first 2 strokes, convert to digits
                    try:
                        code = ''.join(STROKE_TO_DIGIT[s] for s in strokes[:2])
                        aux_db[char] = code
                    except KeyError:
                        pass
                elif strokes and len(strokes) == 1:
                    try:
                        code = STROKE_TO_DIGIT[strokes[0]]
                        aux_db[char] = code + code  # Repeat for single-stroke chars
                    except KeyError:
                        pass

    return aux_db


def apply_to_dict(input_dict_path, stroke_db, output_dict_path):
    """Apply stroke auxiliary codes to the converted dictionary."""
    line_re = re.compile(r'^([^\t]+)\t(\d+);(\d+)(?:\t([^\n]*))?$')
    header_re = re.compile(r'^(---|\.\.\.|name:|version:|sort:|use_preset|max_phrase|min_phrase)')

    total = 0
    updated = 0
    fallback = 0
    not_found = 0

    with open(input_dict_path, 'r', encoding='utf-8') as fin, \
         open(output_dict_path, 'w', encoding='utf-8') as fout:

        in_data = False
        for line in fin:
            stripped = line.rstrip('\n')

            # Copy YAML header
            if not in_data:
                if stripped == '...':
                    in_data = True
                fout.write(line)
                continue

            total += 1
            m = line_re.match(stripped)
            if not m:
                fout.write(line)
                continue

            word = m.group(1)
            shuangpin_code = m.group(2)
            old_aux = m.group(3)
            weight = m.group(4)

            # Only modify if we have stroke data
            if len(word) == 1 and word in stroke_db:
                new_aux = stroke_db[word]
                if weight:
                    fout.write(f'{word}\t{shuangpin_code};{new_aux}\t{weight}\n')
                else:
                    fout.write(f'{word}\t{shuangpin_code};{new_aux}\n')
                updated += 1
            else:
                # Keep original aux code as fallback
                fout.write(line)
                if len(word) == 1:
                    fallback += 1
                else:
                    not_found += 1

    print(f'Total entries: {total}')
    print(f'Updated with stroke aux: {updated}')
    print(f'Fallback (kept original): {fallback}')
    print(f'Multi-char skipped: {not_found}')


if __name__ == '__main__':
    print('Building stroke auxiliary code database...')
    stroke_db = build_aux_db()
    print(f'Loaded {len(stroke_db)} characters from rime-stroke')

    # Save aux DB for reuse
    with open(OUTPUT_STROKE_DB, 'w', encoding='utf-8') as f:
        json.dump(stroke_db, f, ensure_ascii=False, indent=0)
    print(f'Saved to {OUTPUT_STROKE_DB}')

    # Apply to the converted dictionary
    input_dict = r'C:\claude\proj\custom_shuangpin.dict.yaml'
    output_dict = r'C:\claude\proj\custom_shuangpin.dict.yaml'

    print('\nApplying to dictionary...')
    apply_to_dict(input_dict, stroke_db, output_dict)
    print('Done!')

    # Verify common characters
    print('\n=== Verification ===')
    test_chars = [
        ('一', '11'), ('二', '11'), ('三', '11'), ('十', '12'),
        ('八', '34'), ('人', '34'), ('大', '13'), ('上', '21'),
        ('口', '25'), ('日', '25'), ('月', '34'), ('山', '25'),
        ('火', '43'), ('木', '12'), ('门', '43'), ('我', '31'),
        ('你', '33'), ('的', '34'), ('了', '55'), ('是', '25'),
        ('好', '53'), ('中', '25'), ('国', '25'), ('不', '13'),
        ('有', '13'), ('在', '13'), ('水', '55'), ('心', '44'),
        ('也', '55'), ('要', '12'), ('为', '43'), ('生', '31'),
        ('时', '25'), ('用', '35'), ('说', '45'), ('学', '43'),
        ('年', '31'), ('和', '31'), ('得', '33'), ('对', '54'),
        ('自', '33'), ('己', '55'), ('家', '45'), ('都', '13'),
        ('可', '12'), ('以', '55'), ('这', '43'), ('从', '34'),
        ('看', '31'), ('天', '11'), ('老', '12'), ('师', '23'),
        ('春', '11'), ('秋', '34'), ('爱', '34'), ('欢', '54'),
        ('吃', '25'), ('喝', '25'), ('走', '12'), ('来', '12'),
        ('出', '55'), ('入', '34'), ('上', '21'), ('下', '13'),
        ('左', '13'), ('右', '13'), ('半', '43'), ('东', '12'),
    ]

    for ch, expected in test_chars:
        actual = stroke_db.get(ch, '--')
        if actual != expected:
            import sys
            sys.stdout.buffer.write(f'{ch}: expected={expected}, actual={actual}\n'.encode('utf-8'))
        elif actual != '--':
            import sys
            sys.stdout.buffer.write(f'{ch}: {actual} OK\n'.encode('utf-8'))

    missing = [ch for ch, _ in test_chars if ch not in stroke_db]
    if missing:
        import sys
        sys.stdout.buffer.write(('\nMissing: ' + ', '.join(missing) + '\n').encode('utf-8'))
