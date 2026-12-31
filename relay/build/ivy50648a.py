import json
D='__INSERT_TABLE__'
def emit(s):
 assert s.endswith('\n')
 left,right=s[:-1].split(D)
 def compress(text):
  digits='0123456789abcdef\n'
  return ''.join('ghijklmnopqrstuvw'[digits.index(chr(int(v)))] for v in text.split('.') if v)
 x='def main() -> None:\n    x = "'+compress(left)+D+compress(right)+'"\n'
 for a,b in zip('0123456789abcdefX','GHIJKLMNOPQRSTUVW'):
  x+='    x = x.replace("'+a+'", "'+b+'")\n'
 for a,b in zip('0123456789abcdefX','GHIJKLMNOPQRSTUVW'):
  x+='    x = x.replace("'+b+'", "'+table(a,'smellivy')+'")\n'
 for a,b in zip('0123456789abcdef\n','ghijklmnopqrstuvw'):
  x+='    x = x.replace("'+b+'", "'+str(ord(a))+'.")\n'
 return x+'    print(x)\n'
def table(data,name):
 h=data.encode().hex()
 if name=='hexzeroivy':return h
 return h.translate({ord(c):str(ord(c))+'.' for c in '0123456789abcdef'})
wrap={'torchivy':emit}
labels={'torchivy':['torchscript','TorchScript typed scalar statements and string replacement subset / QuickJS']}
def register(reg):
 reg('torchivy','qjs',['--std','--script','/tools/ivy50648a.js'],controls,'github.com/pytorch/pytorch/blob/v2.4.0/torch/csrc/jit/runtime/register_prim_ops.cpp')
controls=[('def main() -> None:\n    v = 6 * 7\n    print(v)\n', '42\n'), ('def main() -> None:\n    print("abcabc".replace("a", "xy"))\n', 'xybcxybc\n'), ('def main() -> None:\n    print("red" + "fox")\n', 'redfox\n')]
negative='def main() -> None:\n    print(z)\n'
