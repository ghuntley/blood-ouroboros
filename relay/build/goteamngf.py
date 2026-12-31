from goteaml import line
from json import dumps
def quoted(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 t=t.replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')
 return "'"+t+"'"
def pebble(s):return 'print('+quoted(s)+');\n'
def poolang(s):return 'println('+quoted(s)+');\n'
def biharlang(s):
 t=line(s)
 assert '"' not in t
 return 'bol "'+t+'"\n'
def yeti(s):
 t=line(s)
 assert '"' not in t
 return 'println("'+t+'");\n'
wrap={'biharlang':biharlang,'yeti':yeti}
labels={'biharlang':['BiharLang','CoderZ90/BiharLang'],'yeti':['Ye! (Yeti)','ashokdey/yeti']}
def register(reg):
 for n,t in [('biharlang','rakha x = 6\nbol x * 7'),('yeti','let x := 6; println(x * 7);')]:
  reg(n,'goteamngf'+n,[],[(t+'\n','42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
