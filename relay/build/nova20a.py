def encode(s):
    assert s.endswith('\n')
    return "puts '"+s[:-1].replace('\\','\\\\').replace("'","\\'")+"'\n"
wrap={'mirah':encode}
labels={'mirah':['Mirah','Static Mirah method and local-variable subset / CPython WASI']}
controls=[
 ('def fact(n:int):int\n if n < 2\n 1\n else\n n * fact(n - 1)\n end\nend\nputs fact(5)','120\n'),
 ('n = 4\nsum = 0\nwhile n > 0\n sum += n\n n -= 1\nend\nputs sum','10\n'),
 ("def greet(x:String):String\n 'Hi ' + x\nend\nputs greet('there')",'Hi there\n'),
 ('puts (0 - 7) / 2','-3\n'),
 (encode("a\\b'c\nX\n"),"a\\b'c\nX\n")]
bad="def wrong(n:int):int\n 'no'\nend\nputs 42"
def register(reg):
 reg('mirah','python',['-B','/tools/nova20a.py'],controls,'github.com/mirah/mirah/tree/4910862783e7911eaec8f686716ec9844b65ab5d')
