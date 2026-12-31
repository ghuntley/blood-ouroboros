D='__INSERT_TABLE__'
def table(s):return s
def literal(s):
 assert s.isascii()
 body=s.translate({i:'&#%d;'%i for i in range(128) if i<32 or chr(i) in '&<>"\'[]\\'})
 return '<expression tag="String.String" Value="'+body+'"/>'
def operation(name,*children):
 return '<expression tag="String.'+name+'">'+''.join(children)+'</expression>'
def script(t):
 return '<expression tag="Formulae.Script" Modules="org.formulae.text.string"><expression tag="Formulae.Script.Row" type="0">'+t+'</expression></expression>\n'
def emit(s):
 a,b=s[:2],s[2:]
 if D in s and D not in b:a,b='',s
 return script(operation("Concatenation",operation("Reverse",literal(a[::-1])),literal(b)))
wrap={'formulae15':emit}
prior={}
labels={'formulae15':['Fōrmulæ','XML string expression reduction, textual result / C WASI']}
def register(reg):
 reg('formulae15','sky58015c',[],[(script(operation('Uppercase',literal('aA!'))),'AA!'),(script(operation('Reverse',literal('ab!'))),'!ba'),(script(operation('Concatenation',literal('1'),operation('Lowercase',literal('ABC')))),'1abc'),(script(operation('Trim',literal('   Notes \t'))),'Notes')],'formulae.org/packages/org.formulae.text.string/reduction.js')
