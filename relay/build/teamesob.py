import teamjsaw
class Program(str):pass
def logical(s):
 assert s.startswith('00')
 x=Program('CI'+s)
 x.follow=s
 return x
def obs(item):
 s=teamjsaw.obs(item.follow)
 assert s.count(teamjsaw.head)==1
 return s.replace(teamjsaw.head,'CI'+teamjsaw.head)
wrap={'vlogic':logical,'obs':obs}
labels={'vlogic':['Very logical esolang','WASI C port']}
def register(reg):
 reg('vlogic','teamesob',[],[('CI10','01'),('C10','10'),('``l01','011')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/very_logical_esolang')
