def kojo(s):
 assert '"""' not in s and s.endswith('\n')
 return 'print("""'+s+'""")\n'
wrap={'kojo43':kojo}
labels={'kojo43':['Kojo','Local Kojo repeat and output subset / CPython WASI']}
controls=[('var a=3\nrepeat(3) { print(a); a=a+2 }','357'),('val k=2\nrepeat(k){ repeat(2){print("a")} println("!") }','aa!\naa!\n'),('println("value="+(1+2*3))','value=7\n'),(kojo('a"b\\c\n'),'a"b\\c\n')]
def register(reg):reg('kojo43','python',['-B','/tools/pulse43a/kojo.py'],controls,'github.com/litan/kojo/blob/master/src/main/scala/net/kogics/kojo/lite/Builtins.scala')
