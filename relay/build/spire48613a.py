def ramdisp(s):
 assert '[' not in s and ']' not in s
 return '[;['+s+']]\n'
wrap={'ramdisp':ramdisp}
labels={'ramdisp':['RAMDISP','Otesunki pipe/disperse functions / CPython WASI']}
negative=('[P[4[Z1]]]','unknown function')
def register(reg):
 reg('ramdisp','python',['-B','/tools/spire48613a/ramdisp.py'],[
 ('[P[6[*7];]]','42'),
 ('[P[3RA[M;]]]','321'),
 ('[P[5[S[-2]];]]','3'),
 ('[;[Hello, World!]]','Hello, World!')
 ],'github.com/Oderjunkie/RAMDISP/tree/d9cdb9af6e9b8d1b86c2c94d7f3f927e97dc266b')
