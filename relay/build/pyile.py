def koalascript(s):
 assert s.endswith('\n') and not any(k in s for k in ('//','%%','§'))
 return 'with "std";\nvar q = """;\n'+''.join('std::out<"'+line.replace('"','%%q%%')+'\\n">;\n' for line in s[:-1].split('\n'))
wrap={'koalascript':koalascript}
labels={'koalascript':['KoalaScript','virRB/Koalascript']}
def register(reg):
 reg('koalascript','python',['-B','/tools/pyile/run.py'],[('with "std";\nvar n = 6*7;\nstd::out<n>;','42'),(koalascript('A "quote"\nnext\n'),'A "quote"\nnext\n')],'github.com/virRB/Koalascript')
