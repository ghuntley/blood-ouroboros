def pikolang(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '#' not in s and "'" not in s
 return "#'"+s[:-1]+"'&;\n"
wrap={'pikolang':pikolang}
labels={'pikolang':['PIKOlang','Two-dimensional pointer machine / CPython WASI']}
def register(reg):
 reg('pikolang','python',['-B','/tools/nova12b/main.py'],[
 ('#6*7;','42\n'),('#"abc"~&;','cab\n'),
 ('#4?=4?9;\n     5\n     ;','9\n'),
 ('#4?=3?9;\n     5\n     ;','5\n'),
 (pikolang('a "b"\n'),'a "b"\n')
 ],'esolangs.org/w/index.php?title=PIKOlang&oldid=151007')
