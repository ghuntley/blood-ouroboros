def emit(s):
 assert s.endswith('\n') and s.isascii() and not set('"\\\r')&set(s)
 return 'procedure Relay() {\n  var n: int;\n  n := 0;\n  assert '+''.join('{:print "'+line+'"} ' for line in s[:-1].split('\n'))+'n == 1;\n}\n'
wrap={'boogie58040':emit}
labels={'boogie58040':['Boogie','Single-path integer counterexample and augmented trace / CPython WASI']}
cases=[('procedure A() { var x: int; x := 7 * 6; assert {:print "got ", x} x != 42; }','got 42\n'),('procedure B() { assume {:print "unreachable"} false; assert false; }',''),('procedure C() { var y: int; y := 5; assume {:print y} true; y := y - 3; assert {:print "now ",y} y > 2; }','5\nnow 2\n'),('procedure D() { assert {:print "no violation"} 3 < 4; }',''),(emit('a\nb\n'),'a\nb\n')]
bad=['procedure T() { assert z == 1; }','procedure T() { assert 1; }','procedure T() { assume {:print x} true; }']
def register(reg):reg('boogie58040','python',['-B','/tools/sky58040a/main.py'],cases,'shaobo.one/boogie/statements.html#(part._stmt-print)')
