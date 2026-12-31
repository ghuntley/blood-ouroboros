import json
def encode(s):
    assert s.isascii()
    mark='J'
    while mark in s:mark+=':'
    return 'body := '+json.dumps(s.replace(chr(92),mark))+'\noutput := replace(body, '+json.dumps(mark)+', '+json.dumps(chr(92))+')\n'
wrap={'just':encode}
labels={'just':['Just','Just --evaluate expression subset / CPython WASI']}
def register(reg):
    reg('just','python',['-B','/tools/pulse61d.py','--evaluate','output'],[
     ('who := " Ada "\noutput := "hello " + uppercase(trim(who))\n','hello ADA'),
     ('key := "abc"\noutput := if key == "abc" { "match" } else { "other" }\n','match'),
     ('base := "/usr"\noutput := base / "bin" / "just"\n','/usr/bin/just'),
     (encode('Hi"\\\nthere\n'),'Hi"\\\nthere\n')],'github.com/casey/just/blob/master/tests/evaluate.rs')
