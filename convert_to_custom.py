#!/usr/bin/env python3
"""
Convert the 6th-edition 9-key Shuangpin dictionary to the custom 9-key layout
with stroke auxiliary codes.

Usage:
  python convert_dict.py

Reads: jiujian_shuangpin_diliuban.dict.yaml (existing, same dir)
Writes: custom_shuangpin.dict.yaml (new)
Also writes: custom_shuangpin.schema.yaml (new)
"""

import re
import os

from pypinyin import pinyin, Style

# ========== Layout mapping from custom-9key-shuangpin-layout.txt ==========

INITIAL_MAP = {
    'c': '2', 'd': '3', 'b': '2', 'f': '3', 'g': '4', 'h': '4',
    'ch': '1', 'j': '5', 'k': '5', 'l': '5', 'm': '6', 'n': '6',
    'p': '7', 'q': '7', 's': '7', 'r': '7', 't': '8', 'sh': '8',
    'zh': '5', 'w': '9', 'x': '9', 'y': '9', 'z': '9',
}

FINAL_MAP = {
    'a': '2', 'o': '6', 'e': '3', 'i': '4', 'u': '8', 'v': '8',
    'ai': '5', 'ei': '9', 'ui': '8', 'ao': '5', 'ou': '2',
    'iu': '7', 'ie': '9', 've': '8', 'er': '3',
    'an': '6', 'en': '3', 'in': '6', 'un': '5', 'vn': '5',
    'ang': '4', 'eng': '1', 'ing': '1', 'ong': '7',
    'ia': '4', 'iao': '2', 'ian': '6', 'iang': '3', 'iong': '7',
    'ua': '9', 'uo': '6', 'uai': '1', 'uan': '7', 'uang': '3',
    'ueng': '1',  # rare, map to eng
    'van': '7',   # 元 yuan etc (pypinyin uses 'van')
    've': '8',    # 月 yue etc (pypinyin uses 've')
    'vn': '5',    # 云 yun etc (pypinyin uses 'vn')
    'ue': '8',    # 觉 jue, 学 xue, 月 yue (üe written as ue after j/q/x/y)
}

# All possible single-letter and multi-letter initials
MULTI_INITIALS = {'zh', 'ch', 'sh'}
SINGLE_INITIALS = set('bcdfghjklmnpqrstwxyz')


def pny_to_shuangpin(pyn):
    """Convert a pinyin string to 2-digit Shuangpin code using custom layout."""
    pyn = pyn.lower().strip()
    if not pyn:
        return None

    # Determine initial and "rest" (the rest of pinyin after the initial)
    initial = ''
    rest = pyn

    if pyn[:2] in MULTI_INITIALS:
        initial = pyn[:2]
        rest = pyn[2:]
    elif pyn[:1] in SINGLE_INITIALS:
        initial = pyn[:1]
        rest = pyn[1:]

    # Get initial digit
    if initial:
        init_d = INITIAL_MAP.get(initial)
        if not init_d:
            return None
    else:
        # Zero initial
        init_d = '2'

    # Translate "rest" into a final from FINAL_MAP
    # Most rest strings are already valid finals; a few need normalization
    final = rest
    # Normalize common written-pinyin forms
    # (these happen because we split spelled pinyin, not phonological)
    if rest == 'iu':
        final = 'iu'      # already in map
    elif rest == 'ui':
        final = 'ui'      # already in map
    elif rest == 'un':
        final = 'un'      # already in map
    elif rest == 've':
        final = 've'      # already in map
    # Note: "you" → y+ou → rest="ou", already in map ✓
    #        "wei" → w+ei → rest="ei", already in map ✓
    #        "wen" → w+en → rest="en", already in map ✓
    #        "yi"  → y+i  → rest="i", already in map ✓
    #        "ye"  → y+e  → rest="e", already in map ✓
    #        "wu"  → w+u  → rest="u", already in map ✓
    #        "yu"  → y+u  → rest="u", map to "v" (ü)
    #        "yue" → y+ue → rest="ue", map to "ve"

    # Special: written "u" after y represents ü → v
    if initial == 'y' and rest == 'u':
        final = 'v'
    # "ue" after y → "ve" (üe)
    elif initial == 'y' and rest == 'ue':
        final = 've'
    # "uan" after y → "van" (üan)
    elif initial == 'y' and rest == 'uan':
        final = 'van'
    # "un" after y → "vn" (ün)
    elif initial == 'y' and rest == 'un':
        final = 'vn'

    final_d = FINAL_MAP.get(final)
    if not final_d:
        # Fallback: try direct lookup of rest
        final_d = FINAL_MAP.get(rest)
    if not final_d:
        return None

    return init_d + final_d


def char_to_shuangpin(ch):
    """Get the 2-digit Shuangpin code for a single CJK character."""
    # Get spelled pinyin (NORMAL style = without tone marks)
    try:
        pyn = pinyin(ch, style=Style.NORMAL)[0][0]
    except Exception:
        return None
    if not pyn:
        return None
    return pny_to_shuangpin(pyn)


def is_cjk(ch):
    """Check if a character is CJK (Chinese/Japanese/Korean ideograph)."""
    cp = ord(ch)
    # Basic CJK Unified Ideographs + Extension A
    if 0x4E00 <= cp <= 0x9FFF:
        return True
    if 0x3400 <= cp <= 0x4DBF:
        return True
    # CJK Unified Ideographs Extension B
    if 0x20000 <= cp <= 0x2A6DF:
        return True
    # CJK Compatibility Ideographs
    if 0xF900 <= cp <= 0xFAFF:
        return True
    # CJK Radicals Supplement / Kangxi Radicals
    if 0x2E80 <= cp <= 0x2EFF:
        return True
    if 0x2F00 <= cp <= 0x2FDF:
        return True
    # CJK Symbols and Punctuation (○, 〓, etc.)
    if 0x3000 <= cp <= 0x303F:
        return True
    # CJK Strokes
    if 0x31C0 <= cp <= 0x31EF:
        return True
    # Enclosed CJK / CJK Compatibility
    if 0x3200 <= cp <= 0x32FF:
        return True
    if 0x3300 <= cp <= 0x33FF:
        return True
    # Bopomofo / Bopomofo Extended
    if 0x3100 <= cp <= 0x312F:
        return True
    if 0x31A0 <= cp <= 0x31BF:
        return True
    return False


def is_cjk_string(s):
    """Check if a string is entirely CJK characters."""
    return all(is_cjk(c) for c in s)


# ========== Dictionary conversion ==========

def convert_dict(input_path, output_path):
    """Convert dictionary from old encoding to new custom layout."""
    line_re = re.compile(r'^([^\t]+)\t(\d+);(\d+)(?:\t([^\n]*))?$')

    total = 0
    converted = 0
    skipped_no_pinyin = 0
    skipped_not_cjk = 0
    skipped_other = 0

    with open(input_path, 'r', encoding='utf-8') as fin, \
         open(output_path, 'w', encoding='utf-8') as fout:

        # Copy header (everything before the ... data marker)
        in_header = True
        for line in fin:
            stripped = line.rstrip('\n')
            if in_header:
                fout.write(line)
                if stripped == '...':
                    in_header = False
                    # Write a comment about the conversion
                    fout.write('#\n')
                    fout.write('# Converted from 第六版 to custom 9-key layout\n')
                    fout.write('# Shuangpin layout: custom-9key-shuangpin-layout.txt\n')
                    fout.write('# Stroke auxiliary codes preserved from original\n')
                    fout.write('#\n')
                continue

            total += 1
            m = line_re.match(stripped)
            if not m:
                # Lines that don't match the expected format
                fout.write(line)
                skipped_other += 1
                continue

            word = m.group(1)
            old_code = m.group(2)
            aux_code = m.group(3)
            weight = m.group(4)

            # For kaomoji and non-CJK strings, keep old code
            if not is_cjk_string(word):
                fout.write(line)
                skipped_not_cjk += 1
                continue

            # For multi-character CJK words, try converting each char
            if len(word) > 1:
                # Multi-char: keep old encoding for now
                fout.write(line)
                continue

            # Single CJK character: convert
            new_code = char_to_shuangpin(word)
            if new_code is None:
                fout.write(line)
                skipped_no_pinyin += 1
                continue

            if weight:
                fout.write(f'{word}\t{new_code};{aux_code}\t{weight}\n')
            else:
                fout.write(f'{word}\t{new_code};{aux_code}\n')
            converted += 1

    print(f'Total entries processed: {total}')
    print(f'Converted: {converted}')
    print(f'Skipped non-CJK: {skipped_not_cjk}')
    print(f'Skipped (no pinyin): {skipped_no_pinyin}')
    print(f'Skipped (other): {skipped_other}')
    return converted


# ========== Schema generation ==========

SCHEMA_TEMPLATE = """# Rime schema
# encoding: utf-8

schema:
  schema_id: custom_shuangpin
  name: 自定义双拼+笔画
  version: "2026.06.19"
  author:
    - Generated from 第六版 + custom 9-key layout
  description: |
    自定义九键双拼+笔画输入方案（基于 rime-stroke hspnz 数据）。
    手机端和电脑端按键按物理位置一一对应。
    双拼码后按 * 键输入笔画辅助码（首两笔）。

    手机键盘          电脑小键盘
    1 2 3            7 8 9
    4 5 6    ===     4 5 6
    7 8 9            1 2 3

    双拼键位（手机码）：
    声母  1:ch  2:b c  3:d f  4:g h  5:j k l zh
          6:m n  7:p q r s  8:sh t  9:w x y z
    韵母  1:eng uai  2:a iao ou  3:e en er uang iang
          4:ang i ia  5:ai ao un  6:ian an in o uo
          7:iong ong uan iu  8:u ue ui  9:ua ie ei

    笔画码（前两笔）：1=横 2=竖 3=撇 4=捺/点 5=折
    电脑小键盘上：7=横 8=竖 9=撇 4=捺/点 5=折
    数字行直接按 1-9，和手机布局一致。

switches:
  - name: ascii_mode
    reset: 0
    states: [ 中文, 西文 ]
  - name: full_shape
    states: [ 半角, 全角 ]
  - name: simplification
    states: [ 汉字, 漢字 ]
  - name: ascii_punct
    states: [ 。，, ．， ]

engine:
  processors:
    - ascii_composer
    - recognizer
    - key_binder
    - speller
    - punctuator
    - selector
    - navigator
    - express_editor
  segmentors:
    - ascii_segmentor
    - matcher
    - abc_segmentor
    - punct_segmentor
    - fallback_segmentor
  translators:
    - punct_translator
    - script_translator
  filters:
    - simplifier
    - uniquifier

speller:
  alphabet: "123456789;"
  delimiter: " '"
  algebra:
    - derive/^(\\d*);(\\d)(\\d*)$/$1;$2/
    - derive/^(\\d*);(\\d*)$/$1/

translator:
  dictionary: custom_shuangpin
  prism: custom_shuangpin
  enable_charset_filter: true
  enable_completion: false
  enable_sentence: true
  enable_user_dict: true
  encode_commit_history: true
  max_phrase_length: 7

menu:
  page_size: 5
  alternative_select_keys: "asdfg"

punctuator:
  import_preset: default

key_binder:
  import_preset: default
  bindings:
    - { when: always, accept: KP_Multiply, send: semicolon }
    - { when: composing, accept: KP_0, send: space }
    - { when: paging, accept: KP_Add, send: Page_Down }
    - { when: has_menu, accept: KP_Add, send: Page_Down }
    - { when: composing, accept: KP_Add, send: Page_Down }
    - { when: paging, accept: KP_Subtract, send: Page_Up }
    - { when: has_menu, accept: KP_Subtract, send: Page_Up }
    - { when: composing, accept: KP_Subtract, send: Page_Up }
    # 小键盘 → 手机键位映射（物理位置对应）
    # GUI:  7 8 9     手机: 1 2 3
    #       4 5 6   =       4 5 6
    #       1 2 3           7 8 9
    - { when: always, accept: KP_7, send_sequence: "1" }
    - { when: always, accept: KP_8, send_sequence: "2" }
    - { when: always, accept: KP_9, send_sequence: "3" }
    - { when: always, accept: KP_4, send_sequence: "4" }
    - { when: always, accept: KP_5, send_sequence: "5" }
    - { when: always, accept: KP_6, send_sequence: "6" }
    - { when: always, accept: KP_1, send_sequence: "7" }
    - { when: always, accept: KP_2, send_sequence: "8" }
    - { when: always, accept: KP_3, send_sequence: "9" }

recognizer:
  import_preset: default
"""


def generate_schema(output_path):
    """Generate the schema YAML file."""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(SCHEMA_TEMPLATE)
    print(f'Schema written to: {output_path}')


# ========== Main ==========

if __name__ == '__main__':
    base_dir = r'C:\claude\proj'

    input_dict = os.path.join(base_dir, 'jiujian_shuangpin_diliuban.dict.yaml')
    output_dict = os.path.join(base_dir, 'custom_shuangpin.dict.yaml')
    output_schema = os.path.join(base_dir, 'custom_shuangpin.schema.yaml')

    print(f'Reading dictionary: {input_dict}')
    print(f'Writing dictionary: {output_dict}')
    print('---')

    converted = convert_dict(input_dict, output_dict)

    print('---')
    print(f'Dictionary conversion complete. {converted} entries converted.')

    generate_schema(output_schema)
    print('Done!')
