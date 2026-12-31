import json
D='__INSERT_TABLE__'
def emit(s):
 assert s.endswith('\n')
 return 'package Relay { attribute payload = '+json.dumps(s[:-1])+'; attribute answer = payload; }\n'
wrap={'sysml48':emit}
labels={'sysml48':['SysML','OMG SysML 2 textual scalar attribute equations subset / qjs']}
def register(reg):
 reg('sysml48','qjs',['--std', '--script', '/tools/spr52048a.js'],controls,'www.omg.org/spec/SysML/2.0/Language/PDF')
controls=[('package Example { attribute answer = 2 + 8 * 5; }', '42\n'), ('package Example { attribute answer = if 3 > 6 ? "low" else "high"; }', 'high\n'), ('package A { attribute x = 11; attribute answer = x * x; }', '121\n')]
negative='package Example { attribute answer = missing; }'
