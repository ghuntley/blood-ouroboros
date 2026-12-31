from json import dumps
def japansyc(s):
 assert s.endswith("\n")
 return '見せる('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'japansyc':japansyc}
labels={'japansyc':['Japan-SYC','japan-syc 1.5.3 / QuickJS']}
def register(reg):
 reg('japansyc','qjs',['--std','--script','/tools/teamjsiljp-japansyc.js'],[('変数 n = 6; 見せる(n * 7);','42\n'),('見せる([1,2,3][1]);','2\n')],'www.npmjs.com/package/japan-syc/v/1.5.3')
