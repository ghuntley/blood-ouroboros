def crappyscript(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'echo("'+t+'");\n'
wrap={'crappyscript':crappyscript}
labels={'crappyscript':['CrappyScript (iProgramMC)','iProgramMC/CrappyScript']}
def register(reg):
 reg('crappyscript','cmoraicrappyscript',[],[('echo(mul(6,7));\n','42\n'),('echo(length("abcde"));\n','5\n'),('echo(lt(3,7));\n','1\n'),(crappyscript('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/iProgramMC/CrappyScript')
