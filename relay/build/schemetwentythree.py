def matl(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
 return "'"+s[:-1].replace("'","''")+"'\n"
wrap={'matl':matl}
labels={'matl':['MATL','Local Scheme / BiwaScheme']}
def register(reg):
 reg('matl','qjs',['--std','--script','/tools/schemetwentythree/matl.js'],[
 ('6 7*','42\n'),('1t6 2-:"yy+','1\n1\n2\n3\n5\n8\n'),('4:','1 2 3 4\n'),
 ("'Frog''s pond'","Frog's pond\n"),('8 7y-','8\n-1\n')],
 'github.com/lmendo/MATL')
