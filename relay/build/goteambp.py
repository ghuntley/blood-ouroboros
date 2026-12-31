from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={'outlang':lambda s:'print('+q(s)+')\n','ghostlang':lambda s:'println('+q(s)+');\n'}
rows=[
 ('outlang','OUT','mark-https-gif/out-GO-Programming','def add(a, b) {\n return a + b\n}\nprint(add(40, 2))'),
 ('ghostlang','Ghost Language','Ghost-Xiao/ghost-lang','println(6*7);')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambp'+n,[],[(a,'42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+url)
def outlang(s):
 t=line(s)
 assert '@@DQQ@' not in t
 t=t.replace('"','@@DQQ@')
 t=t.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')
 return "print('"+t+"'.replace('@@DQQ@', crypto::base64_decode('Ig==')))\n"
wrap['outlang']=outlang
