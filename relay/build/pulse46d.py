import re
def refract(s):
 assert s.isascii()
 table={"'":'49*3+','"':'48*2+','\n':'a','\r':'d'}
 body=''.join(table.get(v,"'"+v+"'") for v in re.findall(r"""[^'"\n\r]+|['"\n\r]""",s))
 return 'v>m?;oO\n>'+body+'rO'
wrap={'refract':refract}
labels={'refract':['Refract','Original 2D stack machine subset / Rust']}
controls=[("67*n;",'42'),('v\n2\nn\n;', '2'),("123@nnn;",'132'),('94,n;','2.25'),(refract('Hi!\n"\''),'Hi!\n"\'')]
negative='n;'
def register(reg):
 reg('refract','pulse46d',[],controls,'esolangs.org/w/index.php?title=Refract&oldid=101142')
