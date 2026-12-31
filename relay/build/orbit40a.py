"""VineLang → Whopper. The generated program contains the untranslated table marker exactly once."""
D='__INSERT_TABLE__'
class Emitted(str):pass
from functools import lru_cache
@lru_cache(maxsize=256)
def expand(s):
    return ''.join('PSH '+str(c)+'\nPPC\n' for c in s.encode('ascii'))
def whopper(s):
    o=Emitted(D.join(map(expand,s.split(D)))+'HLT\n')
    o.plain=s
    return o
def vine(s):
    linked=isinstance(s,Emitted)
    data=s.plain if linked else s
    assert data.isascii()
    escaped=data.translate({34:r'\"',92:r'\\',123:r'\{',10:r'\n',13:r'\r',9:r'\t',0:r'\0'})
    if linked:
        body='for c in "'+escaped+'" { io.println("PSH {c as N32}"); io.println("PPC"); } io.println("HLT");'
    else:
        body='io.print("'+escaped+'");'
    return 'pub fn main(&io: &IO) { '+body+' }\n'
wrap={'orbitvine':vine,'whopper':whopper}
labels={'orbitvine':['Vine','Local VineLang IO handle, String iteration and N32 subset / CPython WASI'],'whopper':['Whopper','Local Whopper stack machine / CPython WASI']}
cases={
 'orbitvine':[
 ('pub fn main(&io: &IO) { let n = 2 + 3 * 4; io.println("{n}"); }','14\n'),
 ('pub fn main(&io: &IO) { for i in 1..=3 { io.print("{i*i}"); } }','149'),
 ('pub fn main(&io: &IO) { for c in "A7" { io.println("{c as N32}"); } }','65\n55\n'),
 (vine('abc{xyz}\\s"\t\n'),'abc{xyz}\\s"\t\n')],
 'whopper':[
 ('PSH 6\nPSH 7\nMUL\nPOP\nNLN\n','42\n'),
 (': stack\nPSH 21\nPSH 40\nPSH 4\nADD\nADD\nPPC\nHLT\nNLN\n','A'),
 ('PSH 65\nPSH 66\nPPC\nPPC\n','BA'),
 (whopper('Hello!\n'),'Hello!\n')]}
def register(reg):
    reg('orbitvine','python',['-B','/tools/orbit40a/vine.py'],cases['orbitvine'],'github.com/VineLang/vine/tree/cf0c325834d5bf4c8d43aa36f7fb76faf2496988')
    reg('whopper','python',['-B','/tools/orbit40a/whopper.py'],cases['whopper'],'esolangs.org/w/index.php?title=Whopper&oldid=103749')
