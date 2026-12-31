def human(s):
    assert s.endswith('\n') and 'Note:' not in s and '\r' not in s
    return ''.join(('Say '+v+'\n' if v else '')+'Go to the next line\n' for v in s[:-1].split('\n'))
wrap={'humantextlang':human}
labels={'humantextlang':['Human textlang','English number, variable and conditional interpreter / Python WASI']}
samples=[('Make a variable that is A and set it to five\nIf A is equal to five:Set A to tenend\nSay A','ten'),('Say sixty-five as a letter\nSay The number 17','Aseventeen'),('Make a variable that is X and set it to two\nIf X is less then five:Say smallend','small'),(human('hello world\n'),'hello world\n')]
bad=['Set Y to three','Say one hundred as a letter','If A is equal to A:Say a']
def register(reg):
    reg('humantextlang','python',['-B','/tools/pulse51b/humantextlang.py'],samples,'esolangs.org/w/index.php?title=Human_textlang&oldid=124431')
