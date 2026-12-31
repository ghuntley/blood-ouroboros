import json
def fm(s):
 assert s.isascii()
 esc={x:chr(92)+f'x{x:04X}' for x in [*range(32),34,92,123,127]}
 lit='"'+s.translate(esc)+'"'
 return '<#assign msg='+lit+'>${msg}'
wrap={'freemarker50':fm}
labels={'freemarker50':['FreeMarker','Local FreeMarker expression subset / CPython WASI']}
controls=[('<#assign n=7>value: ${n*6}','value: 42'),('<#assign name=" Lo ">${name?trim?upper_case}:${name?length}','LO:4'),('<#assign a="ab"><#assign b="cd">${a+b}','abcd'),(fm('a"b\nc{z}'),'a"b\nc{z}')]
def register(reg):reg('freemarker50','python',['-B','/tools/orbit50a/fm.py'],controls,'freemarker.apache.org/docs/dgui_template_exp.html')
