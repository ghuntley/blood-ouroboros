"""AgentSpeak plans with an achievement goal and a belief supplying the output."""
import json
def encode(s):
    assert s.isascii()
    return 'payload('+json.dumps(s)+').\n!send.\n+!send : payload(X) <- .print(X).\n'
wrap={'agentspeak':encode}
labels={'agentspeak':['AgentSpeak','Independent event and plan interpreter, Jason notation / CPython WASI']}
controls=[
('value(6).\n!go.\n+!go : value(N) <- !times(N,7).\n+!times(X,Y) <- .println(X*Y).','42\n'),
('item(blue). item(red). !go. +!go : item(X) & X == red <- .println("found ",X).','found red\n'),
('!go. +!go <- +size(9); !show. +!show : size(N) <- .println(N+1); -size(N).','10\n'),
('!check(12). +!check(N) : N < 10 <- .println("small"). +!check(N) : N >= 10 <- .println("large").','large\n'),
(encode('Hello "there"\na\\b\n'), 'Hello "there"\na\\b\n')]
def register(reg):
    reg('agentspeak','python',['-B','/tools/orbit26a/agentspeak.py'],controls,'jason-lang.github.io/jason/tutorials/getting-started/readme.html')
