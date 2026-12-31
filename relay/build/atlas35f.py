import json,re
def frink(s):
 assert s.isascii()
 v=json.dumps(s).replace(r'\b',r'\u0008').replace(r'\f',r'\u000c')
 return 'print['+re.sub(r'\$(?=[a-zA-Z])','$$',v)+']\n'
wrap={'frink':frink}
labels={'frink':['Frink','Local dimensional arithmetic interpreter / CPython WASI']}
def register(reg):
 reg('frink','python',['-B','/tools/atlas35f/frink.py'],[
 ('trip = 2 km + 500 m\nprintln[trip -> m]\n','2500\n'),
 ('print[72 km/hour -> m/s]','20'),
 ('print[(2 m)^2 -> cm^2]','40000'),
 ('n = 12\nprintln["count = $n"]\nprint[char[65]]','count = 12\nA'),
 ('print[length["abc"] + 2 * 3]','9'),
 (frink('$$ $$x $n\n"hello"'),'$$ $$x $n\n"hello"')],'frinklang.org/')
bad=['print[1 m + 2 s]','print[1 km -> s]','print[$oops]']
