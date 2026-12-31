def emit(s):
 assert s.endswith('\n') and s.isascii() and '\r' not in s
 return 'private _msg = '+ ' + toString [10] + '.join("'"+x.replace("'","''")+"'" for x in s[:-1].split('\n'))+'; systemChat _msg;\n'
labels={'sqf':['SQF','Independent SQF scalar, array and systemChat interpreter / CPython WASI']}
wrap={'sqf':emit}
controls=[
 ('private _v = [3,5,7]; systemChat str ((_v select 2) * 6);','42\n'),
 ('private _x = ["one","two"]; systemChat (_x joinString ":");','one:two\n'),
 ("_a = toArray 'A'; systemChat toString (_a + [66]);","AB\n"),
 ('private _tag = "rEd"; systemChat (toUpper _TAG); systemChat str count _tag;','RED\n3\n'),
 (emit("I'm here\nsecond line\n"),"I'm here\nsecond line\n")]
def register(reg):reg('sqf','python',['-B','/tools/nova14a/sqf.py'],controls,'community.bohemia.net/wiki/SQF_Syntax')
