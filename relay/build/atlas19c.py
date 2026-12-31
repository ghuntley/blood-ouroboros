def sul(s):
 assert s.endswith('\n') and "'" not in s and '"' not in s and '//' not in s and '/*' not in s
 return "(println,'"+s[:-1]+"')\n"
wrap={'sul':sul}
labels={'sul':['SUL','Original SUL v2 evaluator / CPython WASI']}
def register(reg):
 reg('sul','python',['-B','/tools/atlas19c/main.py'],[
 ("""(block, (setVar,'x','0'), (countedLoop,'3',(block,(incrVar,'x'), (println,(strConcat,'N',(getVar,'x'))))))""",'N1\nN2\nN3\n'),
 ("""(println,(mult,(add,'3','4'),(decr,'7',(ignored))))""",'42\n'),
 ("""(block,(setVar,'x','9'),(thrice,(incrVar,'x')),(println,(getVar,'x')))""",'12\n'),
 ("""(print/*comment*/ln, 'a/*x*/b')""",'ab\n'),
 (sul('Hi ⠿\n'),'Hi ⠿\n')
 ],'esolangs.org/w/index.php?title=SUL&oldid=76666')
