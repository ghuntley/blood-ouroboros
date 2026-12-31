from json import dumps as q
def line(s):
 assert s.endswith('\n')
 return q(s[:-1],ensure_ascii=False)
def calcium(s):
 return '[[1, [], "#", "0_21"],[1, [], "expr", ["call", ["var", "print"], ['+line(s)+']]],[1, [], "end"]]\n'
def forthic(s):
 assert "'''" not in s
 return ": MSG '''"+s.replace(chr(92),chr(92)*2)+"''' ; MSG"
wrap={
 'soft':lambda s:'say '+line(s)+'\n',
 'mimo':lambda s:'show '+line(s)+'\n',
 'teak':lambda s:'println('+line(s)+')\n',
 'hxs':lambda s:'print('+line(s)+');\n',
 'calcium':calcium,
 'forthic':forthic,
}
rows=[
 ('soft','Soft','@gcu/soft','gentropic/auditable/tree/main/ext/soft',('say 6 * 7','42\n'),('set x to "AB"\nsay x & "C"','ABC\n')),
 ('mimo','Mimo','mimo-lang','bethropolis/mimo',('show * 6 7','42\n'),('set x 4\nshow + x 3','7\n')),
 ('teak','Teak','@teaklang/teak','asad-awadia/teak-lang',('println(6 * 7)','42\n'),('val x = 4\nprintln(x + 3)','7\n')),
 ('hxs','hxs','hxs','huang2002/hxs',('print(6 * 7);','42\n'),('x = 6; print(x+1);','7\n')),
 ('calcium','Calcium','calcium-lang','0xCAF2/calcium-lang',('[[1,[],"#","0_21"],[1,[],"expr",["call",["var","print"],[["*",6,7]]]],[1,[],"end"]]','42\n'),(calcium('hello\n'),'hello\n')),
 ('forthic','Forthic','@forthix/forthic','forthix/forthic-ts',('6 7 *','42'),(': X "hello" ; X','hello')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'qjs',['--std','--script','/tools/teamjsc-'+n+'.js'],[a,b],'github.com/'+url)
