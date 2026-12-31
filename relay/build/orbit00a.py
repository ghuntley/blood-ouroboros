def encode(s):
    # Use ASCII character output for both parentheses.
    import re
    return ''.join('['+str(ord(t))+']prn' if i%2 else '('+t+')' for i,t in enumerate(re.split(r'([()])',s)) if t)+'end\n'
wrap={'tri':encode}
labels={'tri':['Tri','cell, stack and loop subset / CPython WASI']}
controls=[('[3]jmpoutdectrg( done)lin','321 done\n'),
          ('[6]psh[7]pshmulpopout','42'),
          ('[65]nxt[66]prnorgprnend(ignore)','BA'),
          ('[7]psh[2]pshxorpopoutlin','5\n')]
def register(reg):
    reg('tri','python',['-B','/tools/orbit00a/tri.py'],controls,'esolangs.org/w/index.php?title=Tri&oldid=62319')
