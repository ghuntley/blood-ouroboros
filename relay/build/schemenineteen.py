def retina(s):
 assert '¶' not in s
 return '^\n'+s.replace('$','$$').replace('*','$*').replace('\n','$n')
wrap={'retina':retina}
labels={'retina':['Retina','Local Scheme / QuickJS regex']}
def register(reg):
 reg('retina','qjs',['--std','--script','/tools/schemenineteen/retina.js'],[
 ('K`aaaaaaaa\n+`aa\na','a'),
 ('^\nhello42\n([a-z]+)([0-9]+)\n$2 $1','42 hello'),
 ('^\naBcaBc\ni`b\nx\nx','2'),
 ('^\nabc¶def¶ghi\nG`e','def')],
 'github.com/m-ender/retina')
