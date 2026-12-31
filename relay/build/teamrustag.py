def lyang(s):
 assert s.endswith('\n') and '"' not in s
 return 'bol mug "'+s[:-1]+'"'
wrap={'lyang':lyang}
labels={'lyang':['LyangLang','lyanglyang 0.1.1']}
def register(reg):
 reg('lyang','teamrustag',[],[('oi mug a = 8\noi mug b = 7\nmug jod a, b lai c\nbol mug "" + c','15\n'),('bol mug "Hello world"','Hello world\n')],'github.com/Konseptt/LyangLang')
import teamrusto
def generated(s):
 item=str.__new__(teamrusto.Generated,lyang(s))
 item.target=s.target
 return item
import teamrustt
def decleq(s):
 item=teamrustt.Generated(teamrustt.mk(s,'decleq')+'\n')
 item.target=s
 return item
def anko(item):
 a=teamrustt.anko(item)
 return 'print(`bol mug "`);'+a[:-1]+'y+`"`'
wrap={'lyang':generated,'anko':anko,'decleq':decleq}
teamrustt.encoders['lyang']=teamrustt.dec
