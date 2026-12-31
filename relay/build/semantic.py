"""Contrast identical programs across candidate languages under the release dispatch."""
import json
from test import run
cases=[
 ('print (2 ^ 3)',{'live':'8','coco':'1','coffee':'1'}),
 ('print (1 in [2,3])',{'live':'false','coco':'true','coffee':'false'}),
 ('print ("a" * 3)',{'live':'aaa','coco':'aaa','coffee':'NaN'}),
 ('print(type(42))',{'starlark':'int','python':"<class 'int'>"}),
]
for src,outputs in cases:
 for lang,value in outputs.items():
  got=run(lang,src.encode())
  if got!=(value+'\n').encode():raise ValueError((src,lang,got))
  print('PASS',lang,json.dumps(src),repr(got))
