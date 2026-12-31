def slang(s):
 from json import dumps
 assert s.startswith('"') and s.endswith('"\n')
 return 'print('+dumps(s[1:-2],ensure_ascii=False)+')\n'
wrap={'slang_co42':slang}
labels={'slang_co42':['Slang (co42)','co42/slang and Stackz VM']}
def register(reg):
 reg('slang_co42','teamrustnm',[],[('{x=6; x*7}','42\n'),('print("hello")','"hello"\n'),('print(10-3)','7\n'),('print("a"+"b")','"ab"\n')],'github.com/co42/slang')
