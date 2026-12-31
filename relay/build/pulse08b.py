from pulse08a import frame
def wheddo(s):
    out=[]
    for line in s.split('\n'):
        if out:out.append('@10')
        out.append(',@34,'.join('"'+v+'"' for v in line.split('"')))
    return frame(s,'[] P:'+','.join(out)+'\n[] ~\n')
wrap={'wheddo':wheddo}
labels={'wheddo':['Wheddo','Original line-ID and expression interpreter / CPython WASI']}
negative={'wheddo':('[] J:[no]','unknown ID')}
def register(reg):
    reg('wheddo','python',['-B','/tools/pulse08b/main.py'],[
        ('[a] +6\n[b] +[a]*7\n[] P:[b]','42'),
        ('[a] +0\n[loop] P:[a]\n[a] +[a]+1\n[] ([a];3)?:[loop]\n[] ~','012'),
        ('[] J:[ok]\n[] P:1\n[ok] P:"ABC",@33','ABC!'),
        (wheddo('hi "abc"\n'),'hi "abc"\n')
    ],'esolangs.org/w/index.php?title=Wheddo&oldid=196287')
