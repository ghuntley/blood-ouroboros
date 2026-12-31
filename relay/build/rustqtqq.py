import json
def quillyu(s):
 return 'fn main() { print('+json.dumps(s,ensure_ascii=False)+'); }\n'
wrap={'quillyu':quillyu}
labels={'quillyu':['Quill (YUStulinu)','YUStulinu/Quill']}
def register(reg):
 reg('quillyu','rustqtqq',[],[
 ('fn twice(f, x) { f(f(x)) } fn main() { print_int(twice(|n| n + 1, 40)); }','42\n'),
 ('type Box[a] = Wrap(a) fn main() { let b = Wrap(7); print_int(match b { Wrap(x) => x * 6 }); }','42\n'),
 ('fn main() { print("ab" ++ "cd"); }','abcd'),
 (quillyu('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/YUStulinu/Quill')
