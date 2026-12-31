def stck(s):
 assert '"' not in s
 return '"'+s.replace('\\','\\\\')+'" print\n'
wrap={'stck':stck}
labels={'stck':['STCK','stck 4.1.0']}
def register(reg):
 reg('stck','teamrustai',[],[('6 7 * "%v" %% print\n','Num(42)'),('"Hello world" print\n','Hello world')],'github.com/PedroManse/stck')
import teamrusto
def generated(s):
 item=str.__new__(teamrusto.Generated,stck(s))
 item.target=s.target
 return item
def risor(item):
 pre,post=teamrusto.risor(item).rsplit('}; ',1)
 return pre.replace(chr(39),chr(96)+"+chr(39)+"+chr(96))+'}; chr(34)+'+post+'+chr(34)+` print`+chr(10) \n'
wrap={'stck':generated,'risor':risor}
teamrusto.encoders['stck']=teamrusto.pilas
