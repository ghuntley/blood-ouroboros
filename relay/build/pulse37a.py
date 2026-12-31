import json
def encode(s):
    return 'extern printf(char*, ...) : int\nmsg := '+json.dumps(s)+'\nprintf("%s", msg)\n'
wrap={'bjou37':encode}
labels={'bjou37':['bjou','bJou inferred variables, procedures and printf / Python WASI']}
controls=[
('extern printf(char*, ...) : int\nproc twice(x : int) : int { return x * 2 }\nprintf("%d",twice(21))','42'),
('extern printf(char*, ...) : int\na := 7\na = a + 3\nprintf("%d",a)','10'),
('extern printf(char*, ...) : int\nproc add(a : int, b : int) : int { return a+b }\nprintf("%s %d","sum",add(2,4))','sum 6'),
(encode('Hi\\\n"'),'Hi\\\n"')]
negative='x := 1 x := 2'
def register(reg):
    reg('bjou37','python',['-B','/tools/pulse37a/run.py'],controls,'github.com/kammerdienerb/bJou')
