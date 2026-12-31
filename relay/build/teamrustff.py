def fulcrum(s):
 assert '\\' not in s
 return "print('"+s.replace("'","\\'").replace("\n","\\n")+"');\n"
wrap={'fulcrum':fulcrum}
labels={'fulcrum':['Fulcrum','FrewtyPebbles/Fulcrum']}
def register(reg):
 reg('fulcrum','teamrustff',[],[('print(mul(6,7));','42'),("print('Hi');",'Hi'),("print('a\\'b');","a'b")],'github.com/FrewtyPebbles/Fulcrum')
