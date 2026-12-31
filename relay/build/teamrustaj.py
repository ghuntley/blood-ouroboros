import teamrustp
def petal(s):
 assert s.endswith('\n') and '"' not in s and chr(92) not in s
 item=str.__new__(teamrustp.Generated,'print("'+s[:-1]+'");')
 item.target=s.target
 return item
def awk(item):
 p=teamrustp.awk(item)
 return p.replace('BEGIN{','BEGIN{printf "print(%c",34;').replace('printf ","}', 'printf ",%c);",34}')
wrap={'petal':petal,'awk':awk,'suffolk':lambda s:teamrustp.Generated(s,teamrustp.suf,teamrustp.prefix,',\n')}
teamrustp.encoders['petal']=teamrustp.suf
labels={'petal':['Petal','petalang 0.0.1']}
def register(reg):
 reg('petal','teamrustaj',[],[('print(6*7);','42\n'),('let msg = "Hi"; print(msg + "!");','Hi!\n')],'github.com/tascord/petal')
