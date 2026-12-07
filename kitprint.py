#!/usr/bin/env python3
"""kitprint: structural fingerprints for the scripts of phishing kits.

Two copies of a phishing kit are rarely byte-identical. The operator changes a wallet address, a variable name or a
line of padding, and a packer renames everything on every build, so a file hash (SHA-256) sees unrelated files.
Their STRUCTURE survives. kitprint replaces every free identifier with I, every string with S and every number with
N, keeps keywords, well-known browser and wallet API names and punctuation, and hashes the resulting token stream.
Two scripts with the same fingerprint are the same code with different names and values.

    kitprint hash page.html app.js          fingerprints of files (inline scripts are read out of HTML)
    kitprint compare a.js b.js              same structure? and how similar (0 to 1)
    kitprint cluster ./captures             group every script under a folder by fingerprint

Pure text processing: nothing is executed and nothing is fetched. Standard library only. MIT licence.
From TrustSniffer (https://trustsniffer.com), where it links scam websites built from the same toolkit.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser

__version__ = '1.0.0'

TOKEN = re.compile(r'''
    (?P<cm>/\*.*?\*/|//[^\n]*)
  | (?P<str>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)
  | (?P<num>0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
  | (?P<id>[A-Za-z_$][A-Za-z0-9_$]*)
  | (?P<ws>\s+)
  | (?P<op>.)
''', re.S | re.X)

# Kept as written: the language's own words, and the API names that say what a script DOES.
KEEP = frozenset('''break case catch class const continue debugger default delete do else export extends finally for function if
import in instanceof let new return super switch this throw try typeof var void while with yield async await of null true false
undefined document window location fetch XMLHttpRequest navigator localStorage sessionStorage JSON Math Object Array String Number
Promise setTimeout setInterval addEventListener querySelector querySelectorAll getElementById createElement appendChild
ethereum solana tronWeb web3 ethers eth_requestAccounts eth_sendTransaction personal_sign signTransaction approve transfer
transferFrom permit connect atob btoa eval Function innerHTML cookie postMessage WebSocket'''.split())

MIN_TOKENS = 120          # below this a script is too small to tell one kit from another
MAX_CHARS = 400_000       # a larger script is fingerprinted on its first part: bounded work on a hostile file


def tokens(source):
    """The structural token stream of a script."""
    out = []
    for m in TOKEN.finditer(str(source or '')[:MAX_CHARS]):
        kind = m.lastgroup
        if kind in ('cm', 'ws'):
            continue
        if kind == 'str':
            out.append('S')
        elif kind == 'num':
            out.append('N')
        elif kind == 'id':
            out.append(m.group() if m.group() in KEEP else 'I')
        else:
            out.append(m.group())
    return out


def fingerprint(source, min_tokens=MIN_TOKENS):
    """(fingerprint, token count). The fingerprint is None when the script is too small to be distinctive."""
    t = tokens(source)
    if len(t) < min_tokens:
        return None, len(t)
    return hashlib.sha1(' '.join(t).encode()).hexdigest()[:20], len(t)


def similarity(a, b, k=5):
    """How alike two scripts are in structure, 0 to 1: shared share of their k-token sequences (Jaccard)."""
    ta, tb = tokens(a), tokens(b)
    sa = {' '.join(ta[i:i + k]) for i in range(max(0, len(ta) - k + 1))}
    sb = {' '.join(tb[i:i + k]) for i in range(max(0, len(tb) - k + 1))}
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


class _Inline(HTMLParser):
    DATA = re.compile(r'json|template|importmap', re.I)

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.on = False
        self.buf = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            a = dict(attrs)
            self.on = not (a.get('src') or self.DATA.search(a.get('type') or ''))
            self.buf = []

    def handle_endtag(self, tag):
        if tag == 'script':
            if self.on and self.buf:
                self.scripts.append(''.join(self.buf))
            self.on = False

    def handle_data(self, data):
        if self.on:
            self.buf.append(data)


def inline_scripts(html):
    """The inline scripts of an HTML page (data blocks such as JSON-LD are not scripts)."""
    p = _Inline()
    try:
        p.feed(html)
        p.close()
    except Exception:
        pass
    return p.scripts


def scripts_of(path):
    """[(label, source)] for a file: itself when it is a script, its inline scripts when it is a page."""
    with open(path, encoding='utf-8', errors='ignore') as f:
        text = f.read()
    if path.lower().endswith(('.html', '.htm')) or re.search(r'<\s*(html|script|body)\b', text[:4000], re.I):
        return [(f'{path}#inline{i + 1}', s) for i, s in enumerate(inline_scripts(text))]
    return [(path, text)]


def _walk(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _dirs, files in os.walk(p):
                for name in sorted(files):
                    if name.lower().endswith(('.js', '.mjs', '.html', '.htm')):
                        yield os.path.join(root, name)
        else:
            yield p


def main(argv=None):
    ap = argparse.ArgumentParser(prog='kitprint', description='Structural fingerprints for phishing-kit scripts.')
    ap.add_argument('--version', action='version', version=__version__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    h = sub.add_parser('hash', help='fingerprint files (inline scripts are read out of HTML)')
    h.add_argument('paths', nargs='+')
    h.add_argument('--json', action='store_true')
    c = sub.add_parser('compare', help='compare two scripts')
    c.add_argument('a')
    c.add_argument('b')
    g = sub.add_parser('cluster', help='group every script under the given folders by fingerprint')
    g.add_argument('paths', nargs='+')
    g.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)

    if a.cmd == 'hash':
        rows = []
        for path in _walk(a.paths):
            for label, src in scripts_of(path):
                fp, n = fingerprint(src)
                rows.append({'file': label, 'fingerprint': fp, 'tokens': n, 'sha256': hashlib.sha256(src.encode('utf-8', 'ignore')).hexdigest()})
        if a.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['fingerprint'] or 'too-small'.ljust(20)}  {r['tokens']:>7}  {r['file']}")
        return 0

    if a.cmd == 'compare':
        sa = '\n'.join(s for _l, s in scripts_of(a.a))
        sb = '\n'.join(s for _l, s in scripts_of(a.b))
        fa, na = fingerprint(sa)
        fb, nb = fingerprint(sb)
        sim = similarity(sa, sb)
        same = fa is not None and fa == fb
        print(f'{a.a}: {fa or "too small"} ({na} tokens)')
        print(f'{a.b}: {fb or "too small"} ({nb} tokens)')
        print(f'similarity: {sim:.2f}')
        print('Result: the same structure (same code, different names or values).' if same
              else 'Result: closely related structure.' if sim >= 0.8 else 'Result: different structure.')
        return 0 if same else 1

    groups = {}
    for path in _walk(a.paths):
        for label, src in scripts_of(path):
            fp, n = fingerprint(src)
            if fp:
                groups.setdefault(fp, []).append(label)
    shared = sorted(((fp, files) for fp, files in groups.items() if len(files) > 1), key=lambda x: -len(x[1]))
    if a.json:
        print(json.dumps([{'fingerprint': fp, 'files': files} for fp, files in shared], indent=2))
    else:
        if not shared:
            print('No two scripts share a structure.')
        for fp, files in shared:
            print(f'{fp}  ({len(files)} scripts)')
            for f in files:
                print(f'    {f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
