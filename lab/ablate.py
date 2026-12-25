"""Prepare a first-pass-only control in a disposable staged export, never in the app."""
from pathlib import Path
import sys
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1]


def control(source):
    anchor = b'def questions(text, claim):\n'
    if source.count(anchor) != 1:
        raise ValueError('Expected one routing function')
    # This generator feeds both request routing and delivery verification.
    return source.replace(anchor, anchor + b'    return  # Experimental control: no specialist calls\n')


if __name__ == '__main__':
    import re
    name = sys.argv[1]
    if not re.fullmatch('[a-z0-9_-]+', name):
        raise ValueError('Expected a stage name')
    staged = ROOT / '.local' / ('stage-' + name) / 'skill' / 'workshop.py'
    original = ROOT / 'skill' / 'workshop.py'
    content=staged.read_bytes()
    known=('0121148b4e3203a93d8051ebd06111680e374b07e9280fbebb301ddeb234ce55',
           'b97904d1370be15771adeefd9af4f102543849c24fa6fa07d0608a88f90c4326')
    if staged.samefile(original) or sha256(content).hexdigest() not in known:
        raise ValueError('Use a fresh staged product snapshot')
    staged.write_bytes(control(content))
