import json
D='__INSERT_TABLE__'
def spell(c):return 'ach'+bin(ord(c))[2:].translate(str.maketrans('01','oO'))+' '
def emit(s):
 def decode(t):return ''.join(chr(int(z[3:],16)) for z in t.splitlines())
 a,b=s[:-6].split(D)
 lines=['x="'+D+'"','y='+json.dumps(decode(a))+'+x+\'",\'+str(len(x))+'+json.dumps(decode(b)),r'print(y.translate({i:"00 %02x\n"%i for i in range(128)})+"01 00")']
 return '\n'.join(''.join(''.join(map(spell,t)) if t else '' for t in [z]).replace(''.join(map(spell,D)),D) for z in lines)+'\nsorry everyone\n'
wrap={'achoo48':emit}
labels={'achoo48':['ACHOO','ACHOO 5 sneeze decoding, arithmetic and sequence expressions subset / python']}
def register(reg):
 reg('achoo48','python',['-B', '/tools/spr52048d.py'],controls,'esolangs.org/w/index.php?title=ACHOO&oldid=205958')
controls=[('gesundheit achooo achOOoOOo achOoOoOo achOOoOOO achoooo\nsorry everyone\n', '42\n'), ('gesundheit achooo achOOoOOoo achOOooOoO achOOoOOOo achOoOooo achOoooOo achOOoooOO achOOoOOoo achOOoOOOO achOOOoOoO achOOooOoo achOoooOo achOoOooO achoooo\nsorry everyone\n', '5\n'), ('gesundheit achooo achOoooOo achOOOoOoo achOOoOooo achOoooOo achOoOoOO achOoooOo achOOoOooO achOOOooOO achOoooOo achoooo\nsorry everyone\n', 'this\n'), ('gesundheit achooo achOOooOO achOoOoOO achOOOooo achOooOoO achOOooOO achoooo\nsorry everyone\n', '5\n'), ('gesundheit achooo achOoooOo achOOOoOOo achOOOOoO achOooOoO achOOoooo achOOooOO achOoOOooo achOoooOo achOooOoO achOOoooO achOOoOoO achoooo\nsorry everyone\n', 'v=00F\n'), ('gesundheit achooo achOoooOo achOoooooO achOooooOo achOoooOo achOoOOOo achOOOoOoo achOOOooOo achOOooooO achOOoOOOo achOOOooOO achOOoOOoo achOOooooO achOOOoOoo achOOooOoO achOoOooo achOOOOoOO achOOoOooO achOOOoOo achOoooOo achOooOoO achOOooOoo achOoooOo achOooOoO achOOoOooO achOooooo achOOooOOo achOOoOOOO achOOOooOo achOooooo achOOoOooO achOooooo achOOoOooO achOOoOOOo achOooooo achOOOooOo achOOooooO achOOoOOOo achOOooOOO achOOooOoO achOoOooo achOOOooO achOOoooo achOoOooO achOOOOOoO achOoOooO achoooo\nsorry everyone\n', '6566\n')]
negative='gesundheit achooo achOOoooO achoooo'
