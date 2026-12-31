import json

def glypheffect(s):
 assert s.endswith('\n') and '\r' not in s
 return 'fn main() uses io { print('+json.dumps(s[:-1],ensure_ascii=False)+') }\n'

wrap={'glypheffect':glypheffect}
labels={'glypheffect':['Glyph (notaaaronfr)','notaaaronfr/Glyph']}
def register(reg):
 reg('glypheffect','rustglypheffect',[],[
 ('fn main() uses io { print(6 * 7) }\n','42\n'),
 ('fn twice(x: Int) -> Int requires x > 0 ensures result > x { return 2 * x }\nfn main() uses io { print(twice(11)) }\n','22\n'),
 (glypheffect('a"b\\c\n世界\n'),'a"b\\c\n世界\n')
 ],'github.com/notaaaronfr/Glyph')
