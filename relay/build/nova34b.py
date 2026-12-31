def encode(s):
    assert not any(ord(c)<32 and c not in '\n\t' for c in s)
    text=s.replace('\\','\\\\').replace('"','\\"').replace('<',r'\<').replace('\n',r'\n').replace('\t',r'\t')
    return '#include "tads.h"\nmain(args) { "'+text+'"; }\n'
wrap={'tads3':encode}
labels={'tads3':['Text Adventure Development System','Local TADS 3 procedure and embedded expression interpreter / CPython WASI']}
controls=[
 ('main(args){local n = 7; "answer: <<n*6>>";}','answer: 42'),
 ('main(args){local a = 4;while (a > 0) { "<<a>>"; a -= 1; }}','4321'),
 ('''main(args){local name = 'Ada'; if (name == 'Ada') "Hi <<name>>!"; else "no";}''','Hi Ada!'),
 (encode('text <<\n"\\'), 'text <<\n"\\')]
def register(reg):
 reg('tads3','python',['-B','/tools/nova34b/run.py'],controls,'www.tads.org/t3doc/doc/sysman/strlit.htm')
