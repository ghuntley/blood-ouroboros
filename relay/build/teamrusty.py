from json import dumps as q
D='__INSERT_TABLE__'
def emit(c):return f'Set 0 *{ord(c)}\nOutput 0\n'
class Generated(str):
 def __new__(cls,s):
  assert s.count(D)==1
  item=str.__new__(cls,D.join(''.join(map(emit,part)) for part in s.split(D))+'Halt')
  item.target=s
  return item
def goose(item):
 alphabet=''.join(sorted(set(item.target+'0123456789abcdefX')))
 return 'let a={}\nfor c in '+q(alphabet,ensure_ascii=False).replace('$',chr(92)+'x24')+'\n a[c]="Set 0 *"+c.charCodeAt(0)+"\\nOutput 0\\n"\nend\nlet t=[]\nfor c in '+q(item.target,ensure_ascii=False).replace('$',chr(92)+'x24')+'\n t.push(a[c])\nend\nprint(t.join("")+"Halt")'
wrap=dict(jumpless_language=Generated,goose=goose)
labels={'jumpless_language':['Jumpless Language','Ouroboros Rust']}
def register(reg):
 reg('jumpless_language','teamrusty',['jumpless_language'],[('Set 0 *65\nOutput 0\nHalt','A'),('Argument 1 *2 +1\nSet 0 *65\nOutput 0\nHalt','B')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/jumpless_language')
