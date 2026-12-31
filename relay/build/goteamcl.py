from goteaml import line
from json import dumps
def rech(s):
 return "функция главная\n{\n вывести "+';вывести '.join(("'" + ('\\n' if x=='\n' else x)+"'") if x in ['\n','"'] else '"'+x+'"' for x in __import__('re').split('(["\n])',s) if x)+"\n}\n"
def zavet(s):
 assert '{' not in s
 return 'возгласи('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'zavet':zavet, 'rech':rech}
rows=[('zavet','Zavet','zavet-lang/zavet','возгласи(6*7)','42\n'),('rech','Rech','IlyaFeoktistov/Rech','функция главная\n{\n вывести 6*7\n}','42')]
labels={n:[name,url] for n,name,url,_,_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamcl'+n,[],[(a,b),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
