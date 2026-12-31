import json
def respond(expr):return 'fun main () = returnBlob (textBlob ('+expr+')) (blessMime "text/plain")\n'
def emit(s):
 assert s.isascii()
 return respond('let val content = '+json.dumps(s)+' in content end')
labels={'urweb':['UrWeb','Independent Ur/Web functions and text response interpreter / CPython WASI']}
wrap={'urweb':emit}
controls=[
 ('fun twice x = x * 2\n'+respond('show (twice 21)'),'42'),
 ('fun fact n = if n = 0 then 1 else n * fact (n - 1)\n'+respond('show (fact 5)'),'120'),
 (respond('let val s = "sample" in substring s 1 3 ^ show (strlen s) end'),'amp6'),
 (respond('strcat "low" "er"'),'lower'),
 (emit('a"b\nc\\d\n'),'a"b\nc\\d\n')]
def register(reg):reg('urweb','python',['-B','/tools/comet14a/ur.py'],controls,'github.com/urweb/urweb/tree/55a881ff9b50d9e5c3b2fd564f5cd44a5cc5e6bc')
