import json
def algo(s):
 return 'VARIABLES\n  msg EST_DU_TYPE CHAINE\nDEBUT_ALGORITHME\n  msg PREND_LA_VALEUR '+json.dumps(s,ensure_ascii=False)+'\n  AFFICHER msg\nFIN_ALGORITHME\n'
wrap={'algobox':algo}
labels={'algobox':['algobox','Independent AlgoBox numerical, string and loop subset / CPython WASI']}
controls=[('VARIABLES\nx EST_DU_TYPE NOMBRE\nDEBUT_ALGORITHME\nx PREND_LA_VALEUR 6*7\nAFFICHER x\nFIN_ALGORITHME\n','42'),('VARIABLES\ns EST_DU_TYPE CHAINE\nDEBUT_ALGORITHME\ns PREND_LA_VALEUR "abcdef"\ns PREND_LA_VALEUR s.substr(2,2)+"!"\nAFFICHER* s\nFIN_ALGORITHME\n','cd!\n'),('VARIABLES\ni EST_DU_TYPE NOMBRE\ns EST_DU_TYPE NOMBRE\nDEBUT_ALGORITHME\ns PREND_LA_VALEUR 0\nPOUR i ALLANT_DE 1 A 4\nDEBUT_POUR\ns PREND_LA_VALEUR s+i\nFIN_POUR\nAFFICHER s\nFIN_ALGORITHME\n','10'),(algo('a"b\nc\\d'),'a"b\nc\\d')]
negative='VARIABLES\nx EST_DU_TYPE NOMBRE\nDEBUT_ALGORITHME\nx PREND_LA_VALEUR "oops"\nFIN_ALGORITHME\n'
def register(reg):
 reg('algobox','python',['-B','/tools/nova46b.py'],controls,'www.xm1math.net/algobox/doc.html')
