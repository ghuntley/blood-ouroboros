import json
from blc import program
q=json.dumps
def xml(body):
 return '<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"><xsl:output method="text"/><xsl:template match="/">'+body+'</xsl:template></xsl:stylesheet>'
def raw(s):
 return q(s).replace('\\n','\n')
def lisp(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'
def alge(s):
 assert '"' not in s
 return 'do(x="'+s+'",x)'
def dust(s):
 assert '`' not in s
 return '{?x}x{:else}{`'+s+'`}{/x}'
wrap={
 'apl':lambda s:",'"+s.replace("'","''")+"'",
 'commonlisp':lambda s:'(let ((s '+lisp(s)+')) s)',
 'pogo':lambda s:'if (true) @{ '+q(s)+' }',
 'roy':lambda s:'std.out.puts '+q(s),
 'wisp':lambda s:'(let [s '+q(s)+'] s)',
 'algebrite':alge,
 'jexl':lambda s:"'"+s.replace("'","\\'")+"' + ''",
 'expreval':lambda s:q(s)+' || ""',
 'formula':lambda s:q(s)+' & ""',
 'filtrex':lambda s:'if 2 > 1 then '+raw(s)+' else ""',
 'xslt':lambda s:xml('<xsl:text><![CDATA['+s+']]></xsl:text>'),
 'jsone':lambda s:q({'$if':'1 < 2','then':s}),
 'dust':dust,
 'pug':lambda s:'!= '+q(s),
 'ejs':lambda s:'<%- '+q(s)+' %>',
 'twig':lambda s:'{% if 1 %}{% verbatim %}'+s+'{% endverbatim %}{% endif %}',
}
rows=[
 ('apl','APL','ngn/apl','github.com/ngn/apl',('6×7','42'),('+/1 2 3','6')),
 ('commonlisp','Common Lisp','JSCL','github.com/jscl-project/jscl',('(* 6 7)','42'),('(reverse "abc")','cba')),
 ('wisp','Wisp','wisp','github.com/Gozala/wisp',('(let [x 3] (* x x))','9'),('(if true "y" "n")','y')),
 ('roy','Roy','roy','github.com/puffnfresh/roy',('let twice x = x * 2\nprint (twice 7)','14\n'),('std.out.puts "Hello"','Hello')),
 ('pogo','PogoScript','pogo','github.com/featurist/pogoscript',('6 * 7','42'),('if (true) @{ "yay" }','yay')),
 ('coco','Coco','Coco','github.com/satyr/coco',('print 6 * 7','42\n'),('print [1 to 3].join("")','123\n')),
 ('algebrite','Algebrite','Algebrite','github.com/davidedc/Algebrite',('6*7','42'),('do(x=3,x^2)','9')),
 ('jexl','Jexl','Jexl','github.com/TomFrost/Jexl',('6*7','42'),('true ? "Y" : "N"','Y')),
 ('expreval','expr-eval','expr-eval','github.com/silentmatt/expr-eval',('2^3','8'),('sqrt(49)','7')),
 ('formula','JSON Formula','Adobe JSON Formula','opensource.adobe.com/json-formula/',('6*7','42'),('upper("abc")','ABC')),
 ('filtrex','Filtrex','Filtrex','github.com/joewalnes/filtrex',('6*7','42'),('if 1 > 0 then "ok" else "no"','ok')),
 ('xslt','XSLT','xslt-processor','www.w3.org/TR/xslt/',(xml('<xsl:value-of select="6 * 7"/>'),'42'),(xml('<xsl:for-each select="root"><xsl:text>ok</xsl:text></xsl:for-each>'),'ok')),
 ('jsone','JSON-e','json-e','json-e.js.org/',('{"$eval":"6*7"}','42'),('{"$if":"true","then":"ok"}','ok')),
 ('ejs','EJS','ejs','ejs.co/',('<%= 6*7 %>','42'),('<% for(let i=0;i<3;i++){ %><%=i%><% } %>','012')),
 ('pug','Pug','pug','pugjs.org/',('= 6 * 7','42'),('- var a = 3\n!= a * 5','15')),
 ('twig','Twig','Twig.js','twig.symfony.com/',('{{ 6 * 7 }}','42'),('{{ "abc" | upper }}','ABC')),
 ('dust','Dust','Dust.js','www.dustjs.com/',('{#x}yes{:else}no{/x}','no'),('{!a comment!}OK','OK')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
labels['blc']=['Binary lambda calculus','Endoh BLC8 C port']
def register(reg):
 for n,_,_,url,a,b in rows:
  reg(n,'qjs',['--std','--script','/tools/'+n+'.js'],[a,b],url)
 # Identity on the input list, followed by a term encoding an explicit list.
 reg('blc','blc8',[],[('hex:204869','Hi'),('hex:'+program(b'OK').hex(),'OK')],'tromp.github.io/cl/cl.html')
