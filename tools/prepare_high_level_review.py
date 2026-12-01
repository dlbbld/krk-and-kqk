"""Prepare one high-level review packet from committed sources.

A high-level review gives an independent AI the complete written material of
a method: definitions, playing instructions, explanations and the illustrated
companion. It gives no program, test or measured result. The reviewer
implements the method, plays every permitted game and writes result files,
which tools/high_level_review_compare.py compares with the author's graph.

The author's measured figures are removed from the packet, so the reviewer
cannot fit its reading to them. The builder fails if one of them remains.
One allowance, by Daniel on 2026-11-17: a companion's longest-defence section
and its game stay in the packet, so the reviewer of such a method sees the
maximum. The number of starts and the mean stay hidden there too.
No AI review is run here.
"""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess

from high_level_review_compare import author_tables, figures
from make_instruction_litmus import METHODS, ROOT, archive_bytes, heading_targets, sha256
from method_tools import SOURCE_FILES

LINK = re.compile(r'(!?)\[([^\]]*)\]\(([^)\s]*)\)')


@dataclass(frozen=True)
class Packet:
    key: str
    companion: str            # docs/methods/illustrated/<companion>.md and its image folder
    games: str                # file-name prefix of the companion's games
    removed_sections: tuple   # headings whose whole section reports measurements or code
    hide_numbers: tuple       # measured whole numbers of earlier or other variants
    hide_decimals: tuple      # first digits of their measured means
    longest: str = ''         # the companion's longest-defence game, if it shows one
    hidden_counts: tuple = ()  # measured counts also hidden in longest-defence material


PACKETS = (
    Packet('krk-half', 'krk-half-board', 'krk-half-illustrated-',
           ('### Measurements and source status',),
           ('47', '31'), ('18.146', '16.77'),
           'krk-half-illustrated-longest.pgn'),
    Packet('krk-quarter', 'krk-quarter-board', 'krk-quarter-illustrated-',
           ('### Verification and scope',),
           ('33',), ('24.95', '25.03', '25.04', '24.26', '24.07'),
           'krk-quarter-illustrated-longest.pgn'),
    Packet('kqk-knight-follow', 'kqk-knight-follow', 'kqk-knight-follow-illustrated-',
           ('### Verification and scope',),
           ('33',), ('15.15',), 'kqk-knight-follow-illustrated-longest.pgn',
           hidden_counts=('192',)),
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


LONGEST_HEADING = '## The longest defence'


def split_longest(packet, name, content):
    """(ordinary text, longest-defence text) of one packet file.

    The longest-defence text is the companion's section under LONGEST_HEADING
    and the game it links. It shows the maximum and numbers every move up to
    it, so whole numbers are not audited there.
    """
    if not packet.longest:
        return content, ''
    if name == 'companion/games/' + packet.longest:
        return '', content
    if name != 'companion/companion.md':
        return content, ''
    ordinary, longest, inside = [], [], False
    for line in content.splitlines(keepends=True):
        if line.startswith('## '):
            inside = line.startswith(LONGEST_HEADING)
        (longest if inside else ordinary).append(line)
    return ''.join(ordinary), ''.join(longest)


def hidden_patterns(measured, packet, longest=False):
    """Text forms of the author's measured figures that must not reach the reviewer.

    With `longest`, those that must not appear in the longest-defence text:
    the start total, other hidden counts and the means.
    """
    starts, mean = measured['starts'], measured['mean']
    numbers = [f'{starts:,}', str(starts), *packet.hidden_counts]
    if not longest:
        numbers += [str(measured['maximum']), *packet.hide_numbers]
    decimals = [mean[:mean.index('.') + 3], *packet.hide_decimals]
    return ([re.compile(r'(?<![\d.,])' + re.escape(item) + r'(?![\d,])') for item in numbers]
            + [re.compile(r'(?<![\d.])' + re.escape(item)) for item in decimals])


# The companion builder's source line: `Production source commit: `<hash>`.
# Runtime source identity: `<identity>`.`
COMPANION_PROVENANCE = re.compile(
    r'(Production source commit: |Runtime source identity: )`[0-9a-f]+`')


def packet_files(packet, method_source, companion_source, images, games, prompt, measured):
    """Pure builder: every file the reviewer receives, by packet path.

    Without `prompt` the packet has no request file, and without `measured`
    no figure is hidden. The fourth stage of an instruction-first review uses
    both: its request is a separate file, and that reviewer has its own
    measurement and the author's program by then.
    """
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
    files = {} if prompt is None else {
        'prompt.md': prompt.replace('{{METHOD_NAME}}', method.name).replace('{{PIECE}}', method.piece).encode()}
    files.update({'method.md': text.encode(), 'companion/companion.md': companion.encode()})
    files.update({f'companion/images/{name}': data for name, data in images.items()})
    files.update({f'companion/games/{name}': data for name, data in games.items()})
    for name, data in files.items():
        if name.endswith('.svg'):
            continue
        content = data.decode('utf-8')
        # Provenance hashes are not measured move counts. Keep their bytes in
        # the packet, but do not mistake a hex substring (e.g. df37af) for 37.
        # This covers the two PGN headers and the two fields of the companion's
        # source line, nothing else: the same hex text in prose is still scanned.
        audit_content = content
        if name.endswith('.pgn'):
            audit_content = re.sub(r'(?m)^\[(?:Source|SourceCommit) "[0-9a-f]+"\]\r?$', '', content)
        elif name == 'companion/companion.md':
            audit_content = COMPANION_PROVENANCE.sub(r'\1``', content)
        ordinary, longest = split_longest(packet, name, audit_content)
        for part, in_longest in ((ordinary, False), (longest, True)) if measured else ():
            for pattern in hidden_patterns(measured, packet, in_longest):
                found = pattern.search(part)
                if found:
                    start = part.rfind('\n', 0, found.start()) + 1
                    end = part.find('\n', found.end())
                    text = part[start:end if end >= 0 else None].strip()[:120]
                    where = ' (longest defence)' if in_longest else ''
                    raise ValueError(f'measured figure {found.group()!r} remains in {name}{where}: {text!r}')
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
        raise ValueError(f'no high-level packet is defined for {key} yet')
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


def build(key, ref, date, graph):
    commit = git('rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    material = committed_material(key, commit)
    packet, images, games = material['packet'], material['images'], material['games']
    image_folder = material['image_folder']
    method = next(m for m in METHODS if m.key == key)
    blob = lambda name: git('show', f'{commit}:{name}')
    for name in ('tools/prepare_high_level_review.py', 'tools/high_level_review_compare.py',
                 'tools/make_instruction_litmus.py', 'docs/litmus/high-level.md'):
        if blob(name).replace(b'\r\n', b'\n') != (ROOT / name).read_bytes().replace(b'\r\n', b'\n'):
            raise ValueError(f'use the committed builder and prompt for this packet: {name}')
    with graph.open(encoding='utf-8') as stream:
        headers = [next(stream).rstrip('\n').split('\t') for _ in range(2)]
        starts, _ = author_tables(stream)
    identity = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in blob(name).replace(b'\r\n', b'\n'):
            identity = ((identity ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    if headers != [['source', f'{identity:016x}'], ['method', headers[1][1]]] or \
            headers[1][1].lower().removesuffix(' method') != method.name.lower():
        raise ValueError(f'the graph is not this method at this commit: {headers}')
    measured = figures(starts)
    if measured['maximum'] is None:
        raise ValueError('the graph does not mate from every start')
    sources = {**material['sources'], 'prompt': 'docs/litmus/high-level.md'}
    files = packet_files(packet, material['method'], material['companion'], images, games,
                         blob(sources['prompt']).decode('utf-8'), measured)
    manifest = {
        'schema_version': 1, 'kind': 'high-level review packet', 'date': date, 'method': method.name,
        'purpose': 'Complete written material without program or measured figures; no AI run performed.',
        'source_commit': commit,
        'sources_sha256_lf': {name: sha256(blob(path).replace(b'\r\n', b'\n')) for name, path in sources.items()},
        'source_paths': sources, 'image_folder': image_folder, 'games': sorted(games),
        'removed_sections': list(packet.removed_sections),
        'removed_passages': [],  # Schema v1 also records any cuts within a section.
        'graph_headers': headers,
        'hidden_figures_checked': [pattern.pattern for pattern in hidden_patterns(measured, packet)],
        'longest_defence_in_packet': packet.longest or None,
        'hidden_figures_checked_in_longest_defence':
            [pattern.pattern for pattern in hidden_patterns(measured, packet, True)] if packet.longest else [],
        'packet_sha256': {name: sha256(data) for name, data in sorted(files.items())},
        'packet_zip_sha256': sha256(archive_bytes(files)),
        'builder_sha256_lf': {name: sha256(blob(name).replace(b'\r\n', b'\n')) for name in
                              ('tools/prepare_high_level_review.py', 'tools/high_level_review_compare.py')},
    }
    return files, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method', choices=[p.key for p in PACKETS], required=True)
    parser.add_argument('--ref', default='HEAD')
    parser.add_argument('--date', required=True, help='Coordinator date YYYY-MM-DD')
    parser.add_argument('--graph', type=Path, required=True,
                        help="The author's exported graph; used only to check that its figures are hidden")
    parser.add_argument('--output', type=Path, required=True, help='New coordinator directory')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Refusing to overwrite an existing packet.')
    try:
        files, manifest = build(args.method, args.ref, args.date, args.graph)
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'{exc}\n')
    for name, data in files.items():
        path = args.output / 'packet' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (args.output / 'packet.zip').write_bytes(archive_bytes(files))
    (args.output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(f'Prepared {args.method}: {len(files)} packet files in {args.output / "packet"}')
    print('Give the reviewer only the packet folder. manifest.json is for the coordinator.')


if __name__ == '__main__':
    main()
