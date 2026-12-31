def wrap_jungle(s):
 assert s.isascii()
 return 'write_char "'+s.translate({34:'\\x22',92:'\\x5c',10:'\\n',13:'\\r',9:'\\t'})+'";\n'
wrap={'jungle':wrap_jungle}
labels={'jungle':['Jungle','Jungle binary tree VM subset / CPython WASI']}
def register(reg):
 reg('jungle','python',['-B','/tools/comet31c/jungle.py'],[
 ('assign 6; transfer acc left; write_int acc; left (mul 7; return_with acc;)','42'),
 ('assign 2147483647; inc; write_int acc;','-2147483648'),
 ('goto left; left (write_char 65; goto sibling;) right(write_char 66;)','AB'),
 ('push "cat"; pop; write_char acc; pop; write_char acc; pop; write_char acc;','cat'),
 ('assign 3; transfer acc right; right (write_int acc; dec; again if_positive;)','321'),
 (wrap_jungle('a"\\\n\tZ'),'a"\\\n\tZ')],
 'esolangs.org/wiki/Jungle')
