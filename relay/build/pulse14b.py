import json
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return json.dumps(s[:-1])+' print\n'
wrap={'atomo':emit}
labels={'atomo':['atomo','Independent Atomo slot and message interpreter / CPython WASI']}
controls=[
 ('x = 2\ny := x * 3\ny print\nx = 4\ny print','6\n12\n'),
 ('x = 3\ny = x + 1\nx = 10\ny print','4\n'),
 ('("result " .. (6 * 7) show) print','result 42\n'),
 ('"abc" print length print','abc\n3\n'),
 (emit('line \"a\"\nb\\end\n'),'line "a"\nb\\end\n')]
def register(reg):reg('atomo','python',['-B','/tools/pulse14b/atomo.py'],controls,'github.com/vito/atomo/tree/df22fcb3fbe80abb30b9ab3c6f5d50d3b8477f90')
