import json
q=json.dumps
wrap={
 'gluon':lambda s:'let item = r###"'+s+'"### in item',
 'corn':lambda s:'let { $item = '+q(s).replace('$','\\$')+' } in { out = $item }',
 'fend':lambda s:q(s)+' + ""',
 'duckscript':lambda s:'echo '+q(s[:-1])+'\n' if s.endswith('\n') else None,
}
rows=[
 ('gluon','Gluon','gluon','gluon-lang.org/',('let id x = x in id "yes"','yes'),('if False then "yes" else "no"','no')),
 ('corn','Corn','libcorn','cornlang.dev/',('let { $xx = "ok" } in { out = $xx }','ok'),('let { $xx = "you" } in { out = "Hey $xx!" }','Hey you!')),
 ('fend','Fend','fend-core','github.com/printfn/fend',('6*7','42'),('"abc" + "def"','abcdef')),
 ('duckscript','Duckscript','duckscript / three commands','github.com/sagiegurari/duckscript',('x = set hello\necho ${x}','hello\n'),('x = concat a b\necho ${x} ok','ab ok\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrust',[n],[a,b],url)
