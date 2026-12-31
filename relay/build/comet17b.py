import json
def program(body,pure=''):
    return pure+'ar Base[IO] display : {} --> {} = ~'+body+' putLine\nar InputOutput main : {} --> {} = io(display)\n'
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return program(json.dumps(s[:-1]).replace('{',r'\{').replace(r'\u007f',r'\127\&'))
wrap={'lawvere':encode}
labels={'lawvere':['Lawvere','Lawvere arrow composition and IO subset / CPython WASI']}
controls=[
(program('(40 incr incr show)'), '42\n'),
(program('(6 square show)','ar square : Int --> Int = identity * identity\n'),'36\n'),
(program('(5 "number {show}")'),'number 5\n'),
(program('(answer show)','ar answer : {} --> Int = 50 - 2 * 4\n'),'42\n'),
(encode('Hi {name} \\"\nnext!\n'),'Hi {name} \\"\nnext!\n')]
bad=[program('(missing show)'),program('3'),'ar bad : {} --> Int = 7']
def register(reg):
    reg('lawvere','python',['-B','/tools/comet17b/law.py'],controls,'github.com/jameshaydon/lawvere/tree/839bc785eee8f1085a44211a0949d89f8dcc7d82')
