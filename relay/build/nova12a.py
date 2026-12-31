def neoff(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '//' not in s and s[:-1].rstrip()==s[:-1]
 return 'Display Text '+s
wrap={'neoff':neoff}
labels={'neoff':['Neoff','Travel stack and byte RAM interpreter / CPython WASI']}
def register(reg):
 reg('neoff','python',['-B','/tools/nova12a/main.py'],[
 ('Set Number 65\nPoke Number 1\nSet Address 0\nInc\nDisplay Address 1','B'),
 ('Push done\nPush skip\nDelete\nTravel\nPoint skip\nDisplay Text bad\nPoint done\nDisplay Number 42','42\n'),
 ('Set Number 255\nInc\nIf Number 1\nDisplay Text bad\nIf Number 0\nDisplay Text wrap','wrap\n'),
 ('Display Text one\nDisplay Text skipped\nComefrm Number 2\nDisplay Text three','one\nthree\n'),
 (neoff('abc "d"\n'),'abc "d"\n')
 ],'esolangs.org/w/index.php?title=Neoff&oldid=136376')
