def yocto(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '#' not in s and '"' not in s
 return '"'+s[:-1]+'"\n'
wrap={'yocto':yocto}
labels={'yocto':['yöctọ','jpneto/yocto']}
def register(reg):
 reg('yocto','python',['-B','/tools/teamesox/yocto.py'],[('6🡕🡕++','18\n'),('39 3+','42\n'),('"ABC"','ABC\n')],'github.com/jpneto/yocto/tree/cb61180cc74eeeb2cb1ecc659fbf1b4dcff7cf61')
