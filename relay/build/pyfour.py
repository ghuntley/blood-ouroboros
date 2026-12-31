import json
def body(s):
 assert s.endswith('\n')
 return s[:-1]
def arc(s):
 return '"'+''.join(c if c not in '"\\;`' and ord(c)>32 else '\\x%02x'%ord(c) for c in body(s))+'"\n'
def pushy(s):
 assert '`' not in s
 return '`'+body(s)+'`"\n'
def haystack(s):
 return '"'+body(s).replace('"','"o34c"').replace('\n','"o10c"')+'"O|\n'
def commata(s):return '"'+body(s)+'"\n'
def ly(s):
 assert '\\n' not in s
 return '"'+s.replace('"','\\"')+'"&o\n'
def quoted(s):return json.dumps(body(s),ensure_ascii=False)+'\n'
wrap=dict(arcyou=arc,commata=commata,pushy=pushy,haystack=haystack,ly=ly,flax=quoted,jellyfish=lambda s:'P'+quoted(s))
rows=[
 ('flax','Flax','PyGamer0/flax','6×7','8+4'),
 ('arcyou','Arcyóu','Nazek42/arcyou','(* 6 7)','(+ 8 4)'),
 ('commata','Commata','totallyhuman/commata','6 7+','8 4-'),
 ('jellyfish','Jellyfish','iatorm/jellyfish','P+6\n 7','P+8\n 4'),
 ('pushy','Pushy','FTcode/Pushy','6 7*#','8 4+#'),
 ('haystack','Haystack','kade-robertson/haystack','6 7*O|','8 4+O|'),
 ('ly','Ly','LyricLy/Ly','67*u','84+u')]
labels={k:[name,repo+' / CPython'] for k,name,repo,*_ in rows}
def register(reg):
 for k,name,repo,a,b in rows:
  x,y={'commata':('13.0','4.0'),'jellyfish':('13','12')}.get(k,('42','12'))
  e='' if k=='ly' else '\n'
  reg(k,'python',['-B','/tools/pyfour/main.py',k],[(a,x+e),(b,y+e)],'github.com/'+repo)
