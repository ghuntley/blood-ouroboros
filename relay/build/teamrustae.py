import json
wrap={'onlang':lambda s:'[{"print":'+json.dumps(s)+'}]'}
labels={'onlang':['ONLang','onlang 0.6.0']}
def register(reg):
 reg('onlang','teamrustae',[],[('[{"print":[{"calc":[6,"*",7]}]}]','42.0'),('[{"let":{"x":"Hi"}},{"print":[{"var":"x"},"!"]}]','Hi!')],'github.com/artegoser/ONLang')
