"""Reject obvious duplicates and inadequate examples before expensive runs."""
from test import G,R
from blocks import construct

def assets(root=R):
    for key,entry in G.items():
        required=[root/'guests'/(entry['vm']+'.wasm')]
        required.extend(root/a[1:] for a in entry['args'] if a.startswith('/tools/'))
        for path in required:
            if path.is_dir() and path.is_relative_to(root/"tools") and any(path.iterdir()): continue
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(('missing guest asset',key,str(path)))
def validate():
    assets()
    dispatch={}
    for key, entry in G.items():
        tests=entry['tests']
        if len({t[0] for t in tests})<2 or len({t[1] for t in tests})<2:
            raise ValueError(('two different programs and outputs required',key))
        if not entry['ref'].strip():
            raise ValueError(('no reference',key))
        driver=('drivers/cc.sh',key) if key in ('c','cpp') else (entry['vm'],*entry['args'])
        if driver in dispatch:
            raise ValueError(('identical dispatch',dispatch[driver],key))
        dispatch[driver]=key
    full,_=construct(True)
    core,_=construct(False)
    if len(set(full))!=len(full) or set(full)!=set(G):
        raise ValueError('duplicate or missing stage')
    if [k for k in full if k in set(core)]!=core:
        raise ValueError('core order differs')
    print('PASS distinct programs, outputs, dispatch and roster order',len(full),len(core))

if __name__=='__main__':validate()
