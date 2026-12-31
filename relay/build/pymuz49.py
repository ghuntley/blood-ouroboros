from goteaml import line
def kotlin(s):
 t=line(s)
 assert '"""' not in t and not t.endswith('"') and '\r' not in t
 return 'fun main(){val message: String = """'+t.replace('$',"$"+"{'$'}")+'""";println(message)}\n'
wrap={'kotlin':kotlin}
labels={'kotlin':['Kotlin','Original Kotlin subset interpreter / Python WASI']}
def register(reg):
 reg('kotlin','python',['-B','/tools/pymuz49/start.py'],[
 ('fun main(){var i: Int=0;var n=0;while(i<6){n=n+7;i=i+1};println(n)}\n','42\n'),
 ('fun main(){val x=7;if(x>4){println("value=$x")}else{println(false)}}\n','value=7\n'),
 ('fun main(){val a: String="Hi";print(a+"!");println(-7/3)}\n','Hi!-2\n'),
 (kotlin('x"y\\n$a\nb\n'),'x"y\\n$a\nb\n')],'kotlinlang.org/docs/basic-syntax.html')
