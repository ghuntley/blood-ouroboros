def hestia(s):
 assert '\t' not in s and '\r' not in s
 return '(join (at 34 ascii) ['+' '.join('"'+x+'"' for x in s.split('"'))+'])\n'
wrap={'hestia':hestia}
labels={'hestia':['Hestia','semaj/hestia-lang']}
def register(reg):
 reg('hestia','teamrustem',[],[('(mul 6 7)','42'),('"Hi"','Hi'),('(join (at 34 ascii) ["a" "b"])','a"b')],'github.com/semaj/hestia-lang')
