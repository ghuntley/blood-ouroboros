import json
def encode(s):
 # Split off a fixed prefix, never splitting the dynamic table marker.
 i=min(8,len(s),s.index('__INSERT_TABLE__') if '__INSERT_TABLE__' in s else len(s))
 a,b=json.dumps(s[:i],ensure_ascii=False),json.dumps(s[i:],ensure_ascii=False)
 return f'for part in (0,1):\n{{\n if part {{ print({b},end=""); }} else {{ print({a},end=""); }}\n}}\n'
wrap={'taurus':encode}
labels={'taurus':['Taurus','Taurus numerical array and control flow subset / CPython WASI']}
controls=[('for n in (2,3,5): { print(n,end="!"); }','2!3!5!'),('if (0,1)[-1] { print("yes", "ok", sep=":"); } else { print("no"); }','yes:ok\n'),('for n in (0,1): { if n { print((6,8)[n]); } else { pass; } }','8\n'),(encode('a"b\\c\nd'),'a"b\\c\nd')]
def register(reg):
 reg('taurus','python',['-B','/tools/atlas30c.py'],controls,'esolangs.org/wiki/Taurus')
