def hollow(s):
 return '{'+s.replace('.','.6').replace('{','.7').replace('}','.8').replace('\n','.9')+'}:?\n'
wrap={'hollow':hollow}
labels={'hollow':['Hollow','Keymaker']}
def register(reg):
 reg('hollow','python',['-B','/tools/lane63h/main.py'],[
 ('{abc}+>\n{.1-.1}:?', 'abc-abc'),
 ('{hi#lo}>\n{#}=>|?\n{.1/.1}:?', 'hi/lo'),
 ('{A}>\n{B}>\n{A}\\>|?\n{.1.1}:?', 'AB'),
 ('{.1}.?|>\n{ok}:?', 'ok'),
 (hollow('{x}.\n'),'{x}.\n')
 ],'esolangs.org/w/index.php?title=Hollow&oldid=37943')
