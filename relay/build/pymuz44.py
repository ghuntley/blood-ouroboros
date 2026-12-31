from goteaml import line
def zolang(s):
 t=line(s)
 assert '"' not in t and '//' not in t
 return 'toon "'+t+'"\n'
wrap={'zolang':zolang}
labels={'zolang':['Zolang','fredraketdev/Zolang']}
def register(reg):
 reg('zolang','python',['-B','/tools/pymuz44/start.py'],[("verander x naar 6\ntoon x maal 7\n",'42\n'),('toon "hello"\n','hello\n'),(zolang('x\'y\\Z\n'),'x\'y\\Z\n')],'github.com/fredraketdev/Zolang')
def uni_single(s):
 t=line(s)
 q=ascii(t).replace(' ',r'\x20').replace('func',r'\x66unc')
 if q[0]=='"':q="'"+q[1:-1].replace("'",r"\x27")+"'"
 q=q.replace('"',r'\x22').replace('/',r'\x2f')
 return 'func render():\n    let message = '+q+'\n    show message\nrender()\n'
