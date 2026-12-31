import json,ivy50614b as num,ivy50614c as tm
D='__INSERT_TABLE__'
def table(d):
 return d.translate({ord(c):num.pack(tm.code(c)) for c in '0123456789abcdefX'})
def emit(s):
 a,b=s.split(D);assert b.endswith('\n')
 x=json.dumps(D)
 for k,c in enumerate('0123456789abcdefX'):
    # Replace via disjoint temporary alphabet before inserting decimal instructions.
    x+='.replace_all(pattern: literal"'+c+'", with: "'+chr(97+6+k)+'")'
 for k,c in enumerate('0123456789abcdefX'):
    x+='.replace_all(pattern: literal"'+chr(97+6+k)+'", with: '+json.dumps(table(c))+')'
 return program(json.dumps(a)+' + '+x+' + '+json.dumps(b[:-1]))
def program(x):return 'def main:\n    use console: Console\n    -> running\n        console.write('+x+')\n'
controls=[(program('(6 * 7).to_string()'),'42\n'),(program('"ape".replace_all(pattern: literal"p", with: "bl")'),'able\n'),(program('"abc".grapheme_count().to_string()'),'3\n'),(program('"x" + "y"'),'xy\n')]
negative=program('1 + "no"')
labels={'cxc14':['Cxc','Independent subset interpreter / CPython WASI']}
wrap={'cxc14':emit}
def register(reg):reg('cxc14','python',['-B','/tools/ivy50614a/main.py'],controls,'github.com/danieltanfh95/cxc/blob/92bbd82935fe6f5cc571b28f1f96be6b6df45013/docs/spec/spec-cxc-v1.0.md')
