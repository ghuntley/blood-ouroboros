def quudo(s):
    import re
    parts=re.findall(rb'[^"{}\x00-\x1f\x7f-\xff]+|.',s.encode(),re.S)
    slots={};program=[]
    for p in parts:
        char=len(p)==1 and (p[0]<32 or p[0]>126 or p in (b'"',b'{',b'}'))
        key=str(p[0]) if char else '"'+p.decode()+'"'
        if key not in slots:slots[key]=len(slots)
        program.append('call('+('17' if char else '1')+')\nmovargs(*'+str(slots[key])+')\nrun()\n')
    return ''.join('&('+s+')\n' for s in slots)+''.join(program)
wrap={'quudo':quudo}
labels={'quudo':['Quudo','Local Quudo register and syscall interpreter / CPython WASI']}
tests=[
 ('&(7)\n&(6)\n&(0)\ncall(6)\nmovargs(*0, *1, *2)\nrun()\ncall(1)\nmovargs(*2)\nrun()','42'),
 ('&(65)\n&(1)\n&(68)\n&(1)\nlabel 1 [\ncall(17)\nmovargs(*0)\nrun()\ncall(4)\nmovargs(*0,*1,*0)\nrun()\ncall(11)\nmovargs(*0,*2,*3)\nrun()\nrlab(1,*3)\n]\nrlab(1,*3)','ABC'),
 ('&("Hello world!")\n&(0)\nlabel 2 [\ncall(1)\nmovargs(*0)\nrun()\n]\nrlab(2,*1)\ncall(1)\nmovargs(*1)\nrun()','0'),
 (quudo('x{}"y\nz'),'x{}"y\nz')]
def register(reg):reg('quudo','python',['-B','/tools/atlas37c/quudo.py'],tests,'esolangs.org/w/index.php?title=Quudo&oldid=105589')
