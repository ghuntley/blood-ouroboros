from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
wrap={'adana':q,'mumu':lambda s:'sput('+q(s)+')'}
labels={'adana':['Adana Script','adana-script'],'mumu':['Lava','mumu']}
def register(reg):
 reg('adana','teamrustbm',['adana'],[('6*7','42'),('"A\\"B"','A"B')],'github.com/nbittich/adana')
 reg('mumu','teamrustbm',['mumu'],[('sput(6*7)','42'),('sput("A\\"B")','A"B')],'gitlab.com/tofo/mumu')
