"""Prepare a first-pass-only control in a disposable staged export, never in the app."""
from pathlib import Path
import sys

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
    if staged.samefile(original) or staged.read_bytes() != original.read_bytes():
        raise ValueError('Use a fresh staged product snapshot')
    staged.write_bytes(control(original.read_bytes()))
