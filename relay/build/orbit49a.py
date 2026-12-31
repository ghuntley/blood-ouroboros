import json
def quote(s):
    assert s.isascii()
    assert not set(s).intersection(chr(i) for i in range(32) if i not in (10,9,13))
    return json.dumps(s)
def freefem(s):
    return 'string text = '+quote(s)+';\ncout << text;\n'
def rsl(s):
    return 'surface send() {\n  string text = '+quote(s)+';\n  printf("%s",text);\n}\n'
wrap={'freefem':freefem,'rendermansl':rsl}
labels={'freefem':['Freefem','FreeFEM array reduction and stream subset / CPython WASI'],'rendermansl':['RenderMan Shading Language','Single shading point RSL string and geometry subset / CPython WASI']}
def shader(body):return 'surface test() {\n'+body+'\n}'
probe='a\t"b"\n\\%f|%s'
controls={
'freefem':[
('real[int] a = [3,-4,9];\ncout << a.min << ":" << a.max << ":" << a.sum << endl;', '-4:9:8\n'),
('real[int] b = [2,3,-1];\ncout << b.l1 << "/" << b.linfty;','6/3'),
('real[int] a = [2,1,6];\ncout << a[0] << a[2] << a.n;','263'),
(freefem(probe),probe)],
'rendermansl':[
(shader('vector v = vector(3,4,0);\nprintf("%s", length(v)==5 ? "yes" : "no");'),'yes'),
(shader('point q = point(5,7,9);\nprintf("%s", xcomp(q)==ycomp(q) ? "equal" : "unequal");'),'unequal'),
(shader('string x = concat("a","b");\nprintf("<%s>",concat(x,"c"));'),'<abc>'),
(rsl(probe),probe)]}
urls={'freefem':'doc.freefem.org/references/types.html','rendermansl':'renderman.jp/rslFunctions.html'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/orbit49a.py',n],controls[n],urls[n])
