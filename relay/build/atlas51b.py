def joss(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return 'Type "'+s[:-1]+'".\n'
def kamby(s):
    assert s.endswith('\n') and '\\' not in s
    return 'print("' + ('" '+chr(39)+'"'+chr(39)+' "').join(s[:-1].split('"'))+'")\n'
wrap={'joss':joss}
labels={'joss':['JOSS','JOSS direct and numbered statement subset / CPython WASI']}
controls=[('Set X=5.\nType "Yes" if X=5.\nType "No" if X=6.\n','Yes\n'),('1.1 Type X.\nDo part 1 for X=1(2)5.\n','1\n3\n5\n'),('Set A=2^3.\nType A+4.\n','12\n'),('Type "Hello, Wikipedia!" for i=1(2)4.\n','Hello, Wikipedia!\nHello, Wikipedia!\n')]
def register(reg):
    reg('joss','python',['-B','/tools/atlas51b/main.py'],controls,'en.wikipedia.org/w/index.php?title=JOSS&oldid=1375165514')
