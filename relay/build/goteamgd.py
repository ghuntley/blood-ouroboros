from goteaml import line
def siftful(s):
 assert all(x not in line(s) for x in ('#',',','\n'))
 return 'print.inst('+line(s)+')\n'
def khaton(s):
 from goteamfr import khaton as original
 return original(s).replace(',',chr(92)+'x2c').replace('#',chr(92)+'x23')
wrap={'siftful':siftful}
labels={'siftful':['SIFTFUL','DorteoGTAG/siftful']}
def register(reg):
 reg('siftful','python',['-B','/tools/goteamgd/s.py'],[('if.inst(6 * 7 == 42) {\nprint.inst(answer)\n}\n','answer\n'),('if.inst(false) {\nprint.inst(wrong)\n}\nprint.inst(right)','right\n')],'github.com/DorteoGTAG/siftful')
