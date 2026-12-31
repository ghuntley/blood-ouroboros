from json import dumps
def pine(s):
 return 'output = '+dumps(s,ensure_ascii=False)+'\n'
wrap={'pine':pine}
labels={'pine':['Pine Script','pine-interpreter']}
def register(reg):
 reg('pine','teamrustco',[],[('x = 6\noutput = x * 7\n','42'),('output = "Hi"\n','Hi')],'github.com/ferranbt/pinecone')
