import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return 'script { fun main() { std::debug::print(&b'+json.dumps(s[:-1])+'); } }\n' 
wrap={'mv48':emit}
labels={'mv48':['Move','Move script scalar locals and debug byte vectors subset / QuickJS']}
def register(reg):
 reg('mv48','qjs',['--std','--script','/tools/spire48648c.js'],controls,'move-language.github.io/move/integers.html')
controls=[('script { fun main() { let x: u64 = 6; x = x*7; std::debug::print(&x); } }', '42\n'), ('script { fun main() { let msg = b"two"; std::debug::print(&msg); } }', 'two\n'), ('script { fun main() { let n = 25 / 5; std::debug::print(&n); } }', '5\n')]
negative='script { fun main() { let n = z; } }'
