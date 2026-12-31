import json
def net(t):return 'network Demo { parameters: '+t+' }\n'
def enc(s):return net('string head = '+json.dumps(s[:1])+'; string result = head + '+json.dumps(s[1:])+';')
wrap={'omnetned19':enc}
labels={'omnetned19':['OMNeT++ NED','NED network parameter evaluation / CPython WASI']}
controls=[(net('int nodes = 6; int result = nodes * (nodes + 1);'),'42'),(net('string msg = default("Hi"); string result = msg + "!";'),'Hi!'),(net('int result = 1 + 2^4;'),'17'),(enc('hi\n'),'hi\n')]
reject=net('string result = 1 + 2;')
def register(reg):reg('omnetned19','python',['-B','/tools/spr52019f/main.py'],controls,'github.com/omnetpp/omnetpp/blob/master/doc/src/manual/ch-ned-lang.tex')
