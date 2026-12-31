from json import dumps
def ballscript(s):
 return 'fn main()\n\tenv.print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'ballscript':ballscript}
labels={'ballscript':['BallScript','Demindiro/ballscript']}
def register(reg):
 reg('ballscript',"teamrustkj",[],[('fn main()\n\tenv.print(self.seven(6))\nfn seven(n)\n\treturn n * 7\n', '42'), ('fn main()\n\tenv.print("Hi")', 'Hi'), ('fn main()\n\tenv.print("a\\nb")', 'a\nb')],'github.com/Demindiro/ballscript')
