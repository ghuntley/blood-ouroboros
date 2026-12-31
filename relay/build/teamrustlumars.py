import json
def lumars(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'lumars':lumars}
labels={'lumars':['Luma (Schuman)','luma-lang 1.0.0 / Rust bytecode VM']}
def register(reg):
 reg('lumars','teamrustlumars',[],[('def twice(x: number) -> number:\n    return x*2\nprint(twice(21))','42\n'),('let i: number = 2\nwhile i < 9:\n    i = i + 3\nprint(i)','11\n'),('import text\nprint(text.upper("Hi!"))','HI!\n')],'github.com/sschuman/luma')
