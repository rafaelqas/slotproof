"""Run only on the evaluator's side. No imports from the product."""
import json
import sys
from hashlib import sha256
from pathlib import Path

if __name__=='__main__':
    folder=Path(sys.argv[1])
    text=(folder/'input.txt').read_text(encoding='utf-8-sig').encode()
    hashes={'input.txt':sha256(text).hexdigest()}
    for name in ('key.json','calendar.json'):
        raw=(folder/name).read_bytes()
        json.loads(raw.decode('utf8'))
        hashes[name]=sha256(raw).hexdigest()
    lock=folder/'lock.json'
    with lock.open('x',encoding='utf8',newline='\n') as f:
        json.dump({'sha256':hashes},f,indent=2)
        f.write('\n')
    print('Share only input.txt and this commitment before prediction:',sha256(lock.read_bytes()).hexdigest())
