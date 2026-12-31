import json
def nxc(s):
 return 'task main(){ TextOut(0,LCD_LINE1,'+json.dumps(s,ensure_ascii=False)+'); }\n'
wrap={'nxc':nxc}
labels={'nxc':['Not eXactly C','Independent Not eXactly C subset / CPython WASI']}
def register(reg):
 reg('nxc','python',['-B','/tools/pulse47d/run.py'],[('task main(){ int x=4; x*=8; TextOut(0,0,NumToStr(x)); }', '32'), ('task main(){ string x="sun"; TextOut(0,0,StrCat(x,"beam")); }', 'sunbeam')],'bricxcc.sourceforge.net/nbc/nxcdoc/nxcapi/group___display_module_functions.html')
