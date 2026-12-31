import json
def encode(s):
    return 's := '+json.dumps(s)+'.\nputs (s).\n'
wrap={'latitude37':encode}
labels={'latitude37':['Latitude','Latitude slot and message expression subset / Python WASI']}
controls=[
('s := "Latitude". println (s length).','8\n'),
('x := 1 + 3 * 7. puts (x toString).','22'),
('x := Object clone. x n := 7. println (x n + 2).','9\n'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative='puts (absent).'
def register(reg):
    reg('latitude37','python',['-B','/tools/pulse37b/run.py'],controls,'mercerenies.github.io/latitude/tutorial/basics.html')
