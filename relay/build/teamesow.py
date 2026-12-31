def mlmcr(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and ';;' not in s and '/|-|/' not in s and '/|;|/' not in s
 return 'push &'+s.replace(',','/,/')
wrap={'mlmcr':mlmcr}
labels={'mlmcr':['mlmcr','BarbeMCR/mlmcr']}
def register(reg):
 reg('mlmcr','python',['-B','/tools/teamesow/main.py'],[('add #39,#3,->$0\npush $0\n','42\n'),(mlmcr("Hi, world\n"),"Hi, world\n")],'github.com/BarbeMCR/mlmcr/tree/a88b0d2544db997d0e4c403b3eeaa44a5c36018b')
