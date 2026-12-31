from json import dumps
wrap={'mechylang':lambda s:dumps(s,ensure_ascii=False)}
labels={'mechylang':['Mechylang','mechylang']}
def register(reg):
 reg('mechylang','teamrustbh',['mechylang'],[('let x = 6; x * 7','42'),('"x"+"y"','xy')],'github.com/Dutch-Raptor/mechylang')
