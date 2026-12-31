def operation(body):
 return 'import Std.Intrinsic.*;\nimport Std.Measurement.*;\noperation Main() : Unit {\n    '+body+'\n}\n'
def encode(s):
 assert s.endswith('\n')
 text=s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',13:'\\r',9:'\\t'})
 return operation('Message("'+text+'");')
wrap={'qsharp':encode}
labels={'qsharp':['Q Sharp','Q# subset with real-amplitude qubit simulation / Python WASI']}
controls=[
 (operation('use q = Qubit(); H(q); Z(q); H(q); let a = MResetZ(q); if a == One { Message("one"); } else { Message("zero"); }'),'one\n'),
 (operation('use q = Qubit(); X(q); Reset(q); let a = M(q); if a == Zero { Message("reset"); }'),'reset\n'),
 (operation('use a = Qubit(); use b = Qubit(); H(a); CNOT(a,b); let x = MResetZ(a); let y = MResetZ(b); if x == y { Message("same"); } else { Message("different"); }'),'same\n'),
 (encode('Q" #\\\nhello\tworld\n'),'Q" #\\\nhello\tworld\n')]
def register(reg):
 reg('qsharp','python',['-B','/tools/atlas12c/qsharp.py'],controls,'learn.microsoft.com/en-us/azure/quantum/qsharp-overview')
