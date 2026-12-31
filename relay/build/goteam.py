from json import dumps as q
def sq(s):
 return "'"+s.replace('\\','\\\\').replace("'","\\'")+"'"
def vida(s):
 assert s.endswith('\n')
 return 'print('+q(s[:-1])+')'
wrap={
 'io':lambda s:q(s)+' print',
 'ugo':lambda s:'return '+q(s),
 'goal':lambda s:'x:'+q(s)+';x',
 'dice':lambda s:'x='+q(s)+';x',
 'abs':lambda s:"x = '"+s+"'; x",
 'gentee':lambda s:'run { Print('+q(s)+') }',
 'cue':lambda s:'let msg = #####"'+s+'"#####\nmsg',
 'ink':lambda s:'out('+sq(s)+')',
 'oak':lambda s:'print('+sq(s)+')',
 'vida':vida
}
rows=[
 ('io','Io','zephyrtronium/iolang','github.com/zephyrtronium/iolang','(6*7) print','"Yo" print'),
 ('ugo','uGO','ozanh/ugo','github.com/ozanh/ugo','return 6*7','return "Yo"'),
 ('goal','Goal','anaseto/goal','codeberg.org/anaseto/goal','6*7','"Yo"'),
 ('dice','DiceScript','sealdice/dicescript','github.com/sealdice/dicescript','6 * 7','"Yo"'),
 ('abs','ABS','abs-lang/abs','github.com/abs-lang/abs','6 * 7','"Yo"'),
 ('gentee','Gentee','gentee/gentee','github.com/gentee/gentee','run { Print(6*7) }','run { Print("Yo") }'),
 ('cue','CUE','cuelang.org/go','cuelang.org','"\\(6*7)"','"Yo"'),
 ('ink','Ink','thesephist/ink','github.com/thesephist/ink','out(string(6*7))',"out('Yo')"),
 ('oak','Oak','thesephist/oak','github.com/thesephist/oak','print(string(6*7))',"print('Yo')"),
 ('vida','Vida','vida-lang/vida','github.com/vida-lang/vida','print(6 * 7)','print("Yo")'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:
  end='\n' if n=='vida' else ''
  reg(n,'goteam',[n],[(a,'42'+end),(b,'Yo'+end)],url)
