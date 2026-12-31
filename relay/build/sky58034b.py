import teamrustoi
def lock(s):
 v=teamrustoi.Source(teamrustoi.locksmith(s)[:-1]+'76');v.target=s;return v
def trite(s):
 assert s.endswith('76') and s.replace('__INSERT_TABLE__','').isdigit()
 t=teamrustoi.Source('5'+s);t.target=s.target;return t
wrap={'trite58034':trite}
labels={'trite58034':['Trite','Circular mutable hex instruction tape and final state / CPython WASI']}
tests=[('137','177'),('037','03730'),('57276','7276'),('548656C6C6F20576F726C6421F6','48656C6C6F20576F726C6421F6')]
def register(reg):
 reg('trite58034','python',['-B','/tools/sky58034b/run.py','trite58034'],tests,'esolangs.org/w/index.php?title=Trite&oldid=73616')
