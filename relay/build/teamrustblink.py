def blinkgd(s):
 assert '"' not in s
 return '(if true "'+s+'" "")\n'
wrap={'blinkgd':blinkgd}
labels={'blinkgd':['Blink','gudnig/blink']}
def register(reg):
 reg('blinkgd','teamrustblink',[],[('(+ 20 22)','42\n'),('(if false "no" "yes")','yes'),('(if true "a{()}[b]\\x\nc" "")','a{()}[b]\\x\nc')],'github.com/gudnig/blink')
