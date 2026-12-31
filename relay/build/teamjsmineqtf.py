import json
def strand(s):
 assert s.endswith('\n') and not any(c in s for c in '\b\f')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'strand':strand}
labels={'strand':['Strand','flogvit/strand / QuickJS']}
tests=[('print (let x = 21 in intToText (x * 2))','42\n'),('print ("red" ++ "fox")','redfox\n')]
def register(reg):
 reg('strand','qjs',['--std','--script','/tools/teamjsmineqtf-strand.js'],tests,'github.com/flogvit/strand/tree/79cc222bd17d3ff32467bd583fb532681ee266c3')
