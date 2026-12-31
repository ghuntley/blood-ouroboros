from json import dumps as q
wrap={
 'magpie':lambda s:'print('+q(s)+')',
 'rye':lambda s:'x: '+q(s)+' x',
 'elvish':lambda s:"print '"+s.replace("'","''")+"'",
 'goby':lambda s:'print('+q(s)+')',
 'gad':lambda s:'return '+q(s),
 'elk':lambda s:'print('+q(s).replace('#',r'\#')+')'
}
rows=[
 ('magpie','Magpie','haifenghuang/magpie','print(6 * 7)','print("Yo")'),
 ('rye','Rye','refaktor/rye','6 * 7','x: "Yo" x'),
 ('elvish','Elvish','src.elv.sh','var x = 42; print $x','print Y o'),
 ('goby','Goby','goby-lang/goby','print(6 * 7)','print("Yo")'),
 ('elk','Elk','elk-language/elk','print(6 * 7)','print("Yo")')
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:
  vm='goteamelk' if n=='elk' else 'goteammagpie' if n=='magpie' else 'goteamb'
  reg(n,vm,[n]+(['/tools/goby'] if n=='goby' else []),[(a,'42'),(b,'Y o' if n=='elvish' else 'Yo')],url if n=='elvish' else 'github.com/'+url)
