from goteaml import line
from json import dumps
def qrk(s):
 assert '"' not in s
 return 'print("'+line(s)+'");\n'
def plasma(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27').replace(chr(96),chr(92)+"x60")
 return "println('"+t+"')\n"
wrap={'qrk':qrk}
labels={'qrk':['qrk','vdchnsk/qrk']}
def register(reg):
 reg('qrk','goteamhtqrk',[],[('fn twice(x) { return x*2; }; print(twice(21));','42\n'),('if true { print(23); }','23\n'),(qrk('a\nb\n'),'a\nb\n')],'github.com/vdchnsk/qrk')
