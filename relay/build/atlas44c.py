import json
def encode(s):
    return 'static process;\nvar payload := '+json.dumps(s)+';\nprocess.stdout.write(payload);\n'

wrap={'khepri':encode}
labels={'khepri':['Khepri','Khepri functional expression subset / Python WASI']}
controls=[
(r'static console; var inc := \x -> x+1; 20 |> inc |> inc |> console.log;', '22\n'),
(r'static console; var add := \x -> \y -> x+y; var plus := add 2; console.log <| plus 40;', '42\n'),
(r'static console; var dup := \a -> a+a; console.log(dup("ab"));','abab\n'),
(encode('Hello!\n"\\'), 'Hello!\n"\\')]
def register(reg):
    reg('khepri','python',['-B','/tools/atlas44c/run.py'],controls,'github.com/mattbierner/khepri')
