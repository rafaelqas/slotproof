"""Build or test a standalone review bundle. No remotes or network required."""
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
import argparse


def git(*args, cwd=None):
    return check_output(['git', *args], cwd=cwd, text=True).strip()


def check(bundle):
    bundle=Path(bundle).resolve()
    heads={ref:oid for oid,ref in (line.split() for line in git('bundle','list-heads',bundle).splitlines())}
    if not heads.get('HEAD') or heads['HEAD']!=heads.get('refs/heads/advanced-harness'):
        raise ValueError('Missing or incorrect default HEAD')
    with TemporaryDirectory() as d:
        # No -b, manual checkout or access to the source repository.
        git('clone','--quiet',bundle,d)
        def local(*args):
            return git(*args,cwd=d)
        if local('rev-parse','HEAD')!=heads['HEAD'] or not (Path(d)/'index.html').is_file():
            raise ValueError('Default checkout failed')
        for ref,expected in [('origin/main','b3433f09715d88868f8567b34462df23f4c56a00'),
                             ('origin/harness-engineering','8d59d6a2fd03989bf0f0e2e951215e7a9194a0dd'),
                             ('slotproof-v2.1-candidate^{}','8d59d6a2fd03989bf0f0e2e951215e7a9194a0dd'),
                             ('slotproof-v1-approved^{}','b3433f09715d88868f8567b34462df23f4c56a00'),
                             ('slotproof-v2-measured^{}','70c8df3f8127f779370607dd6cf04cc941d57c21')]:
            if local('rev-parse',ref)!=expected:
                raise ValueError('Broken history '+ref)
        local('fsck','--full')
        if local('status','--porcelain'):
            raise ValueError('Dirty default checkout')
    print('PASS default clone, integrity and historical refs',heads['HEAD'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('bundle',type=Path)
    parser.add_argument('--create',action='store_true')
    args=parser.parse_args()
    if args.create:
        if args.bundle.exists() or args.bundle.suffix!='.bundle':
            raise ValueError('Choose a new .bundle path')
        if git('branch','--show-current')!='advanced-harness' or git('status','--porcelain'):
            raise ValueError('Start from the clean release branch')
        git('bundle','create',args.bundle,'HEAD','advanced-harness','harness-engineering','main',
            'slotproof-v1-approved','slotproof-v2-measured','slotproof-v2.1-candidate')
        git('bundle','verify',args.bundle)
    check(args.bundle)
