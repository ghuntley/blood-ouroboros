from goteaml import line
def vinex(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'"\n'
def kinokra(s):
 t=line(s)
 assert t.startswith('"') and t.endswith('"') and t.count(chr(34))==2,(t[:24],t[-24:],t.count(chr(34)))
 return 'var result: '+t+'; print result;\n'
wrap={'kinokra':kinokra}
labels={'kinokra':["Okra (Chetan Kini)",'cdkini/Okra']}
def register(reg):
 reg('kinokra','goteamgykinokra',[],[('func twice : n : { return n * 2; } print twice(21);','42\n'),('var n: 6; print n * 7;','42\n'),(kinokra('"abc"\n'),'"abc"\n')],'github.com/cdkini/Okra')
