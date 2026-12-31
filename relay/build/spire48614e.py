import json
def prog(x):return 'MOD Text; IMP IO.Terminal USE Out; '+x+' END Text.\n'
def emit(s):
 assert s.isascii()
 return prog('Out:write('+json.dumps(s)+');')
labels={'wrapl':['Wrapl','Independent Wrapl expressions, recursive definitions and terminal output / CPython WASI']}
wrap={'wrapl':emit}
controls=[(prog('DEF p(n) n <= 0 => 1 // n * p(n - 1); Out:write(p(5));'),'120'),(prog('DEF label(n) n = 0 => "zero" // "more"; Out:write(label(0)); Out:write(label(2));'),'zeromore'),(prog('Out:write(4*7);'),'28'),(emit('a\nb\n'),'a\nb\n')]
def register(reg):reg('wrapl','python',['-B','/tools/spire48614e/wrapl.py'],controls,'rosettacode.org/wiki/Conditional_structures#Wrapl')
