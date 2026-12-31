from json import dumps
def lsxlang(s):
 assert s.endswith('\n')
 return 'component Relay { render { return '+dumps(s[:-1],ensure_ascii=False)+'; } } console.log(Relay());\n'
wrap={'lsxlang':lsxlang}
labels={'lsxlang':['LSX','lsx-lang 0.2.1 / QuickJS']}
def register(reg):
 reg('lsxlang','qjs',['--std','--script','/tools/teamjsiljc-lsxlang.js'],[('fn times(x){return x * 7;} console.log(times(6));','42\n'),('component Greeting { render {return "Hi";} } console.log(Greeting());','Hi\n')],'github.com/lsx-lang/lsx/tree/2b5cfd454b9971fd4746c836724e487294358b6f')
