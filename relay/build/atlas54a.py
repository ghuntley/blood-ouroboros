import json
def litescript(s):
 assert s.endswith('\n') and '#{' not in s
 return 'Relay\n\n    print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'litescript':litescript}
labels={'litescript':['LiteScript','Independent literate expression subset / CPython WASI']}
def register(reg):
 reg('litescript','python',['-B','/tools/atlas54a/lite.py'],[
 ('Example\n\n    var n = 6\n    n = n * 7\n    print "result #{n}"\n','result 42\n'),
 ('Ignored prose\n\n    var word = "test"\n    print word.length + 3\n','7\n'),
 ('\n    print "one" + " two"\n','one two\n'),
 (litescript('a"b\\c\nline2\n'),'a"b\\c\nline2\n')],'github.com/luciotato/LiteScript/tree/bb9cc9d20c58811d66799b8bd271ebfaeff98f64')
