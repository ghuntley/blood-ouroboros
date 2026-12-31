"""Check source limits in both real routes before invoking the guests."""
import blocks
from blocks import construct,order,wrap,D
from pathlib import Path
from teamjsay import width
def check(full):
    roster,seed=construct(full)
    size=len(seed.split(b'r#"',1)[1].split(b'"#',1)[0])
    caps={}
    for _,group in order(full):
        *layers,anchor=group.split()
        src=(Path(blocks.__file__).parent/'anchors'/(anchor+'.in')).read_text()
        for stage in layers[::-1]:
            src=wrap[stage](src)
            if stage in ('morrow','velin','rego','bbounce'):
                unit=width if stage=='bbounce' else 1
                fixed=len(src.replace(D,'').encode())
                assert fixed%unit==0 and src.count(D)==1
                # BitBounce must have one address left for the zero terminator.
                limit=(1<<width)-1 if stage=='bbounce' else 4194304
                caps[stage]=limit-fixed//unit
    if len(caps)!=4:raise ValueError(caps)
    for name,cap in sorted(caps.items()):
        print(len(roster),name,size,cap,cap-size,cap-1019103)
        if size>cap:raise ValueError((name,size,cap))
    return min(caps.values())
if __name__=='__main__':
    print('stages id table_bytes max_table_bytes remaining_bytes margin_at_stress_size')
    for mode in (True,False):check(mode)
