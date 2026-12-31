import json
q=json.dumps
def adder(s):
 assert '\n' not in s
 return 'print("'+s.replace('"',"\"+'\"'+\"")+'")' 
def shen(s):
 expr='""'
 for piece in reversed(s.split('"')):
  expr='(cn "'+piece+'" '+expr+')' if expr=='""' else '(cn "'+piece+'" (cn (n->string 34) '+expr+'))'
 return expr
def mo(s):
 assert s.endswith('\n')
 return 'import P "mo:\\u{26d4}"; P.debugPrint('+q(s[:-1])+')'
wrap={
 'kal':lambda s:'std.out.puts '+q(s),
 'movejs':lambda s:'std.out.puts '+q(s)+'\n',
 'adder':adder,
 'shen':shen,
 'lispy':lambda s:'(std.out.puts '+q(s)+')',
 'jisp':lambda s:'(std.out.puts '+q(s)+')',
 'motoko':mo,
 'jsonquery':lambda s:q(s)+' + ""',
}
rows=[
 ('kal','Kal','kal','rzimmerman/kal',('print 6 * 7','42\n'),('x = 3\nprint x + 7','10\n')),
 ('movejs','Move (rsms)','move','rsms/move',('double = ^(x){ x*2 }; print double(21)','42\n'),('print "a" + "b"','ab\n')),
 ('lispy','LispyScript','lispyscript','santoshrajan/lispyscript',('(print (* 6 7))','42\n'),('(std.out.puts (+ "a" "b"))','ab')),
 ('jisp','Jisp','jisp','Mitranim/jisp',('(print (* 6 7))','42\n'),('(std.out.puts (+ "a" "b"))','ab')),
 ('adder','AdderScript','adder-script','RonenNess/adder',('print(6*7)','42'),('x = 5\nprint(x+4)','9')),
 ('shen','Shen','ShenScript','rkoeninger/ShenScript',('(cn "he" "llo")','hello'),('(+ 6 7)','13')),
 ('motoko','Motoko','node-motoko','caffeinelabs/node-motoko',('import P "mo:\\u{26d4}"; P.debugPrint(debug_show(6*7))','42\n'),('import P "mo:\\u{26d4}"; P.debugPrint("a"#"b")','ab\n')),
 ('jsonquery','JSON Query','@jsonquerylang/jsonquery','jsonquerylang/jsonquery',('6 * 7','42'),('"a" + "b"','ab')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:
    filename='move' if n=='movejs' else n
    reg(n,'qjs',['--std','--script','/tools/teamjs'+filename+'.js'],[a,b],'github.com/'+url)
