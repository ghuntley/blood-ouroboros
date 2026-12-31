from json import dumps
def cirq(s):
 return 'io.print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'cirq':cirq}
labels={'cirq':['Cirq','cirq-lang/cirq']}
def register(reg):
 reg('cirq',"teamrustgj",[],[('fun fib(n) {\n    if (n <= 1) {\n        return n;\n    }\n    return fib(n - 1) + fib(n - 2);\n}\n\nio.printn(fib(10));', '55\n'), ('io.print("Hi");', 'Hi'), ('io.print("a\\nb");', 'a\nb')],'github.com/cirq-lang/cirq')
