def skiylia(s):
 assert s.endswith('\n')
 assert '"' not in s and '\n' not in s[:-1]
 return 'print("'+s[:-1]+'")\n' 
wrap={'skiylia':skiylia}
labels={'skiylia':['Skiylia','Skiylia-Lang/PySkiylia']}
def register(reg):
 reg('skiylia','python',['-B','/tools/teamesozw/main.py'],[('print(6 * 7)\n','42\n'),('print("a", "b")\n','a b\n'),(skiylia('hi\n'),'hi\n')],'github.com/Skiylia-Lang/PySkiylia/tree/3271122ef25127908f62efaef3fe1666656dce15')
