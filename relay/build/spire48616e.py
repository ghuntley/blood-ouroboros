import json,re
def ps(s):return 'z '+json.dumps(s)+'\n'
wrap={'sikat':ps}
labels={'sikat':['Problemang Sikat','Independent scalar prefix calls, tuple arguments, decimal literals, JSON string escaping convention, no code blocks or lazy infinite streams / python WASI']}
negative='y +()'
controls=[('y *(6 7)', '42\n'), ("z +('A 'B)", 'AB'), ('y !0', '1\n')]
def register(reg):reg('sikat','python',['-B', '/tools/spire48616e/main.py'],controls,'esolangs.org/wiki/Problemang_Sikat')
