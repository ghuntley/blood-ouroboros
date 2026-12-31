import json
def modelica(s):
    assert s.isascii() and s.endswith('\n')
    return 'model Relay initial algorithm Modelica.Utilities.Streams.print('+json.dumps(s[:-1])+'); end Relay;\n'
wrap={'modelica':modelica}
labels={'modelica':['Modelica','Modelica initial algorithm subset / CPython WASI']}
controls=[
('model Test parameter Integer x = 7; initial algorithm Modelica.Utilities.Streams.print(String(x*6)); end Test;\n','42\n'),
('model Tab initial algorithm for i in 2:4 loop Modelica.Utilities.Streams.print("sq="+String(i*i)); end for; end Tab;\n','sq=4\nsq=9\nsq=16\n'),
('model Flag constant Boolean b = 3<>2; initial algorithm if b then Modelica.Utilities.Streams.print("on"); else Modelica.Utilities.Streams.print("off"); end if; end Flag;\n','on\n'),
(modelica('back\\slash "ok"\nsecond\n'),'back\\slash "ok"\nsecond\n')]
def register(reg):
    reg('modelica','python',['-B','/tools/atlas07a/modelica.py'],controls,'specification.modelica.org/maint/3.6/statements-and-algorithm-sections.html')
