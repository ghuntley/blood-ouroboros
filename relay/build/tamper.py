"""Mutate only the first handoff. The original launcher remains hash checked."""
from pathlib import Path
import tempfile,subprocess
root=Path(__file__).resolve().parents[1]
for name in ('run','core'):
    runner=(root/(name+'.sh')).read_text()
    assert runner.count('    check next ')==1
    for op in ('printf x >>next','printf x >next',': >next'):
        mutant=runner.replace('    check next ', '    '+op+'\n    check next ')
        with tempfile.NamedTemporaryFile(dir=root,mode='w') as f:
            f.write(mutant)
            f.flush()
            r=subprocess.run(['/bin/sh',f.name,'1'],capture_output=True,timeout=60)
            if not (r.returncode!=0 and b'Mismatch after 001-blood' in r.stderr and not r.stdout):
                raise RuntimeError((r.returncode,r.stderr[-200:]))
            print('Rejected',name,op)
