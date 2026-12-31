"""Inspect filled source sizes and compression potential without executing guests."""
import csv, json, lzma, zlib
from slotcodec import decode
from blocks import construct, order, wrap, D
from pathlib import Path
root=Path(__file__).resolve().parents[1]

def capacity(full):
    names, seed=construct(full)
    data=seed.decode().split('r#"')[1].split('"#')[0]
    slots=data.split('X')
    summary={'candidate_count':len(names),'seed_bytes':len(seed),'table_bytes':len(data),'groups':[]}
    sizes={}
    for i,(_,group) in enumerate(order(full)):
        *wr,a=group.split()
        text=(root/'build/anchors'/(a+'.in')).read_text()
        costs=[]
        for k in reversed(wr):
            new=wrap[k](text)
            costs.append([k,len(new.encode())-len(text.encode())])
            if k in ('morrow','rego','velin'):
                overhead=len(new.encode())-len(D)
                sizes[k]={'wrapper_bytes':overhead,'max_table_bytes':4194304-overhead,
                          'source_bytes':overhead+len(data),'remaining_bytes':4194304-overhead-len(data)}
            text=new
        pair=slots[2*i:2*i+2]
        assert text.split(D)==[decode(i,t).decode() for t in pair]
        summary['groups'].append({'anchor':a,'table_bytes':sum(map(len,pair)),'wrapper_growth_bytes':costs})
    assert sum(x['table_bytes'] for x in summary['groups'])+len(slots)-1==len(data)
    summary['observed_limits']=sizes
    summary['compression_experiment']={'zlib9_encoded_as_hex':2*len(zlib.compress(data.encode(),9)),
      'xz6_encoded_as_hex':2*len(lzma.compress(data.encode(),preset=6))}
    return summary

if __name__=='__main__':
    print(json.dumps({'full':capacity(True),'core':capacity(False)},indent=2))
