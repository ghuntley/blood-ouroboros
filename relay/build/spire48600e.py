import json
def emit(s):
 text=json.dumps(s).replace('/',r'\u002f').replace('[',r'\u005b').replace(']',r'\u005d')
 return '0 $('+text+')'
wrap={'teleporto':emit}
labels={'teleporto':['Teleporto','Integer and conditional computed-line machine / CPython WASI']}
bad=[b'0 $(1/0)',b'0 $(unknown)']
def register(reg):
 reg('teleporto','python',['-B','/tools/spire48600e/main.py'],[
 ('0 $(6*7)','42'),
 ('2 @(1,3)@(2,2)\n#(2) $(#(1))@(1,#(1)-1)?(#(1)=0;@(2,0))','321'),
 ('0 @(1,2)@(#(1),12)$(#(2)+3^2)','21'),
 (emit('Hello[]/\n'),'Hello[]/\n')],'esolangs.org/wiki/Teleporto')
