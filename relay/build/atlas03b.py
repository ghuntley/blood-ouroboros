escape={n:'\\x%02X'%n for n in [*range(32),127]}
escape.update({10:'\\n',34:'\\"',35:'\\h',92:'\\\\'})
def expressions(s):
    assert s.isascii()
    return '#0 1 + 1 = 3\n#1 print("'+s.translate(escape)+'")\n#2 print("skipped")\n'
wrap={'expressions':expressions}
labels={'expressions':['Expressions','Redefinable arithmetic and program counter subset / CPython WASI']}
tests=[
 ('#0 9+10=21 #1 print(9+10) #2 print(10+9)','2119'),
 ('#0 5+4=8 #1 4=9 #2 print(5+4) #3 5+4=8 #9 print(5+9)','148'),
 ('#0 print(char(128+code(substr("abc",1))) * 3 + "!" "!")','bbb!!'),
 ('#0 print(-2^2*10+7/3)','42'),
 (expressions('a"b#c\\d\nZ\t'),'a"b#c\\d\nZ\t')]
def register(reg):
    reg('expressions','python',['-B','/tools/atlas03b/expressions.py'],tests,'esolangs.org/w/index.php?title=Expressions&oldid=91397')
