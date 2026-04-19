"""
MemeLang Translator
Bidirectional translator: MemeLang ↔ Python
"""

import re


# ─── MemeLang → Python ──────────────────────────────────────

MEMELANG_TO_PYTHON = {
    # Original keywords
    'lowkey': 'let',
    'lockedIn': 'const',
    'yap': 'print',
    'vibeCheck': 'if',
    'nahBut': 'elif',
    'nah': 'else',
    'letHimCook': 'while',
    'mission': 'def',
    'itIsWhatItIs': 'return',
    'skillIssue': 'raise Exception',
    'gg': 'exit(0)',
    'fr': 'True',
    'cap': 'False',
    'ghosted': 'None',
    'plusRatio': 'and',
    'orNah': 'or',
    'sus': 'not',
    'be': '==',
    'noBe': '!=',
    # v2.0 keywords
    'ratio': 'for',
    'slay': 'break',
    'periodt': 'continue',
    'noCap': 'assert',
    'mid': 'pass',
    'rizz': 'import',
    'caught': 'try',
    'fumbled': 'except Exception',
    'sheesh': '# increment',
    'ratiod': '# decrement',
    'bussin': 'f',
    'delulu': 'random.randint',
    'based': 'dict',
    'slaps': '.get',
    'ate': '|>',
    'main character': 'if __name__ == "__main__"',
    'lowkey lowkey': '+=',
    # Aliases
    'spill': 'print',
    'sigma': 'def',
    'quest': 'def',
    'vibe': 'if',
    'cookBro': 'while',
    'deadass': 'True',
    'W': 'True',
    'lying': 'False',
    'L': 'False',
    'snatched': 'const',
    'aura': 'const',
    'npc': 'None',
    'cropOut': 'raise Exception',
}

PYTHON_TO_MEMELANG = {
    'let': 'lowkey',
    'const': 'lockedIn',
    'print': 'yap',
    'if': 'vibeCheck',
    'elif': 'nahBut',
    'else': 'nah',
    'while': 'letHimCook',
    'def': 'mission',
    'return': 'itIsWhatItIs',
    'raise': 'skillIssue',
    'exit': 'gg',
    'True': 'fr',
    'False': 'cap',
    'None': 'ghosted',
    'and': 'plusRatio',
    'or': 'orNah',
    'not': 'sus',
    '==': 'be',
    '!=': 'noBe',
    # v2.0
    'for': 'ratio',
    'break': 'slay',
    'continue': 'periodt',
    'assert': 'noCap',
    'pass': 'mid',
    'import': 'rizz',
    'try': 'caught',
    'except': 'fumbled',
}


def memelang_to_python(source: str) -> str:
    """
    Translate MemeLang source code to readable Python-like pseudocode.
    This is a best-effort keyword-level translation for display purposes.
    """
    lines = source.split('\n')
    result = []
    indent_level = 0

    for line in lines:
        stripped = line.strip()

        # Skip comments
        if stripped.startswith('💀') or stripped.startswith('//'):
            comment_text = stripped.lstrip('💀').lstrip('//').strip()
            result.append('    ' * indent_level + f'# {comment_text}')
            continue

        if not stripped:
            result.append('')
            continue

        translated = stripped

        # Handle braces → Python indentation
        if translated == '}':
            indent_level = max(0, indent_level - 1)
            continue

        # Handle multi-word tokens first (before single-word replacements)
        translated = translated.replace('main character', 'if __name__ == "__main__"')
        translated = translated.replace('lowkey lowkey', '# augmented assign:')

        # Handle ratio → for loop translation
        ratio_match = re.match(r'ratio\s+(\w+)\s+in\s+range\((.+?),\s*(.+?)\)', translated)
        if ratio_match:
            var = ratio_match.group(1)
            start = ratio_match.group(2)
            end = ratio_match.group(3)
            rest = translated[ratio_match.end():]
            translated = f'for {var} in range({start}, {end}){rest}'

        # Handle caught/fumbled → try/except
        if translated.strip().startswith('caught'):
            translated = translated.replace('caught', 'try', 1)
        if translated.strip().startswith('fumbled'):
            translated = translated.replace('fumbled', 'except Exception as e', 1)

        # Handle sheesh/ratiod
        sheesh_match = re.match(r'sheesh\s+(\w+)', translated)
        if sheesh_match:
            var = sheesh_match.group(1)
            translated = f'{var} += 1'
        ratiod_match = re.match(r'ratiod\s+(\w+)', translated)
        if ratiod_match:
            var = ratiod_match.group(1)
            translated = f'{var} -= 1'

        # Handle noCap → assert
        nocap_match = re.match(r'noCap\s*\((.+?)\)\s*(.+)', translated)
        if nocap_match:
            cond = nocap_match.group(1)
            msg = nocap_match.group(2)
            translated = f'assert {cond}, {msg}'

        # Handle bussin → f-string
        translated = re.sub(r'bussin\((.+?)\)', r'f\1', translated)

        # Handle delulu → random.randint
        translated = re.sub(r'delulu\((.+?),\s*(.+?)\)', r'random.randint(\1, \2)', translated)

        # Handle based → dict
        translated = re.sub(r'based\s*\{', '{', translated)

        # Handle slaps → bracket access
        slaps_match = re.sub(r'(\w+)\s+slaps\s+"([^"]+)"', r'\1["\2"]', translated)
        if slaps_match != translated:
            translated = slaps_match

        # Replace keywords (order matters — longer first)
        for meme, python in sorted(MEMELANG_TO_PYTHON.items(), key=lambda x: -len(x[0])):
            if meme in ('main character', 'lowkey lowkey', 'sheesh', 'ratiod', 'ratio',
                        'caught', 'fumbled', 'noCap', 'bussin', 'delulu', 'based', 'slaps'):
                continue  # Already handled above
            # Use word boundary to avoid partial replacements
            translated = re.sub(r'\b' + re.escape(meme) + r'\b', python, translated)

        # Handle block openings (remove { and add :)
        if translated.rstrip().endswith('{'):
            translated = translated.rstrip()[:-1].rstrip() + ':'
            result.append('    ' * indent_level + translated)
            indent_level += 1
            continue

        # Handle 'let' and 'const' → just variable assignment in Python
        translated = re.sub(r'^let\s+', '', translated)
        translated = re.sub(r'^const\s+', '', translated)

        # Handle gg → exit(0)
        if translated.strip() == 'exit(0)':
            translated = 'exit(0)'

        result.append('    ' * indent_level + translated)

    return '\n'.join(result)


def python_to_memelang(source: str) -> str:
    """
    Translate Python source code to MemeLang (best-effort keyword swapping).
    This is the "Translate to Brainrot" feature.
    """
    lines = source.split('\n')
    result = []

    for line in lines:
        stripped = line.strip()

        # Skip empty lines
        if not stripped:
            result.append('')
            continue

        # Handle comments
        if stripped.startswith('#'):
            comment_text = stripped.lstrip('#').strip()
            result.append(f'💀 {comment_text}')
            continue

        translated = stripped

        # Handle for → ratio loop
        for_match = re.match(r'for\s+(\w+)\s+in\s+range\((.+?)\)', translated)
        if for_match:
            var = for_match.group(1)
            range_args = for_match.group(2)
            rest = translated[for_match.end():]
            translated = f'ratio {var} in range({range_args}){rest}'

        # Handle try/except → caught/fumbled
        if translated.strip() == 'try:':
            translated = 'caught {'
            result.append(translated)
            continue
        except_match = re.match(r'except\s+.*:', translated)
        if except_match:
            translated = 'fumbled {'
            result.append(translated)
            continue

        # Handle assert → noCap
        assert_match = re.match(r'assert\s+(.+?),\s*(.+)', translated)
        if assert_match:
            cond = assert_match.group(1)
            msg = assert_match.group(2)
            translated = f'noCap ({cond}) {msg}'

        # Handle break/continue/pass
        if translated.strip() == 'break':
            translated = 'slay'
        elif translated.strip() == 'continue':
            translated = 'periodt'
        elif translated.strip() == 'pass':
            translated = 'mid'

        # Handle += / -=
        aug_match = re.match(r'(\w+)\s*\+=\s*1\s*$', translated)
        if aug_match:
            translated = f'sheesh {aug_match.group(1)}'
        aug_match2 = re.match(r'(\w+)\s*-=\s*1\s*$', translated)
        if aug_match2:
            translated = f'ratiod {aug_match2.group(1)}'

        # Replace Python keywords with MemeLang (longer first)
        for python, meme in sorted(PYTHON_TO_MEMELANG.items(), key=lambda x: -len(x[0])):
            if python in ('for', 'try', 'except', 'assert', 'break', 'continue', 'pass'):
                continue  # Already handled above
            translated = re.sub(r'\b' + re.escape(python) + r'\b', meme, translated)

        # Handle def → mission and add braces
        if translated.strip().startswith('mission '):
            # Remove trailing colon if present
            translated = translated.rstrip(':')
            translated += ' {'
            result.append(translated)
            continue

        # Handle if/elif/else/while → add parentheses and braces
        for keyword in ['vibeCheck', 'nahBut', 'letHimCook']:
            pattern = rf'^({keyword})\s+(.+?):\s*$'
            match = re.match(pattern, translated)
            if match:
                cond = match.group(2)
                translated = f'{keyword} ({cond}) {{'
                break

        if translated.strip() == 'nah:':
            translated = 'nah {'

        # Handle trailing colon (block end) → add closing brace hint
        if translated.rstrip().endswith(':') and not translated.strip().startswith('💀'):
            translated = translated.rstrip()[:-1]

        # Handle variable assignments (add lowkey)
        assignment_match = re.match(r'^(\w+)\s*=\s*(.+)$', translated)
        if assignment_match and not any(
            translated.startswith(k) for k in ['vibeCheck', 'nahBut', 'nah', 'letHimCook', 'mission', 'itIsWhatItIs', 'lowkey', 'lockedIn', 'ratio', 'caught', 'fumbled']
        ):
            var_name = assignment_match.group(1)
            value = assignment_match.group(2)
            translated = f'lowkey {var_name} = {value}'

        result.append(translated)

    # Add closing braces (best effort based on indent tracking)
    return '\n'.join(result)
