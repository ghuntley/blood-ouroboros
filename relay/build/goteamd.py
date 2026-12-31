from json import dumps as q
def clean(s):
 return "'"+q(s)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+"'")+"'"
def raw(s):
 assert '"' not in s
 return '"'+s+'"'
def comet(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'println('+raw(s[:-1])+')'
def xin(s):
 assert "'" not in s
 return "(<- os::stdout '"+s.replace(chr(92),chr(92)*2)+"')"
wrap={
 'advent':lambda s:raw(s)+';',
 'goto':lambda s:'var x = '+raw(s)+'; x',
 'hussar':lambda s:'let x = '+raw(s)+'; x',
 'comet':comet,
 'xin':xin,
 'datalog':lambda s:"+message("+clean(s)+") ?-message(X)\n",
 'expr':clean,
 'jsonnet':lambda s:'local msg='+clean(s)+'; msg',
 'expreval':lambda s:clean(s)+' || '+chr(39)*2
}
rows=[
 ('advent','AdventLang','healeycodes/adventlang','6 * 7;','"Yo";'),
 ('goto','Goto','pandeykartikey/goto','6 * 7','var x = "Yo"; x'),
 ('comet','Comet','chermehdi/comet','println(6 * 7)','println("Yo")'),
 ('xin','Xin','thesephist/xin',"(<- os::stdout (str (* 6 7)))","(<- os::stdout 'Yo')")
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:
  nl='\n' if n=='comet' else ''
  reg(n,'goteamd'+n,[],[(a,'42'+nl),(b,'Yo'+nl)],'github.com/'+url)
