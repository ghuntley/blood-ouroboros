import re
prefix='system(&BE_6502);\ninclude(&lcd.scl);\n$lcd.init(&f8_l2);\n'
def encode(s):
    assert s.isascii()
    out=[prefix]
    for p in re.findall(r'[^"\x00-\x1f]+|["\x00-\x1f]',s):
        if p[0]=="\"" or ord(p[0])<32:out.append('$lcd.print.chr(#%d);\n'%ord(p))
        else:out.append('$lcd.print(#"'+p+'");\n')
    return ''.join(out)+'halt();\n'
wrap={'stupidc':encode}
labels={'stupidc':['Stupidc','Original byte and LCD interpreter on Python WASI']}
controls=[
(prefix+'def(%i);set(%i,#65);while(?lt(%i,#69),{$lcd.print.chr(%i);inc(%i);});halt();','ABCD'),
(prefix+'def(%i);set(%i,.sum(#254,#6));$lcd.print(*b2s(%i));','4'),
(prefix+'if(?eq(.xor(#67,#2),#65),{$lcd.print(#"yes");},{$lcd.print(#"no");});','yes'),
(prefix+'sub($g,{$lcd.print.chr(.shiftl(#33,#1));});$g();$g();halt();$g();','BB'),
(encode('Hi "A"\n\t>'), 'Hi "A"\n\t>')]
negative=prefix+'set(%bad,#0);'
def register(reg):
    reg('stupidc','python',['-B','/tools/comet49c.py'],controls,'esolangs.org/w/index.php?title=Stupidc&oldid=164023')
