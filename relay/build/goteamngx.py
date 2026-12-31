from goteaml import line
def gswz(s):
 t=line(s)
 assert t[0]==t[-1]=='"' and chr(96) not in t
 return 'println '+chr(96)+t[1:-1]+chr(96)+'\n'
def ganges(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'"\n'
def arrows(s):
 import teamjsmineadj
 return teamjsmineadj.arrows(s).replace(chr(96),r'\x60')
wrap={'gswz':gswz,'ganges':ganges}
labels={'gswz':['GS (wzshiming)','wzshiming/gs'],'ganges':['Ganges','psidh/Ganges']}
def register(reg):
 for n,src in [('gswz','func mul a { return a * 7 }\nprintln mul 6'),('ganges','rama mul = kriya(x) { daan x * 7; }; mul(6);')]:
  reg(n,'goteamngx'+n,[],[(src+'\n','42\n'),(wrap[n]('"abc"\n' if n=='gswz' else 'abc\n'),'"abc"\n' if n=='gswz' else 'abc\n')]+[('rama x = 0; chakra(x < 42){ rama x = x + 7; } x;\n','42\n') if n=='ganges' else ('println("abc")\n','"abc"\n')],'github.com/'+labels[n][1])
