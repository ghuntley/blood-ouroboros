def ubaidpro(s):
 assert s.endswith('\n') and '"' not in s
 return 'let message = "'+s[:-1]+'" print(message)\n'
wrap={'ubaidpro':ubaidpro}
labels={'ubaidpro':['Ubaid-Pro','ubaid-pro 1.0.0 / QuickJS']}
examples=[('let x = 42\nlet y = x\nlet x = 17\nprint(y)\nprint(x)\n','42\n17\n'),('let who = "Ada"\nlet title = "Countess"\nprint(title)\nprint(who)\n','Countess\nAda\n')]
def register(reg):
 reg('ubaidpro','qjs',['--std','--script','/tools/teamjsmineuzk-ubaidpro.js'],examples,'registry.npmjs.org/ubaid-pro/1.0.0')
