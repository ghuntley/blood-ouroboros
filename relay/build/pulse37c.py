import json
def encode(s):
    assert s.endswith('\n')
    return 'SELECT '+json.dumps(s[:-1])+';\n'
wrap={'hive37':encode}
labels={'hive37':['HiveQL','Hive scalar SELECT and string UDF subset / Python WASI']}
controls=[
("SELECT concat_ws('-',upper('abc'),lower('XYZ'));",'ABC-xyz\n'),
("SELECT substr('abCDef', 3, 2), length('foo');",'CD\t3\n'),
("SELECT lpad('42',4,'0'), reverse('xyz');",'0042\tzyx\n'),
(encode('Hi\\\n"\n'),'Hi\\\n"\n')]
negative="SELECT missing('abc');"
def register(reg):
    reg('hive37','python',['-B','/tools/pulse37c/run.py'],controls,'cwiki.apache.org/confluence/display/Hive/LanguageManual+UDF')
