def totemscript(s):
 assert s.endswith('\n') and '"' not in s and not s.endswith('\\\n')
 return 'print("'+s[:-1]+'");\n'
wrap={'totemscript':totemscript}
labels={'totemscript':['TotemScript','tdsmale/TotemScript']}
def register(reg):
 reg('totemscript','cmorptotemscript',[],[('var x = 5; print(x + 3);\n','8\n'),('print(6 * 7);\n','42\n'),('print("abc" + "def");\n','abcdef\n'),(totemscript("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/tdsmale/TotemScript')
