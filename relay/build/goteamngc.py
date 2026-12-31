from goteaml import line
def acnolang(s):
 t=line(s)
 quote=min(['"',"'"],key=t.count)
 other="'" if quote=='"' else '"'
 alt=quote+'+'+other+quote+other+'+'+quote
 for c in "ntrbvf":t=t.replace(chr(92)+c,chr(92)+chr(0)+c)
 return "print("+quote+t.replace(quote,alt).replace(chr(0),quote+"+"+quote)+quote+")\n"
wrap={'acnolang':acnolang}
labels={'acnolang':['Acnolang','Acnologla/interpreter']}
def register(reg):
 reg('acnolang','goteamngcacnolang',[],[('n := 7\nprint(n * 6)\n','42\n'),(acnolang('abc\n'), 'abc\n')],'github.com/Acnologla/interpreter')
