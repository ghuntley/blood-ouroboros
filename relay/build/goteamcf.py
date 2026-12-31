from goteaml import line
from json import dumps
def smarti(s):
 t=line(s)
 assert not any(chr(92)+x in t for x in 'nrt"')
 return 'use io; io.writeln("'+t.replace('"','\\"').replace('\n','\\n')+'");\n'
def raw(s):
 assert '"' not in s
 return '"'+line(s)+'"'
def yo(s):
 t=''.join('\\u%04x'%ord(c) if c in '"\'\\\n\r\t' else c for c in line(s))
 return "println('"+t+"')\n"
def sunbird(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'","\\u0027").replace('\\','\\\\')
 return "import 'io'\nimport 'json'\nio.println(json.parse(json.stringify('')[0]+'"+t+"'+json.stringify('')[0]))\n"
wrap={'smarti':smarti,'nklang':lambda s:'println('+raw(s)+');\n','yolang':yo,'frolang':lambda s:'str('+raw(s)+')\n','sunbird':sunbird}
rows=[
 ('smarti','Smarti','bndrmrtn/smarti','use io; let x = 6 * 7; io.writeln(x);'),
 ('nklang','NKLang','niklaskorz/nklang','x := 6; println(x * 7);'),
 ('yolang','Yo','glhrmfrts/yo','println(6*7)'),
 ('frolang','FroLang','mochatek/frolang','len(range(0,42))'),
 ('sunbird','Sunbird','radeqq007/Sunbird','import "io"\nio.println(6*7)')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamcf'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
