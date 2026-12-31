import goteambh
from goteaml import line
def mork(s):
 return goteambh.mork(s).replace(',',chr(92)+'x2c').replace('.',chr(92)+'x2e')
def speek(s):
 assert '\n' not in line(s) and ',' not in s and '.' not in s
 return 'show "'+line(s)+'"\n'
wrap={'speek':speek}
labels={'speek':['Speek','neura-spheres/speek']}
def register(reg):reg('speek','goteambispeek',[],[('show 6 * 7','42\n'),(speek('abc\n'),'abc\n')],'github.com/neura-spheres/speek')
