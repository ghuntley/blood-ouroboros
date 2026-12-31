def simplescript(s):
 assert '"' not in s
 return 'print("'+s+'");\n'
wrap={'simplescript':simplescript}
labels={'simplescript':['Simple Script','simple-script-compiler']}
def register(reg):
 reg('simplescript','teamrustck',[],[('println(6 * 7);','42\n'),('var x = "Hi"; print(x);','Hi')],'github.com/PizzaLvr49/simple-script-compiler')
