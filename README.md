# kitprint

Structural fingerprints for the scripts of phishing kits.

Two copies of a phishing kit are rarely byte-identical. The operator changes a wallet address, a variable name or
a line of padding, and a packer renames everything on every build. A file hash then sees two unrelated files.
Their structure survives. `kitprint` gives two scripts the same fingerprint when they are the same code with
different names and values.

```
$ python3 kitprint.py compare examples/site-a.js examples/site-b.js
examples/site-a.js: 509489003f532c1dc3ae (192 tokens)
examples/site-b.js: 509489003f532c1dc3ae (192 tokens)
similarity: 1.00
Result: the same structure (same code, different names or values).
```

`site-a.js` and `site-b.js` share no variable name, no address and no line count. Their SHA-256 hashes differ.

## How it works

Every free identifier becomes `I`, every string `S`, every number `N`. Comments and spacing are dropped. Keywords,
punctuation and the names of well-known browser and wallet APIs (`fetch`, `ethereum`, `eth_sendTransaction`,
`innerHTML`, …) are kept, because they say what the script does. The fingerprint is a hash of what is left.

```
var receiver = "0x1111…";  async function claimRewards() { const accounts = await ethereum.request(…
var I = S ; async function I ( ) { const I = await ethereum . I ( …
```

## Use

No installation and no dependencies: one file, Python 3.8 or newer (tested on 3.10 and 3.13).

```
python3 kitprint.py hash page.html app.js       # fingerprints; inline scripts are read out of HTML
python3 kitprint.py compare a.js b.js           # same structure? and a similarity from 0 to 1
python3 kitprint.py cluster ./captures          # group every script under a folder by fingerprint
```

Add `--json` to `hash` and `cluster` for machine-readable output. `compare` exits with 0 when the structure is the
same and 1 when it is not.

From Python:

```python
import kitprint
fp, tokens = kitprint.fingerprint(source)       # (None, n) when the script is too small to be distinctive
score = kitprint.similarity(source_a, source_b) # 0.0 to 1.0
```

## What a match means, and what it does not

A shared fingerprint shows that two scripts are the same code. It does not show who runs the sites. Kits are sold,
leaked and copied, so the same code on two sites can belong to different people.

Three rules we apply before we call two websites linked, and recommend to anyone using this:

1. **Throw away what legitimate sites also serve.** A fingerprint that also appears on trustworthy sites is a
   library or a site builder's code. It links nobody.
2. **Ignore small scripts.** Below about 120 tokens the structure is too common to mean anything, so `kitprint`
   returns no fingerprint for them.
3. **Do not compare pages that are not the site's own page:** parked or for-sale pages, block pages, and pages
   captured after the site sent the visitor somewhere else.

## Limits

- It compares structure, so a kit rewritten by hand, or obfuscated into a different control flow, gets a different
  fingerprint. `similarity` helps with near matches.
- It reads JavaScript as text with a tokenizer, not a full parser. Regular-expression literals and unusual syntax
  can tokenize imperfectly; the result is still stable for the same input.
- It does not execute, fetch or deobfuscate anything.

## Tests

```
python3 -m unittest discover -s tests
```

## Where it comes from

[TrustSniffer](https://trustsniffer.com) uses this method to group scam websites built from the same toolkit. The
groups are published, with their evidence, at [trustsniffer.com/scam-networks](https://trustsniffer.com/scam-networks).

Related: [open dataset of USDT and USDC freezes](https://github.com/trustsniffer/trustsniffer-security-research).

MIT licence. Issues and pull requests are welcome.
