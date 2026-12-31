def encode(s):
    return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"o'
wrap={'yourlang':encode}
labels={'yourlang':['Yourlang','Yourlang golfing stack VM with lists, variables and routines / CPython WASI']}
controls=[
 ('50 2 +','52'),
 ('[1 2 + 3 4 *]p 5 6 [+]o','[3, 12]\n[11]'),
 ('6 .=n e=square :*} .$n e$square o','36'),
 ('"ha" 3 *p 3 5 \\-o','hahaha\n2'),
 (encode('a\n"\\'),'a\n"\\')]
def register(reg):
 reg('yourlang','python',['-B','/tools/pulse34a/run.py'],controls,'esolangs.org/w/index.php?title=Yourlang&oldid=191822')
