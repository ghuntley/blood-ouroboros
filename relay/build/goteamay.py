from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def hyperex(s):return "'"+q(s)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')+"'\n"
def zaid(s):
 assert '"' not in s
 return 'printftw("'+line(s)+'")\n'
wrap={'zaid':zaid,'hyperex':hyperex,'ryu':lambda s:'println('+q(s)+')\n','namma':lambda s:'helu('+q(s)+')\n'}
rows=[
 ('ryu','Ryu','danielspk/ryu-lang','println(6*7)'),
 ('namma','Namma','raipavan/Kannada_lan','helu(6*7)'),
 ('zaid','Zaid','zaid-language/zaid-lang','printftw(6*7)'),
 ('hyperex','Hyperex','aasyanov/hyperex','6*7'),
]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamay'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
