"""External snapshot selector for SlotProof 2.1. Run from a trusted Git clone of the v3 delivery."""
from pathlib import Path
from hashlib import sha256
import subprocess, sys

ROOT = Path.cwd().resolve()
V21 = '8d59d6a2fd03989bf0f0e2e951215e7a9194a0dd'
RELEASE = 'b26264c659667d290946ddbcd7650d2d391d112c'
BULLETIN = '675aad5f394fe6b90220af6ca060e8ae3c75e17e6d61ff51bfd9d2af0e6a3768'

def git(*args):
    return subprocess.check_output(['git','--no-replace-objects',*args], cwd=ROOT)

def require(test, message):
    if not test:
        raise ValueError(message)

require(__debug__ and git('rev-parse','HEAD').decode().strip()==RELEASE, 'Use the pinned release clone')
for module in ('blind.py','measure.py','check.py','assessment.py','calendar.mjs','readback.py'):
    name='lab/'+module
    require((ROOT/name).read_bytes()==git('show',RELEASE+':'+name),'Changed tool '+name)
sys.path.insert(0,str(ROOT/'lab'))
import blind

def historical(stage):
    expected={name:sha256(git('show',V21+':'+name)).hexdigest() for name in blind.FILES}
    # The evaluator runs from the delivery root. Compare to historical Git blobs there.
    # The operator runs from a separate stage. Also verify disk bytes before and after.
    if stage.resolve()!=ROOT:
        require(blind.hashes(stage,blind.FILES)==expected,'Wrong staged 2.1 files')
    return dict(revision=V21,files=expected)

def verify(base,digest):
    require(blind.hashes(base,['prediction-lock.json'])['prediction-lock.json']==digest,'Lock digest')
    lock=blind.read(base/'prediction-lock.json')
    require(lock['snapshot']==historical(ROOT),'Wrong historical revision or file hashes')
    require(lock['outputs']==blind.hashes(base,blind.OUTPUTS),'Changed prediction files')
    require(lock['outputs']['source.txt']==BULLETIN,'Different bulletin')
    blind.check(base)

def main():
    # Process-local change to snapshot selection only. No changes to the product or Git checkout.
    blind.verify_snapshot=historical
    cmd,*args=sys.argv[1:]
    if cmd=='run':
        stage,bulletin,dest=map(Path,args)
        require(sha256(bulletin.read_bytes()).hexdigest()==BULLETIN,'Wrong input')
        blind.run(stage,bulletin,dest)
    elif cmd=='verify':
        base,digest=args
        verify(Path(base),digest)
    elif cmd=='grade':
        base,bank,digest,key_digest=args
        verify(Path(base),digest)
        blind.grade(Path(base),Path(bank),digest,key_digest)
    else:
        raise ValueError('Expected run, verify or grade')

if __name__=='__main__':
    main()
