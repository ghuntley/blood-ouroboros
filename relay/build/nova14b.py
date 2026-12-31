def emit(s):
 assert s.endswith('\n') and s.isascii()
 return "string data = '"+s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+"'; print(data);\n"
labels={'kolash':['KoLmafia ASH','Independent ASH scalar and control flow interpreter / CPython WASI']}
wrap={'kolash':emit}
controls=[
 ('int n = 1; while (n < 4) { print("n=" + n); n = n + 1; }','n=1\nn=2\nn=3\n'),
 ('string s = "hello"; if (length(s) == 5) { print(to_upper_case(substring(s, 1, 4))); }','ELL\n'),
 ('int x = 4 + 6 * 2; print(x);','16\n'),
 ('print(replace_string("fat cat", "at", "ox"));','fox cox\n'),
 (emit("Hi, 'world'\nnext\\t\n"),"Hi, 'world'\nnext\\t\n")]
def register(reg):reg('kolash','python',['-B','/tools/nova14b/ash.py'],controls,'github.com/kolmafia/kolmafia/tree/3a7c7e2d3bed44c81e0b5fd9c40b70c444f99d0a')
