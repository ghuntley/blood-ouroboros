from goteaml import line
import goteamdz
def m28(s):
 return goteamdz.m28(s).replace('  ',(chr(92)+'u0020')*2)
def memelang(s):
 lines=line(s).split(chr(10))
 assert all(' '.join(t.split())==t for t in lines)
 return ''.join('W '+t+'\nslay\n' for t in lines)
wrap={'memelang':memelang}
labels={'memelang':['MemeLang','arandomdevwhodoesnothing/MEMELANG']}
def register(reg):
 reg('memelang','goteamegmemelang',[],[('vibe a gyatt 6 7\nnoice a\n','42'),(memelang('abc\n'),'abc\n')],'github.com/arandomdevwhodoesnothing/MEMELANG')
