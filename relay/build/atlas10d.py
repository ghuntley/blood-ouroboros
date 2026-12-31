def ans(s):
 assert s.isascii()
 forms={'"':'$+*842','\\':'$+*99+92','\n':'Nl','\r':'$+76','\t':'$9','~':'$**673'}
 return '$"'+''.join(('"'+forms[c]+'$"') if c in forms else c for c in s)+'"\n'
wrap={'ans':ans}
labels={'ans':['Ans','Independent Ans prefix interpreter subset / CPython WASI']}
def register(reg):
 reg('ans','python',['-B','/tools/atlas10d/ans.py'],[
 ('#+*4*252','42'),
 ('Set _n 4 While `>_n0 `B#_nS_n-_n1','4321'),
 ('#Listsize Listconcat "ab" "xyz"','5'),
 ('Ifelse = * 2 3 6 `$"yes" `$"no"','yes'),
 (ans('a"b\nc\\~d\n'),'a"b\nc\\~d\n')],'esolangs.org/w/index.php?title=Ans&oldid=52720')
