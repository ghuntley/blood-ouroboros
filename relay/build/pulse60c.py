import json
def frame(s):
    return 'class[Program] :>\n  func[main] return:arr[args] :>\n    '+s.replace('\n','\n    ')+'\n  <:\n<:\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return frame('sys << '+json.dumps(s[:-1]))
wrap={'seoul':encode}
labels={'seoul':['Seoul','Program.main declarations, arrays and conditionals / CPython WASI']}
controls=[
(frame('int[x] << 6\n[x]++\nsys << [x]*6'),'42\n'),
(frame('str[n] << "27"\nstr[n] <int>\nif [n] >> 30 ?\n  sys << "large"\nelse ?\n  sys << [cat]([n],5)'),'275\n'),
(frame('arr[food] << &"apple" &"lime"\nif [food].has "lime" ?\n  sys << "fruit"'),'fruit\n'),
(encode('a"b\\x\n\n'),'a"b\\x\n\n')]
negative=frame('int[x] << "bad"')
def register(reg):
    reg('seoul','python',['-B','/tools/pulse60c/seoul.py'],controls,'esolangs.org/wiki/Seoul')
