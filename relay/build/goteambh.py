import goteambg
from goteaml import line
from json import dumps
def gaddis(s):return goteambg.gaddis(s).replace("'",chr(92)+'u0027')
def mork(s):
 return "log '"+dumps(s,ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')+"'\n"
def pidgin(s):
 assert '"' not in s
 return 'yarn("'+line(s)+'")\n'
def wjs(s):
 assert "'" not in s
 return "print('"+line(s)+"')\n"
wrap={'wjs':wjs,'binate':lambda s:'package "main"\nfunc main() { println('+dumps(line(s),ensure_ascii=False)+') }\n','morklerork':mork,'pidgin':pidgin}
rows=[
 ('wjs','WJS','maloquacious/wjs','print(6*7)','42\n'),
 ('binate','Binate','binate/bootstrap','package "main"\nfunc main() { println(6*7) }','42\n'),
 ('morklerork','MorkleRork','code-forger/morklerork','log 6 * 7','42'),
 ('pidgin','Pidgin','abdielwilsn/pidgin-lang','yarn(6*7)','42\n'),
]
labels={n:[name,url] for n,name,url,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteambh'+n,[],[(a,b),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
