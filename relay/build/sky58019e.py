import sun56019a
class Src(str):pass
start='OBJECT EVENTOBJ; TELL METHOD FIRE (IN STEP:INTEGER); BEGIN '
end=' END METHOD; END OBJECT;\n'
def method(body):return start+body+end
def enc(s):
 assert '"' not in s and s.endswith('\n')
 x=Src(method('WAIT DURATION STEP; END WAIT; OUTPUT ("'+s[:-1]+'");'))
 x.fils=s
 return x
def dyn(d,k):return sun56019a.dyn(d,'filska19')
def host(x):
 if not isinstance(x,Src):return sun56019a.gojju(x)
 h=sun56019a.gojju(x.fils)
 assert h.endswith('puts("{ main " + src + "hlt }")\n')
 left,right=x[:-1].split(x.fils[:-1])
 def upper(s):return 'upper("'+s.lower().replace('"',chr(92)+'"')+'")'
 return h[:h.rindex('puts(')]+'puts('+upper(left)+' + "{ main " + src + "hlt }" + '+upper(right)+')\n'

wrap={'modsim19':enc}
overrides={'gojju':host}
labels={'modsim19':['MODSIM III','Single-event TELL method, simulated time and output / CPython WASI']}
reject={'modsim19':method('WAIT DURATION 1-2; END WAIT;')}
def register(reg):
 reg('modsim19','python',['-B','/tools/sky58019e/main.py'],[
 (method('WAIT DURATION 4*STEP; END WAIT; OUTPUT (SimTime);'),'4\n'),
 (method('OUTPUT (2+3*4);'),'14\n'),
 (method('OUTPUT ("start"); WAIT DURATION STEP; END WAIT; WAIT DURATION 4; END WAIT; OUTPUT (SimTime);'),'start\n5\n')],
 'informs-sim.org/wsc96papers/077.pdf')
