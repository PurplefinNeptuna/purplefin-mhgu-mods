#!/usr/bin/env python3
"""Keep source files short ("Source file size" in docs/DEVELOPMENT.md).

Usage: code_rules.py [--staged] [--repo DIR] [FILE...]
  --staged    check the staged copy of each file (the pre-commit hook)
  --repo DIR  the git repo FILE paths are relative to: a mod's own submodule (default: the workspace)
  no FILE     check every tracked source file
A file over LIMIT lines is refused unless a scripts/code_size_limits.json lists it: the workspace's,
or for a file under mods/NAME/ that mod's own, keyed from the mod's folder. A listed file may not grow
past its entry, and when it shrinks the entry must come down with it, so the list only falls.
Every line the commit adds or changes must also pass `line_rules`, so a file cannot meet its limit
by packing code onto fewer lines. Tests stay out of source files: an added or changed
`#[cfg(test)]` line is refused outside a `tests/` folder (AGENTS.md, "Tests outside source").

  --whole-mod (with --repo, the mod pre-commit hook) once a mod is on a version newer than its entry in
              scripts/line_rule_baseline.json, or is a new mod with no entry, every line of every tracked
              source file must pass `line_rules`. The commit that starts a version is exempt.
  --all-lines list every line of every tracked source file that fails `line_rules`, without deciding
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import line_rules

LIMIT = 600
SOURCE = re.compile(r'\.(rs|c|cc|cpp|h|hpp|py|S|s|sh|js|ts|lua)$')
# Generated or third-party: mdBook output, rendered test assets, vendored and tool trees.
SKIP = re.compile(r'(^|/)(vendor|third_party)/|^tools/|/book/html/|/tests/oracle/assets/')
ROOT = Path(__file__).resolve().parent.parent
LIMITS = ROOT / 'scripts/code_size_limits.json'
# Each mod's version when the line rule began to cover whole mods; only later versions must pass on every line.
BASELINE = ROOT / 'scripts/line_rule_baseline.json'


def problems(lines, limits):
    for path, count in sorted(lines.items()):
        ceiling = limits.get(path)
        if ceiling is None:
            if count >= LIMIT:
                yield f'{path}: {count} lines (limit {LIMIT}); split it by topic before adding more'
        elif count > ceiling:
            yield f'{path}: {count} lines, over its ceiling of {ceiling}; split it rather than grow it'
        elif count < ceiling:
            fix = 'remove its entry' if count < LIMIT else f'set its entry to {count}'
            yield f'{path}: shrank to {count} lines; {fix} in its scripts/code_size_limits.json'


INLINE_TEST = re.compile(r'^\s*#\[cfg\(test\)\]')


def inline_tests(path, text, changed):
    """An added or changed line that opens an inline Rust test block, in a file outside a tests/ folder."""
    if not path.endswith('.rs') or '/tests/' in '/' + path:
        return
    for number, line in enumerate(text.splitlines(), 1):
        if number in changed and INLINE_TEST.match(line):
            yield f'{path}:{number}: tests go in the crate\'s tests/ folder, not in a #[cfg(test)] block'


def version_number(version):
    return int(re.match(r'r(\d+)', version)[1])


def whole_mod_applies(staged, head, baseline):
    """Whether every line of the mod must pass. `staged` and `head` are its DISTRIBUTION.json records,
    `head` None before the mod's first commit. The commit that starts a version (a new mod, or a new rN)
    is exempt, so the commit after it is the one that brings the whole mod to the rule."""
    if head is None or head['version'] != staged['version']:
        return False
    since = baseline.get(staged['mod'])
    return since is None or version_number(staged['version']) > version_number(since)


def all_lines(repo, staged):
    """line_rules problems on every line of every tracked source file in `repo`, paths relative to it."""
    out = subprocess.run(['git', 'ls-files'], cwd=repo, capture_output=True, text=True, check=True).stdout
    for path in out.splitlines():
        # SKIP expects a folder before book/html/, as in a workspace path.
        if not SOURCE.search(path) or SKIP.search('/' + path):
            continue
        if not staged and not (repo / path).exists():
            continue
        text = content(repo, path, staged).decode('utf-8', 'replace')
        yield from line_rules.problems(path, text, set(range(1, text.count('\n') + 2)))


def record(repo, revision):
    """DISTRIBUTION.json at `revision` (':' is the index), or None when that revision has none."""
    shown = subprocess.run(['git', 'show', f'{revision}DISTRIBUTION.json'], cwd=repo, capture_output=True, text=True)
    return json.loads(shown.stdout) if shown.returncode == 0 else None


def whole_mod(repo):
    """The --whole-mod check, on the staged copy of the mod repo `repo`. Returns the exit code."""
    staged = record(repo, ':')
    if staged is None or not whole_mod_applies(staged, record(repo, 'HEAD:'), json.loads(BASELINE.read_text())):
        return 0
    found = list(all_lines(repo, True))
    for p in found:
        print(p, file=sys.stderr)
    if found:
        print(f'Line rule: {staged["mod"]} {staged["version"]} is newer than its scripts/line_rule_baseline.json '
              f'entry, so every line of its source must pass, not only the lines this commit changes.',
              file=sys.stderr)
    return 1 if found else 0


def self_check():
    baseline = {'a': 'r5'}
    assert not whole_mod_applies({'mod': 'a', 'version': 'r5'}, {'mod': 'a', 'version': 'r5'}, baseline)
    assert whole_mod_applies({'mod': 'a', 'version': 'r6'}, {'mod': 'a', 'version': 'r6'}, baseline)
    assert not whole_mod_applies({'mod': 'a', 'version': 'r6'}, {'mod': 'a', 'version': 'r5'}, baseline)
    assert whole_mod_applies({'mod': 'new', 'version': 'r2'}, {'mod': 'new', 'version': 'r2'}, baseline)
    assert not whole_mod_applies({'mod': 'new', 'version': 'r1'}, None, baseline)
    assert list(inline_tests('mods/x/core/src/a.rs', 'fn a() {}\n#[cfg(test)]\nmod tests {}', {2}))
    assert not list(inline_tests('mods/x/core/src/a.rs', '#[cfg(test)]', set()))
    assert not list(inline_tests('mods/x/core/tests/a.rs', '#[cfg(test)]', {1}))
    assert not list(inline_tests('mods/x/tests/hooks-harness/src/lib.rs', '#[cfg(test)]', {1}))
    limits = {'a.rs': 700}
    assert not list(problems({'a.rs': 700, 'b.rs': 599}, limits))
    assert len(list(problems({'a.rs': 701, 'b.rs': 600}, limits))) == 2
    assert 'remove its entry' in next(problems({'a.rs': 500}, limits))
    assert SKIP.search('mods/x/vendor/y.rs') and SKIP.search('mods/p/book/html/book.js') and not SKIP.search('mods/x/src/a.rs')


def load_limits():
    """Every ceiling keyed by workspace path: the workspace's own and each checked-out mod's."""
    limits = json.loads(LIMITS.read_text())
    for own in ROOT.glob('mods/*/scripts/code_size_limits.json'):
        prefix = own.parent.parent.relative_to(ROOT).as_posix() + '/'
        limits.update({prefix + p: n for p, n in json.loads(own.read_text()).items()})
    return limits


def tracked(repo, paths):
    """{workspace path: path in repo} for each tracked source file."""
    out = subprocess.run(['git', 'ls-files', '--', *paths], cwd=repo, capture_output=True, text=True, check=True).stdout
    prefix = '' if repo == ROOT else repo.relative_to(ROOT).as_posix() + '/'
    return {prefix + p: p for p in out.splitlines() if SOURCE.search(prefix + p) and not SKIP.search(prefix + p)}


def content(repo, path, staged):
    if staged:
        return subprocess.run(['git', 'show', f':{path}'], cwd=repo, capture_output=True, check=True).stdout
    return (repo / path).read_bytes()


def count(repo, path, staged):
    data = content(repo, path, staged)
    return data.count(b'\n') + (0 if data.endswith(b'\n') or not data else 1)


def dense(repo, files, staged):
    """line_rules problems on the lines each file's commit (or working tree) adds or changes."""
    for path, inside in files.items():
        if not staged and not (repo / inside).exists():
            continue
        text = content(repo, inside, staged).decode('utf-8', 'replace')
        changed = line_rules.changed_lines(repo, inside, staged)
        yield from line_rules.problems(path, text, changed)
        yield from inline_tests(path, text, changed)


if __name__ == '__main__':
    self_check()
    line_rules.self_check()
    args = sys.argv[1:]
    staged = '--staged' in args
    repo = ROOT
    if '--repo' in args:
        at = args.index('--repo')
        repo = Path(args[at + 1]).resolve()
        del args[at:at + 2]
    if '--whole-mod' in args:
        sys.exit(whole_mod(repo))
    if '--all-lines' in args:
        listed = list(all_lines(repo, False))
        print('\n'.join(listed))
        sys.exit(1 if listed else 0)
    files = tracked(repo, [a for a in args if a != '--staged'])
    if staged and not files:
        sys.exit(0)
    limits = load_limits()
    # A listed file that was deleted or moved leaves its entry behind.
    gone = [p for p in limits if not (ROOT / p).exists()]
    found = [f'{p}: no longer exists; remove its entry' for p in gone]
    # A tracked file deleted in the working tree has nothing to count.
    found += list(problems({p: count(repo, r, staged) for p, r in files.items() if staged or (repo / r).exists()}, limits))
    lines = list(dense(repo, files, staged))
    for p in found + lines:
        print(p, file=sys.stderr)
    if found:
        print(f'Code rule: source files stay under {LIMIT} lines, one topic per file.', file=sys.stderr)
    if lines:
        rule = f'one statement per line, at most {line_rules.WIDTH} characters, tests outside source files'
        print(f'Line rule: {rule}, on every line you add or change.', file=sys.stderr)
    found += lines
    sys.exit(1 if found else 0)
