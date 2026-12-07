#!/usr/bin/env python3
"""Write the paper's appendix from the exact instruction excerpts.

The excerpt is the one the instruction-only review packets use
(tools/make_instruction_litmus.py): definitions plus playing instructions,
without explanations or examples. Only Markdown markup is converted; the
wording is unchanged. Usage: python paper/tools/instructions_to_tex.py
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from make_instruction_litmus import METHODS, heading_anchor, instruction_excerpt  # noqa: E402

PAPER_METHODS = ('krk-half', 'krk-quarter', 'kqk-knight-follow')
OUT = ROOT / 'paper' / 'generated'
# Each method is a part (A.1 to A.3) of the instructions appendix, so its headings start one level down.
LEVELS = {2: 'subsubsection*', 3: 'apphead', 4: 'appsubhead'}
SPECIAL = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
           '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}


def escape(text):
    text = ''.join(SPECIAL.get(c, c) for c in text)
    text = text.replace('–', '--').replace('—', '---')
    text = re.sub(r'\[([^\]]+)\]\(\\#([a-z0-9-]+)\)', r'\\hyperref[app:\2]{\1}', text)
    # Keep a closing (*) mark on the line of the text it belongs to.
    text = re.sub(r' \*$', '~*', text)
    return re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', text)


def table(rows):
    cells = [[escape(c.strip()) for c in r.strip().strip('|').split('|')] for r in rows]
    head, body = cells[0], cells[2:]
    spec = 'l' * len(head)
    lines = [r'\begin{center}', rf'\begin{{tabular}}{{{spec}}}', r'\toprule',
             ' & '.join(head) + r' \\', r'\midrule']
    lines += [' & '.join(r) + r' \\' for r in body]
    return lines + [r'\bottomrule', r'\end{tabular}', r'\end{center}']


def convert(markdown):
    out, stack, para, rows = [], [], [], []
    # Add navigation without changing the instruction excerpt used by reviewers.
    if '### Rare corner start mate' in markdown:
        markdown = markdown.replace('perform the rare corner start mate.',
                                    'perform the [rare corner start mate](#rare-corner-start-mate).')
    linked = set(re.findall(r'\]\(#([a-z0-9-]+)\)', markdown))
    blank = False

    def flush_para():
        if para:
            out.append(escape(' '.join(para)))
            out.append('')
            para.clear()

    def close_lists(depth=0):
        while len(stack) > depth:
            out.append(r'\end{%s}' % stack.pop()[1])

    # Join soft-wrapped item text before interpreting inline emphasis. Escaping
    # each physical line separately can pair bold markers across two spans.
    lines = []
    for raw in markdown.splitlines():
        if (raw.startswith('  ') and raw.strip() and lines and lines[-1].strip()
                and not re.match(r'^\s*(?:[-*]|\d+\.) ', raw)):
            lines[-1] += ' ' + raw.strip()
        else:
            lines.append(raw)
    for raw in lines:
        line = raw.rstrip()
        if rows and not line.startswith('|'):
            out.extend(table(rows))
            rows.clear()
        if not line.strip():
            flush_para()
            blank = True
            continue
        was_blank, blank = blank, False
        heading = re.match(r'^(#{1,5}) (.*)$', line)
        if heading:
            flush_para()
            close_lists()
            level = len(heading.group(1))
            if level == 1:
                continue  # the appendix part's title replaces the method name
            if heading.group(2) == 'Rare corner start mate':
                out.append(r'\clearpage')
            anchor = heading_anchor(heading.group(2))
            if anchor in linked:
                out.append(rf'\phantomsection\label{{app:{anchor}}}')
            out.append(r'\%s{%s}' % (LEVELS[level], escape(heading.group(2))))
            continue
        if line.startswith('|'):
            flush_para()
            close_lists()
            rows.append(line)
            continue
        item = re.match(r'^(\s*)([-*]|\d+\.) (.*)$', line)
        if item and stack and not was_blank and item.group(2) == '-' and item.group(3).startswith('Then '):
            # A wrapped " - Then ..." continuation, not a sub-item.
            out[-1] += ' - ' + escape(item.group(3))
            continue
        if item:
            flush_para()
            depth = len(item.group(1)) // 2 + 1
            kind = 'enumerate' if item.group(2)[0].isdigit() else 'itemize'
            close_lists(depth)
            while len(stack) < depth:
                out.append(r'\begin{%s}' % kind)
                stack.append((depth, kind))
            if stack and stack[-1][1] != kind:
                close_lists(depth - 1)
                out.append(r'\begin{%s}' % kind)
                stack.append((depth, kind))
            out.append(r'\item ' + escape(item.group(3)))
            continue
        indent = len(line) - len(line.lstrip())
        if stack and indent >= 2:
            if was_blank:
                # A new paragraph of the item its indentation belongs to:
                # two spaces is the top-level item, four the nested one.
                close_lists(max(1, indent // 2))
                out.append(r'\par ' + escape(line.strip()))
            else:
                out[-1] += ' ' + escape(line.strip())
            continue
        close_lists()
        para.append(line.strip())
    if rows:
        out.extend(table(rows))
    flush_para()
    close_lists()
    return '\n'.join(out).rstrip() + '\n'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for method in METHODS:
        if method.key not in PAPER_METHODS:
            continue
        source = (ROOT / 'docs/methods' / method.source).read_text(encoding='utf-8')
        excerpt = instruction_excerpt(source, method)
        digest = hashlib.sha256(excerpt).hexdigest()
        header = (f'% Generated by paper/tools/instructions_to_tex.py from docs/methods/{method.source}.\n'
                  f'% Exact instruction excerpt SHA-256: {digest}\n'
                  '% Do not edit; regenerate after changing the instructions.\n')
        (OUT / f'instructions-{method.key}.tex').write_text(header + convert(excerpt.decode('utf-8')),
                                                           encoding='utf-8')
        print(f'{method.key}: {digest}')


if __name__ == '__main__':
    main()
