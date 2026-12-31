from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
wrap={'tenon':q,'yeslang':q}
labels={'tenon':['Tenon','tenon-lang'],'yeslang':['Yes-lang','yes-lang']}
def register(reg):
 reg('tenon','teamrustby',['tenon'],[('6 * 7','42'),('"A\\"B"','A"B')],'github.com/tenon-pl/tenon')
 reg('yeslang','teamrustby',['yeslang'],[('6 * 7','42'),('"A\\nB"','A\nB')],'github.com/sergey-melnychuk/yes-lang')
