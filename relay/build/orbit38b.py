import json
def produce(s):
 assert s.isascii() and chr(0) not in s
 return 'RETURN '+json.dumps(s)+';\n'
labels={'surrealql':['SurrealQL','SurrealQL scalar RETURN subset / CPython WASI']}
wrap={'surrealql':produce}
def register(reg):
 reg('surrealql','python',['-B','/tools/orbit38b/query.py'],[
 ('LET $g = " hi! "; RETURN string::uppercase(string::trim($g));','HI!'),
 ('LET $parts = string::split("one,two,three",","); RETURN string::reverse($parts[1]);','owt'),
 ('LET $n = 6 * 7; RETURN string::concat("answer=", <string>$n);','answer=42'),
 ('RETURN string::repeat(string::lowercase("Ab"),3);','ababab'),
 ('RETURN string::len("abc") + 9 * 4;','39'),
 (produce('line one\n"escaped" $g; \\t'),'line one\n"escaped" $g; \\t')],
 'surrealdb.com/docs/surrealql/statements/return')
