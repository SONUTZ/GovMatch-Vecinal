from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
image=Image.new('RGB',(1600,900));draw=ImageDraw.Draw(image)
for x in range(1600):
 t=x/1599;draw.line((x,0,x,900),fill=(int(16+7*t),int(52+55*t),int(71+21*t)))
def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)
draw.ellipse((1050,-180,1770,540),outline='#2c776e',width=2)
draw.ellipse((1120,-110,1700,470),outline='#2c776e',width=2)
draw.text((100,92),'GOVTECH MATCH AI HACKATHON',font=font(25),fill='#9ae0c2')
draw.text((94,210),'GovMatch',font=font(116,True),fill='white')
draw.text((94,335),'Vecinal',font=font(116,True),fill='white')
draw.text((102,510),'Del reclamo a un piloto con evidencia.',font=font(38),fill='#c8e8df')
draw.rounded_rectangle((1100,290,1470,580),radius=22,fill='#1e665f',outline='#529482',width=2)
draw.polygon([(1140,385),(1285,310),(1430,385)],outline='#9ae0c2',width=7)
for x in [1170,1240,1310,1380]:draw.line((x,410,x,525),fill='#9ae0c2',width=10)
draw.line((1138,545,1432,545),fill='#9ae0c2',width=10)
labels=['NECESIDAD','PERFIL','EVIDENCIA','MODELO','PILOTO']
for i,label in enumerate(labels):
 x=102+i*294
 draw.rounded_rectangle((x,690,x+252,775),radius=12,fill='#ffffff' if i==4 else '#244f54',outline='#5a8f80',width=1)
 draw.text((x+22,714),label,font=font(21,True),fill='#135143' if i==4 else '#c7e8dd')
 if i<4:draw.text((x+267,711),'→',font=font(28),fill='#9ae0c2')
draw.text((102,825),'DATOS OFICIALES · FUENTES PÚBLICAS · MODELO ABIERTO',font=font(19),fill='#a9d6c7')
image.save(root/'entrega/portada.png',optimize=True)
print('Portada PNG 1600 × 900 creada.')
