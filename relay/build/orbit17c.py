def dcscript(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return ':sysprtn "'+s[:-1]+'"\n'
wrap={'dcscript':dcscript}
labels={'dcscript':['DcScript','Daaloul Chiheb / CPython WASI']}
def register(reg):
    reg('dcscript','python',['-B','/tools/orbit17c/main.py'],[
        (':int fact\n:int n\n:defi n 5\n:defi fact 1\n:loop:\n:mult fact n\n:addi n -1\n:ifmin 1 n\n:call loop\n:ifend\n:dspvar int fact\n:quit','120'),
        (':int a\n:defi a 6\n:ifeql a 7\n:sysprtn "wrong"\n:ifend\n:sysprt "a="\n:dspvar int a\n:quit','a=6'),
        (dcscript('Hello the World !\n'),'Hello the World !\n')
    ],'esolangs.org/w/index.php?title=DcScript&oldid=113602')

import json
import teamluaae
class FromCubes(str):
    pass
def target(s):
    encoded=dcscript(s)
    if not isinstance(s,teamluaae.Encoded):return encoded
    value=FromCubes(encoded)
    value.cubes=s
    return value
def quill(s):
    if not isinstance(s,FromCubes):return teamluaae.quill(s)
    program=teamluaae.quill(s.cubes)
    old='__lua.print(result)'
    assert program.count(old)==1
    prefix='Output:Write('+json.dumps(':sysprtn "')+')'
    suffix='Output:Write('+json.dumps('"\n')+')'
    return program.replace(old,prefix+' __lua.io.write(result) '+suffix)
wrap={'dcscript':target,'quillbrian':quill}
