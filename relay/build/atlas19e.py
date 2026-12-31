def antiarray(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '}"' not in s and '"{' not in s and r'\n' not in s
 return 'print "{'+s[:-1]+'}"\n'
wrap={'antiarray':antiarray}
labels={'antiarray':['Anti-Array','Original computed-name interpreter / CPython WASI']}
def register(reg):
 reg('antiarray','python',['-B','/tools/atlas19e/main.py'],[
 ('total = 1\nloop x = 1 | x < 6 | x ++ |\ntotal *= x\n}\nprint total','120\n'),
 ('name = "{var}"\nx = 3\n( asCode ( name + x ) ) = 42\nprint var3\nprint ( asCode ( name + 3 ) )','42\n42\n'),
 ('if ( 2 + 3 * 4 == 20 )\nprint "{left to right}"\n}','left to right\n'),
 (antiarray('abc | 123\n'),'abc | 123\n')
 ],'esolangs.org/w/index.php?title=Anti-Array&oldid=75379')
