
def encode(s):
 raw=s.source
 alpha='0123456789abcdefX'
 assert ' → ' not in raw
 alphabet=set(raw.replace('__INSERT_TABLE__',''))|set(alpha)
 tokens=iter([chr(i) for i in range(33,127) if chr(i) not in alphabet]+[chr(i) for i in range(0x400,0x480)])
 mapping={c:next(tokens) if c in 'w1csl \n' else c for c in sorted(alphabet)}
 # Escape non-table characters into fresh token symbols, preserving the insertion marker.
 init='__INSERT_TABLE__'.join(''.join(c if c in alpha else mapping[c] for c in part) for part in raw.split('__INSERT_TABLE__'))
 rules=['Nil',' → '+init]
 for c in '1c':rules.append(c+' → '+mapping[c])
 for c,t in mapping.items():rules.append(t+' → '+('w1ss' if c==' ' else 'w1sl' if c=='\n' else 'w1c'+c))
 return '\n'.join(rules)+'\n'
controls=[('Nil\n → ababa\naba → C\n','Cba'),('Nil\n → ab\na → bb\nbb → Z\n','Zb'),('Nil\n → 123\n2 → x\nx → xx\n','1xx3')]
bad=['Nil\nbad rule','Text\n → change']

wrap={'somepos32':encode}
labels={'somepos32':['Something positive','Ordered non-overlapping rewriting / CPython WASI']}
def register(reg):
 reg('somepos32','python',['-B','/tools/ivy50632d/main.py'],controls,'esolangs.org/w/index.php?title=Something_positive&oldid=74758')
