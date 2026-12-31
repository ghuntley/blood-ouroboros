def emit(s):
    assert s.isascii() and s.endswith('\n')
    return 'print('+repr(s[:-1])+')\n'
wrap={'mosspstf':emit}
labels={'mosspstf':['MØSS','Local MØSS by PSTF language subset / CPython WASI']}
def register(reg):
    reg('mosspstf','python',['-B','/tools/nova18b/run.py'],[
      ('fact = func(n) {\n if (n <= 1) { return 1 }\n return n * fact(n - 1)\n}\nprint(fact(5))','120\n'),
      ('n = 0\nfor (x in [2, 4, 8]) {\n n = n + x\n}\nprint(n)','14\n'),
      ('v = [3,1]\nv.append(2)\nv.sort()\nif (v.contains(2)) { print(v[-1]) } else { print(0) }','3\n'),
      ('i = 0\nwhile (i < 3) {\n print(i)\n i = i + 1\n}','0\n1\n2\n'),
      (emit('Snippet {#}\n"abc"\\\n'),'Snippet {#}\n"abc"\\\n')],'esolangs.org/w/index.php?title=M%C3%98SS&oldid=186469')
