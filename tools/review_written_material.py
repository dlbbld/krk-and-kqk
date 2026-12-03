"""The written material of a method for the optional fourth stage of an independent AI review.

After stage three is frozen, the reviewer may check the explanations and the
method book with its frozen selector. This module prepares what it
then receives: the method document and the HTML book with its diagrams and
games, from committed sources. The sections of the method document that
report measurements and implementation are removed, and links to project
records become plain words. No figure is hidden: that reviewer has its own
measurement and has seen the author's program.

tools/prepare_independent_review.py calls this module for `--with-companion`.
There is no command here. Until 2026-12-02 the module was
tools/prepare_high_level_review.py and also built the packet of the separate
high-level review, which Daniel removed on that day.
"""
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

from make_instruction_litmus import METHODS, ROOT, heading_targets

LINK = re.compile(r'(!?)\[([^\]]*)\]\(([^)\s]*)\)')
BOOK_MEMBER = 'companion/method-book.html'
HTML_HREF = re.compile(r'''\s+href\s*=\s*(["'])(.*?)\1''', re.I)
RELEASE_BLOB = re.compile(r'^https://github\.com/dlbbld/krk-and-kqk/blob/[^/]+/')


@dataclass(frozen=True)
class Packet:
    key: str
    companion: str            # stem of the standalone method book
    games: str                # file-name prefix of the annotated PGNs
    removed_sections: tuple   # headings whose whole section reports measurements or code


PACKETS = (
    Packet('krk-half', 'krk-half-board', 'krk-half-illustrated-', ('### Measurements and source status',)),
    Packet('krk-quarter', 'krk-quarter-board', 'krk-quarter-illustrated-', ('### Verification and scope',)),
    Packet('kqk-knight-follow', 'kqk-knight-follow', 'kqk-knight-follow-illustrated-',
           ('### Verification and scope',)),
)


def remove_section(text, heading):
    """Remove a heading and everything up to the next heading of its level or above."""
    lines = text.splitlines(keepends=True)
    hits = [i for i, line in enumerate(lines) if line.rstrip('\n') == heading]
    if len(hits) != 1:
        raise ValueError(f'section to remove not found exactly once: {heading}')
    level = len(heading) - len(heading.lstrip('#'))
    end = len(lines)
    for i in range(hits[0] + 1, len(lines)):
        match = re.match(r'(#+) ', lines[i])
        if match and len(match.group(1)) <= level:
            end = i
            break
    return ''.join(lines[:hits[0]] + lines[end:])


def rewrite_links(text, targets):
    """Point links at packet files; keep only the words of every other link."""
    def replace(match):
        image, words, target = match.groups()
        if not image and target.startswith('#'):
            return match[0]  # The finished packet checks the destination below.
        path, marker, fragment = target.partition('#')
        if path in targets:
            return f'{image}[{words}]({targets[path]}{marker}{fragment})'
        if path.endswith('.pgn'):
            raise ValueError(f'game outside the packet: {target}')
        if image:
            raise ValueError(f'image outside the packet: {target}')
        return words
    return LINK.sub(replace, text)


class BookLinks(HTMLParser):
    """Inventory the HTML's actual links and embedded diagram targets."""

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add('#' + attrs['id'])
        self.targets.extend(attrs[key] for key in ('href', 'xlink:href', 'src') if key in attrs)


def packet_files(packet, method_source, companion_source, games):
    """Pure builder: every file the reviewer receives, by packet path."""
    method = next(m for m in METHODS if m.key == packet.key)
    text = method_source.replace('\r\n', '\n')
    for heading in packet.removed_sections:
        text = remove_section(text, heading)
    method_targets = {f'illustrated/{packet.companion}-method-book.html': BOOK_MEMBER}
    method_targets.update({f'examples/{name}': f'companion/games/{name}' for name in games})
    text = rewrite_links(text, method_targets)
    headings = heading_targets(text)
    method_path = 'docs/methods/' + method.source
    game_paths = {'docs/methods/examples/' + name: 'games/' + name for name in games}

    def book_link(match):
        url = match[2]
        if url.startswith('#'):
            return match[0]
        path, marker, fragment = url.partition('#')
        release = RELEASE_BLOB.match(path)
        if release:
            path = path[release.end():]
            if path == method_path and (not marker or marker + fragment in headings):
                return f' href="../method.md{marker}{fragment}"'
            if path in game_paths and not marker:
                return f' href="{game_paths[path]}"'
        if url.endswith('.pgn'):
            raise ValueError(f'game outside the packet: {url}')
        return ''  # Keep the printed label for outside sources.

    companion = re.sub(r'<a\b[^>]*>', lambda tag: HTML_HREF.sub(book_link, tag[0]),
                       companion_source.replace('\r\n', '\n'), flags=re.I)
    files = {'method.md': text.encode(), BOOK_MEMBER: companion.encode()}
    files.update({f'companion/games/{name}': data for name, data in games.items()})
    book = BookLinks()
    book.feed(companion)
    method_links = headings | set(files) | {BOOK_MEMBER + target for target in book.ids}
    for _, _, url in LINK.findall(text):
        if url not in method_links:
            raise ValueError(f'method.md links outside the packet: {url}')
    allowed = book.ids | set(game_paths.values()) | {'../method.md'} | {'../method.md' + h for h in headings}
    for url in book.targets:
        if url not in allowed:
            raise ValueError(f'{BOOK_MEMBER} links outside the packet: {url}')
    for word in ('cargo ', 'krk_daniel', 'kqk_daniel', '.rs'):
        if word in text or word in companion:
            raise ValueError(f'reference to the program remains: {word!r}')
    return files


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def committed_material(key, commit):
    """Read the written material and its annotated games from one commit."""
    packet = next((p for p in PACKETS if p.key == key), None)
    if packet is None:
        raise ValueError(f'no written material is defined for {key} yet')
    method = next(m for m in METHODS if m.key == key)
    blob = lambda name: git('show', f'{commit}:{name}')
    listed = lambda folder: git('ls-tree', '--name-only', commit, folder + '/').decode().splitlines()
    sources = {'method': 'docs/methods/' + method.source,
               'companion': f'docs/methods/illustrated/{packet.companion}-method-book.html'}
    texts = {key: blob(name).decode('utf-8') for key, name in sources.items()}
    games = {}
    for path in listed('docs/methods/examples'):
        name = Path(path).name
        if name.endswith('.pgn') and (name.startswith(packet.games)
                or any(f'examples/{name}' in text for text in texts.values())):
            games[name] = blob(path)
    return {'packet': packet, 'sources': sources, **texts, 'games': games}
