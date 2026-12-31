import json
def yoptascript(s):
 assert s.endswith('\n')
 return 'красноглазое.чмо('+json.dumps(s[:-1],ensure_ascii=False)+') нахуй\n'
wrap={'yoptascript':yoptascript}
labels={'yoptascript':['YoptaScript','yopta 2.0.6 / QuickJS (JavaScript dialect)']}
examples=[('участковый x внатуре 6 нахуй красноглазое.чмо(x * 7) нахуй','42\n'),('йопта square(x) жЫотвечаю x * x нахуйесть красноглазое.чмо(square(8)) нахуй','64\n')]
def register(reg):
 reg('yoptascript','qjs',['--std','--script','/tools/teamjsmineuzq-yoptascript.js'],examples,'github.com/samgozman/YoptaScript')
