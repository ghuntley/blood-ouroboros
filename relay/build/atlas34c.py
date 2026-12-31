def bubblelang(s):
    assert s.endswith('\n') and '\\' not in s
    return 'var message = "'+s[:-1].replace('"',r'\Q').replace('\n',r'\n')+'"\nprint(message)\n'
wrap={'bubblelang':bubblelang}
labels={'bubblelang':['BubbleLang','Original scalar BubbleLang subset / Python WASI']}
tests=[('var x: int\nx = int("42")\nprint(x + 1)\n','43\n'),('var x = 3\nwhile x > 0:\n    print(x, end="!")\n    x = x - 1\n','3!2!1!'),('var a = 6\nif a % 2 == 0:\n    print("\\Qok\\Q")\n','"ok"\n')]
def register(reg):
    reg('bubblelang','python',['-B','/tools/atlas34c/bubblelang.py'],tests,'esolangs.org/w/index.php?title=BubbleLang&oldid=145136')
