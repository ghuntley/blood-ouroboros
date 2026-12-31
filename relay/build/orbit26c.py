"""Urbiscript console output from a synchronous scope."""
import json
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return '{var line = '+json.dumps(s[:-1])+'; echo(line);};\n'
wrap={'urbiscript':encode}
labels={'urbiscript':['Urbiscript','Independent synchronous Urbiscript subset / CPython WASI']}
controls=[
 ('{ var x = 6; x = x*7; echo(x); };','42\n'),
 ('{ function sum(a,b,c) { a+b+c }; echo(sum(12,13,17)); };','42\n'),
 ('{ var x = "A"; { var x = "B"; echo(x); }; echo(x); };','B\nA\n'),
 ('{ var n = 40; echo("x"+(n+2).asString); };','x42\n'),
 (encode('Hello "there" \n\\\n'),'Hello "there" \n\\\n')]
def register(reg):
    reg('urbiscript','python',['-B','/tools/orbit26c/urbiscript.py'],controls,'urbiforge.github.io/urbi/first-steps.html')
