def encode(s):
 assert s.endswith('\n')
 return '; '.join("print "+ " + '`' + ".join('`'+x+'`' for x in row.split('`')) for row in s[:-1].split('\n'))+'\n'
wrap={'perun2':encode}
labels={'perun2':['Perun2','Independent Perun2 print, times and value subset / Python WASI']}
def register(reg):
 reg('perun2','python',['-B','/tools/atlas60c/run.py'],[('3 times { print index }','0\n1\n2\n'),("print '2' + 75 + 5",'280\n'),("x = 7; print x * 6",'42\n'),(encode("A 'b' * `x`\nC\n"),"A 'b' * `x`\nC\n")],'github.com/wojfil/perun2/tree/55ef82c7be137fdd301b4efcd238215dffcf695c')
