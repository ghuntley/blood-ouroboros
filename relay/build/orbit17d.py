import re
def enilkode(s):
    assert s.endswith('\n') and '\r' not in s
    chunks=[x.replace('"',"'q").replace('\n',"'l") for x in re.split(r"'(?=[A-Za-z])",s[:-1])]
    return 'print("'+("\" _ '' _ \"").join(chunks)+'")\n'
labels={'enilkode':['EnilKode','enilKoder / CPython WASI']}
wrap={'enilkode':enilkode}
def register(reg):
    reg('enilkode','python',['-B','/tools/orbit17d/main.py'],[
        ('setVar("exVar", 5)\nprint($exVar)','5\n'),
        ('setVar("n", 15)\nprint(branch($n\\3 = 0, branch($n\\5 = 0, "FizzBuzz", "Fizz"), "Other"))','FizzBuzz\n'),
        ('setVar("my name", 101010:2)\nprint("n=" _ getVar("my name"))','n=42\n'),
        (enilkode('x "hi"\n'),'x "hi"\n')
    ],'esolangs.org/w/index.php?title=EnilKode&oldid=78728')
