"""The written material of a method for the optional fourth stage of an independent AI review.

After stage three is frozen, the reviewer may check the explanations and the
illustrated companion with its frozen selector. This module prepares what it
then receives: the method document and the companion with its diagrams and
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
from pathlib import Path
import re
import subprocess

from make_instruction_litmus import METHODS, ROOT, heading_targets

LINK = re.compile(r'(!?)\[([^\]]*)\]\(([^)\s]*)\)')


@dataclass(frozen=True)
class Packet:
    key: str
    companion: str            # docs/methods/illustrated/<companion>.md and its image folder
    games: str                # file-name prefix of the companion's games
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
        if target in targets:
            return f'{image}[{words}]({targets[target]})'
        if image:
            raise ValueError(f'image outside the packet: {target}')
        return words
    return LINK.sub(replace, text)


def packet_files(packet, method_source, companion_source, images, games):
    """Pure builder: every file the reviewer receives, by packet path."""
    method = next(m for m in METHODS if m.key == packet.key)
    text = method_source.replace('\r\n', '\n')
    for heading in packet.removed_sections:
        text = remove_section(text, heading)
    text = rewrite_links(text, {f'illustrated/{packet.companion}.md': 'companion/companion.md'})
    image_links = {target for image, _, target in LINK.findall(companion_source) if image}
    images = {name: data for name, data in images.items()
              if f'images/{packet.companion}/{name}' in image_links}
    companion_targets = {f'../{method.source}': '../method.md'}
    companion_targets.update({f'images/{packet.companion}/{name}': f'images/{name}' for name in images})
    companion_targets.update({f'../examples/{name}': f'games/{name}' for name in games})
    companion = rewrite_links(companion_source.replace('\r\n', '\n'), companion_targets)
    files = {'method.md': text.encode(), 'companion/companion.md': companion.encode()}
    files.update({f'companion/images/{name}': data for name, data in images.items()})
    files.update({f'companion/games/{name}': data for name, data in games.items()})
    for name, data in files.items():
        if name.endswith('.svg'):
            continue
        content = data.decode('utf-8')
        headings = heading_targets(content)
        for match in LINK.finditer(content):
            if not match.group(1) and match.group(3) in headings:
                continue
            target = (Path(name).parent / match.group(3)).as_posix()
            parts = []
            for part in target.split('/'):
                parts = parts[:-1] if part == '..' else parts + [part]
            if '/'.join(parts) not in files:
                raise ValueError(f'{name} links outside the packet: {match.group(3)}')
    for word in ('cargo ', 'krk_daniel', 'kqk_daniel', '.rs'):
        if word in text or word in companion:
            raise ValueError(f'reference to the program remains: {word!r}')
    return files


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def committed_material(key, commit):
    """The written material of one method at a commit: packet, source paths, texts, images and games."""
    packet = next((p for p in PACKETS if p.key == key), None)
    if packet is None:
        raise ValueError(f'no written material is defined for {key} yet')
    method = next(m for m in METHODS if m.key == key)
    blob = lambda name: git('show', f'{commit}:{name}')
    listed = lambda folder: git('ls-tree', '--name-only', commit, folder + '/').decode().splitlines()
    image_folder = f'docs/methods/illustrated/images/{packet.companion}'
    sources = {'method': 'docs/methods/' + method.source,
               'companion': f'docs/methods/illustrated/{packet.companion}.md'}
    return {'packet': packet, 'sources': sources, 'image_folder': image_folder,
            'method': blob(sources['method']).decode('utf-8'),
            'companion': blob(sources['companion']).decode('utf-8'),
            'images': {Path(name).name: blob(name) for name in listed(image_folder)},
            'games': {Path(name).name: blob(name) for name in listed('docs/methods/examples')
                      if Path(name).name.startswith(packet.games)}}
