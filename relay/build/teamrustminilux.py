from json import dumps
def minilux(s):
 assert s.endswith('\n') and '\\n' not in s and '\\t' not in s
 return 'printf('+dumps(s,ensure_ascii=False)+')\n'
wrap={'minilux':minilux}
labels={'minilux':['Minilux','minilux-org/minilux']}
def register(reg):
 reg('minilux','teamrustminilux',[],[('$a = 6\nprintf($a * 7)','42\n'),('$a = [1, 3, 6]\nprintf(len($a))','3\n'),(minilux('a"b\nc\n'),'a"b\nc\n')],'github.com/minilux-org/minilux')
