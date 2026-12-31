def encode(s):
    return '$'+s.replace(':','::').replace('#',':#')+'#<>\n'
wrap={'fob37':encode}
labels={'fob37':['Fob','Fob stack and accumulator interpreter / Python WASI']}
controls=[
('$a#<&$b#<.>>','ab'),
('$abc#<&$x#%<>','xabc'),
('$:#&$nested:#<>#=','nested'),
('$x#<&$y#<&$z#</>>','yx'),
(encode('#: $\n'),'#: $\n')]
negative='>>'
def register(reg):
    reg('fob37','python',['-B','/tools/nova37a/run.py'],controls,'esolangs.org/wiki/Fob')
