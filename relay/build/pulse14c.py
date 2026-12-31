import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '${' not in s
 return 'val text = '+json.dumps(s[:-1])+'; print(text);\n'
wrap={'rhovas':emit}
labels={'rhovas':['Rhovas','Independent imperative Rhovas scalar interpreter / CPython WASI']}
controls=[
 ('var n: Integer = 1; while (n < 4) { print(n); n = n + 1; }','1\n2\n3\n'),
 ('val x = 7; val y = x * 6; print("answer=${y}");','answer=42\n'),
 ('var s = "hello"; s = s + "!"; print(s);','hello!\n'),
 ('val n = 3; if (n == 3) { print(n * n); }','9\n'),
 (emit('line "one"\nBACK\\slash\n'),'line "one"\nBACK\\slash\n')]
def register(reg):reg('rhovas','python',['-B','/tools/pulse14c/rhovas.py'],controls,'github.com/Rhovas/Interpreter/tree/30ff2515e75ae5c412be688b8a74f91801768cf5')
