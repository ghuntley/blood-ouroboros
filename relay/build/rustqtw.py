def relo(s):
 assert s.endswith('\n') and '"' not in s
 return 'START DISPLAY "'+s[:-1]+'"; END\n'
wrap={'relo':relo}
labels={'relo':['RELO','abdul061/RELO-Programming-language']}
def register(reg):
 reg('relo','rustqtw',[],[('START DISPLAY 6 * 7; END','42\n'),('START VARIABLE a IS 35; DISPLAY a + 7; END','42\n'),('START DISPLAY "relay"; END','relay\n')],'crates.io/crates/relo/0.1.2')
