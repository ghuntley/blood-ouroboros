import json
def emit(s):
 assert s.endswith('\n')
 return 'NEURON { SUFFIX output } INITIAL { printf("%s", '+json.dumps(s)+') }\n'
wrap={'nmodl48':emit}
labels={'nmodl48':['NMODL','Mechanism parameters and initial block arithmetic subset / QuickJS']}
def register(reg):
 reg('nmodl48','qjs',['--std','--script','/tools/arc49748b.js'],controls,'www.neuronsimulator.org/en/9.0.1/nmodl/transpiler/language.html')
controls=[('NEURON { SUFFIX sample } PARAMETER { a=3 } INITIAL { LOCAL x x=a*a printf("%g",x) }', '9'), ('NEURON { SUFFIX sample } INITIAL { printf("%s %g", "sqrt",sqrt(16)) }', 'sqrt 4'), ('NEURON { SUFFIX sample } INITIAL { LOCAL y y=exp(0) printf("%g%%",y*100) }', '100%')]
negative='NEURON { SUFFIX sample } INITIAL { printf("%g",missing) }'
