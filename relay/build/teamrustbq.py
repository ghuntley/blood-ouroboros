from json import dumps
wrap={'roost':lambda s:'print('+dumps(s,ensure_ascii=False)+')'}
labels={'roost':['Roost','roost-lang']}
def register(reg):
 reg('roost','teamrustbq',[],[('print(6*7)','42'),('print("A\\"B")','A"B')],'github.com/RubixDev/Roost')
