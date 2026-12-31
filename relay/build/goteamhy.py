def roostbr(s):
 assert '"' not in s
 return '"'+s+'" .\n'
wrap={'roostbr':roostbr}
labels={'roostbr':['Roost (Bruston)','bruston/roost']}
def register(reg):
 reg('roostbr','goteamhyroostbr',[],[('6 7 * .','42'),('7 dup + .','14'),(roostbr('a\nb\n'),'a\nb\n')],'github.com/bruston/roost')
from urllib.parse import quote
from goteaml import line
def vietlang(s):
 t=quote(line(s),safe=" !#$&()*,-./:;<=>?@[]^_{|}~")
 return "in(giải_mã_url('"+t+"'))\n"
