from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
wrap={'rustscript':lambda s:'print("{}", '+q(s)+');','skillet':q}
labels={'rustscript':['RustScript','pd-vm'],'skillet':['Skillet','skillet']}
def register(reg):
 reg('rustscript','teamrustbs',['rustscript'],[('print("{}", 6*7);','42'),('print("{}", "A\\"B");','A"B')],'github.com/rustscript-lang/rustscript')
 reg('skillet','teamrustbs',['skillet'],[('6 * 7','42'),('UPPER("ab")','AB')],'github.com/zenbakiak/skillet')
