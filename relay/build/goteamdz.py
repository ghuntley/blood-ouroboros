from goteaml import line
import goteamdu
def m28(s):
 return goteamdu.m28(s).replace("'",chr(92)+'u0027')
def dbaseii(s):
 t=line(s)
 assert "'" not in t and chr(10) not in t
 return "? '"+t+"'\n"
wrap={'dbaseii':dbaseii}
labels={'dbaseii':['dBASE II (Gobi)','godinhothyago/gobi']}
def register(reg):
 reg('dbaseii','goteamdzdbaseii',[],[('STORE 6 TO n; ? n * 7','6\r\n42\n'),('?? 2 * (3+4)','14'),(dbaseii('abc\n'),'abc\n')],'github.com/godinhothyago/gobi')
