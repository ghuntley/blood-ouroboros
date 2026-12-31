def encode(s):
 assert s.endswith('\n') and '\r' not in s
 return 'on load:\n'+''.join('    send "'+part.replace('"','""').replace('%','%%')+'" to console\n' for part in s[:-1].split('\n'))
wrap={'skript':encode}
labels={'skript':['Skript','Skript load-event subset / Python WASI']}
controls=[
 ('on load:\n    set {_a} to 6\n    set {_b} to {_a} * 7\n    send "result: %{_b}%" to console\n','result: 42\n'),
 ('on load:\n    set {_total} to 0\n    loop 4 times:\n        add loop-number to {_total}\n    send "%{_total}%" to console\n','10\n'),
 ('on load:\n    loop 3 times:\n        if loop-number is 2:\n            send "middle" to console\n        else:\n            send "item %loop-number%" to console\n','item 1\nmiddle\nitem 3\n'),
 ('on load:\n    set {_x} to 9\n    remove 3 from {_x}\n    send "%{_x}%" to console\n','6\n'),
 (encode('a"%#b\\n\n\tz\n'),'a"%#b\\n\n\tz\n')]
def register(reg):
 reg('skript','python',['-B','/tools/comet05b/skript.py'],controls,'github.com/SkriptLang/Skript/tree/6980c79f8b17a6e919e65db98325ef865a281815')
