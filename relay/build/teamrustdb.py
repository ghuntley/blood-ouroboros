from json import dumps
def flt(s):
 b=chr(92)
 return chr(34)+s.replace(b,b+b).replace(chr(34),b+chr(34)).replace('{',b+'{')+chr(34)+'\n'
wrap={'flt':flt}
labels={'flt':['flt','flt']}
def register(reg):
 reg('flt','teamrustdb',[],[('6*7','42'),('let a = 6\na * 7','42'),('"Hi"','Hi')],'github.com/aisrael/flt')
