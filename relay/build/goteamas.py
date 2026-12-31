from goteaml import line
from json import dumps
def quote(s):return dumps(line(s),ensure_ascii=False)
def zhscript(s):
 assert '上原样' not in s and '下原样' not in s
 return '显示下原样'+s+'上原样。\n'
wrap={'nuru':lambda s:'andika('+quote(s)+')\n','jpl':lambda s:'println '+quote(s)+'\n','zhscript':zhscript}
rows=[
 ('nuru','Nuru','NuruProgramming/Nuru','andika(6*7)'),
 ('jpl','JPL','gnuos/jpl','println 6*7'),
 ('zhscript','Zhscript','zzzzzzzzzzz0/zhscript-go','显示算术“6*7”。显示换行。'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamas'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
