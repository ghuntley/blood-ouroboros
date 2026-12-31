head='import from "faber:console"\n'
def main(body):return head+'main {\n'+body+'\n}\n'
def encode(s):
 assert '»' not in s and '«' not in s and '\r' not in s and '\x00' not in s
 lines=s.split('\n')
 return main('\n'.join('console.out ⇇ "§'+('\\n' if i+1<len(lines) else '')+'"(«'+line+'»)' for i,line in enumerate(lines) if line or i+1<len(lines)))
labels={'faber':['Faber','Local typed Faber console subset / CPython WASI']}
wrap={'faber':encode}
controls=[
(main('let i32 n ← -7 / 2\nconsole.out ⇇ "result=§"(n)'),'result=-4'),
(head+'fn product(i32 a, i32 b) → i32 { return a * b }\nmain { console.out ⇇ "§"(product(7, 6)) }','42'),
(main('let bool b ← 4 ≺ 5\nlet string s ← "yes"\nconsole.out ⇇ "§"(when b then s.uppercase() else "no")'),'YES'),
(main('console.out ⇇ "§ §"(2+3*4, (2+3)*4)'),'14 20'),
(encode('Hi "there"\\0\n\nnext'),'Hi "there"\\0\n\nnext')]
def register(reg):
 reg('faber','python',['-B','/tools/atlas36c/main.py'],controls,'github.com/faberlang/faber/tree/e7f4a018f760d5183d167968b3085743bc7f1ba1')
