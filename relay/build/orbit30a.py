def encode(s):
 # NQP q strings escape only the delimiter and backslash.
 q=lambda t:"'"+t.replace('\\','\\\\').replace("'","\\'")+"'"
 marker=next((c for c in "~^|!%#@&" if c not in s),None)
 if marker and '\\' in s:
  return 'my $t := '+q(s.replace('\\',marker))+';\nnqp::print(nqp::join('+q('\\')+',nqp::split('+q(marker)+',$t)));\n'
 return 'my $t := '+q(s)+';\nnqp::print($t);\n'
wrap={'nqp':encode}
labels={'nqp':['NQP','NQP lexical bindings and primitive string ops / CPython WASI']}
controls=[("my $word := 'efg'; nqp::say(nqp::uc(nqp::flip($word)));",'GFE\n'),("nqp::print(nqp::join('-',nqp::split(':','red:blue')));",'red-blue'),("nqp::say(nqp::concat(nqp::substr('abcde',1,3),'!'));",'bcd!\n'),(encode("X\\y'z\n\\\n"),"X\\y'z\n\\\n")]
def register(reg):
 reg('nqp','python',['-B','/tools/orbit30a.py'],controls,'github.com/Raku/nqp/tree/9bb9851f25b22f5d2864eeb5a161ed7393325616')
