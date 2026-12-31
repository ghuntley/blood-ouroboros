import json
def envelope(body):return 'int main(){\n'+body+'\nreturn 0;\n}\n'
def forgot52(s):return envelope('printf('+json.dumps(s)+',"%s");')
wrap={'forgot52':forgot52}
labels={'forgot52':['ForgottenV','Instruction-clock variable expiry, roots, while, output / CPython WASI']}
controls=[(envelope('int.RT = 3;\nwhile(int.RT<6):\nprintf(int.RT,"%d");\nint.RT++\n}'),'345'),(envelope('int.RT = 40;\nint.RT++\nint.RT++\nprintf(int.RT,"%d");'),'42'),(envelope('int x = 8;\nint.RT = 7;\nprintf(int.RT,"%d");'),'7'),(forgot52('hey!'),'hey!')]
negative=envelope('printf(x,"%d");')
def register(reg):reg('forgot52','python',['-B','/tools/ivy50652c/run.py'],controls,'esolangs.org/wiki/ForgottenV')
