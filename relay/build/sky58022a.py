import sun56034a as q
def emit(bits):
 assert not set(bits.replace(q.D,''))-set('01')
 x=q.Src(bits.translate(str.maketrans('10','O2')))
 x.bits=bits
 return x
def table(d):return emit(q.host.table(d,'boolspool'))
def quid(x):
 p=q.quid(x.bits)
 old='Quid\nAdhuc\n'
 new='Quid\n'+'Adhuc\n'*15+'Factus\nAdhuc Adhuc\nAdhuc Adhuc\n'
 r=q.frame(p,p.replace(old,new,1));r.pre=p.pre.replace(old,new,1)
 return r
wrap={'brief58022':emit}
prior={'quid56034':quid}
labels={'brief58022':['Briefscript','Register arithmetic, counter loops, selection and constant output / WASI C']}
bad='[2'
def register(reg):
 reg('brief58022','sky58022a',[],[('OzzQ','100Q'),('F2Fa2','111'),('F[Q]Oz','Q10'),('sO',''),('2O2O','0101')],'esolangs.org/wiki/Briefscript')
