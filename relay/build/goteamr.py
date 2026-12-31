from json import dumps
from goteamn import tick
def q(s):return dumps(s,ensure_ascii=False)
wrap={
 'yoru':lambda s:'print('+q(s)+')',
 'mellifera':lambda s:'print('+tick(s)+');',
 'undalang':lambda s:'print('+q(s).replace('${','\\${')+')',
 'weft':lambda s:'fn main { print('+tick(s)+') }',
 'vertex':lambda s:'import { fmt "std/fmt" } fn main(): int { fmt.Print('+q(s)+'); return 0;}',
 'jennifer':lambda s:'use io; io.printf("%s",'+q(s).replace('{','\\{').replace('}','\\}')+');',
}
rows=[
 ('yoru','Yoru','adriangitvitz/yoru',('fn double(n: Int) -> Int { return n*2 }\nprintln(double(21))','42\n')),
 ('mellifera','Mellifera','ashn-dot-dev/mellifera',('let x=6;println(x*7);','42\n')),
 ('undalang','Undalang','hhamaj/undalang',('let mut n = 40\nn = n + 2\nprintln(n)','42\n')),
 ('weft','Weft','loreste32/weft',('fn main { println(6*7) }','42\n')),
 ('vertex','Vertex','HolliShake/vertex',('import { fmt "std/fmt" } fn main(): int { fmt.Println(6*7);return 0;}','42\n')),
 ('jennifer','Jennifer','jennifer-language/jennifer',('use io; io.printf("%d",6*7);','42')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamr'+n,[],[a,(wrap[n]('abc'),'abc')],'github.com/'+url)
