from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
wrap={
 'genz':lambda s:'yap('+q(lf(s))+')\n',
 'luar':lambda s:'print('+q(lf(s))+')\n',
 'dash':lambda s:'print("'+lf(s)+'")\n',
 'robinpath':lambda s:'say '+q(lf(s))+'\n',
 'rhue':lambda s:'local x = '+q(s)+'; return x',
  'finx':lambda s:"'"+s+"' + ''",
  'krab':lambda s:"'"+s+"'" ,
 'mira':lambda s:q(s),
 'rils':lambda s:'let x = '+q(s)+'; x',
}
rows=[
 ('genz','GenZ','genz-lang','programmersd21/genz-lang',('yap(6 * 7)','42\n'),('let him cook x = "hi"\nyapping(x)','hi\n')),
 ('luar','LUAR','luar_lang','thekingofspace/Luar',('print(6 * 7)','42\n'),('class A { public function hi() return 9 + 8 end } print(A():hi())','17\n')),
 ('dash','Dash','dash-lang','Pjdur/dash-lang',('print(6 * 7)','42\n'),('print("hi")','hi\n')),
 ('robinpath','RobinPath','robinpath','wiredwp/robinpath-rs',('say "hi" "!"','hi!\n'),('set $x = "hi"\nsay $x','hi\n')),
 ('rhue','Rhue','rhue','rhuelang/rhue',('return 6 * 7','42'),('local x = if 6 * 7 == 42 then "yes" else "no"\nreturn x','yes')),
 ('finx','Finx','finx','programordie2/finx',('6 * 7','42'),('"a" + "b"','ab')),
 ('krab','Krab','krab','tAtomDev/krab',('6 * 7','42'),('"hi"','hi')),
 ('mira','MiraScript','mirascript','CloudPSS/MiraScript',('"hello"','hello'),("'$(6 * 7)'","42")),
 ('rils','Rils','rils','rils-lang/rils',('let x = "hi"; x','hi'),('if true { "a" } else { "b" }','a')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustd',[n],[a,b],'github.com/'+url)
