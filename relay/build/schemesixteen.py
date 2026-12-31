def strvar(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('\\','\\x5c').replace('"','\\"').replace('\r','\\r').replace('\n','\\n')+'";\n'
wrap={'strvar':strvar}
labels={'strvar':['Strvar','Local Scheme / BiwaScheme']}
def register(reg):
 reg('strvar','qjs',['--std','--script','/tools/schemesixteen/strvar.js'],[
 ('one = "1";\ntwo = "one 2";\nthree = "two 3";\n"three";','1 2 3\n'),
 ('a = "b";\nb = "c";\n"a";','c\n'),
 ('b = "x";\na = "b";\nb = "y";\n"a";','x\n'),
 ('my var = "\\x41"; # ok\n"myvar#\\tmyvar";','A#\tA\n')],
 'esolangs.org/wiki/Strvar')
