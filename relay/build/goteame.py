from json import dumps as q
def raw(s):
 assert chr(96) not in s
 return chr(96)+s+chr(96)
def dq(s):
 assert '"' not in s
 return '"'+s+'"'
def sq(s):
 assert "'" not in s
 return "'"+s+"'"
wrap={
 'aria':lambda s:'print('+raw(s)+')',
 'kavun':lambda s:'['+raw(s)+'].map(x => x)[0]',
 'ecal':lambda s:'r'+sq(s),
 'ecla':lambda s:'import "console";console.print('+q(s)+');',
 'pangaea':lambda s:raw(s)+'.print',
 'wdte':lambda s:q(s)+';',
 'gscript':lambda s:dq(s)+';',
 'kolon':lambda s:'fun: main() { print('+dq(s)+'); }',
 'xquery':lambda s:"let $p := '"+s.replace('&','&amp;').replace("'","''").replace('"','&quot;')+"' return $p",
 'rive':lambda s:'! var slash = \\\n+ *\n- '+s.replace('\\n','<bot slash>n').replace('\\s','<bot slash>s').replace('\\#','<bot slash>#'),
}
rows=[
 ('aria','Aria','fadion/aria',('print(6*7)','42'),('print(' + raw('hello') + ')','hello')),
 ('kavun','Kavun','jokruger/kavun',('[6].map(x => x*7)[0]','42'),('"a"+"b"','ab')),
 ('ecal','ECAL','krotik/ecal',('6*7','42'),('r"hello"','hello')),
 ('ecla','Ecla','Eclalang/Ecla',('import "console";console.print(6*7);','42'),('import "console";console.print("Hello");','Hello')),
 ('pangaea','Pangaea','Syuparn/pangaea',('(6*7).print','42'),('"abc".puts','abc\n')),
 ('wdte','WDTE','DeedleFake/wdte',('* 6 7;','42'),("'Hello';",'Hello')),
 ('gscript','GScript','crossoverJie/gscript',('6*7;','42'),('"abc";','abc')),
 ('kolon','Kolon','KhushPatibandha/Kolon',('fun: main() { print(6*7); }','42'),('fun: main() { print("Hi"); }','Hi')),
 ('rive','RiveScript','aichaos/rivescript-go',('+ *\n- <set x=Hello><get x>','Hello'),('+ *\n- {uppercase}abc{/uppercase}','ABC')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteame'+n,[],[a,b],'github.com/'+url)
