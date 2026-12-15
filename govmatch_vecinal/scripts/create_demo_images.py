from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];folder=root/'data';folder.mkdir(exist_ok=True)
for closed in [False,True]:
 image=Image.new('RGB',(900,520),'#dbe5df');d=ImageDraw.Draw(image)
 d.rectangle((0,100,900,520),fill='#5d6d70');d.polygon([(0,120),(900,120),(900,220),(0,260)],fill='#c4cebe')
 if closed:d.rounded_rectangle((230,275,690,430),radius=55,fill='#788789',outline='#a5b3ad',width=8)
 else:d.ellipse((230,280,690,440),fill='#2e3b3d',outline='#a2a89c',width=15)
 try:font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',29)
 except OSError:font=ImageFont.load_default(size=25)
 d.text((35,26),'SIMULACION FICTICIA - '+('DESPUES' if closed else 'ANTES'),font=font,fill='#244c43');d.text((35,465),'Imagen ilustrativa, no evidencia de una obra real.',font=font,fill='#eaf2e8')
 image.save(folder/('evidencia_resolucion.jpg' if closed else 'foto_reporte.jpg'),quality=90)
print('Dos imágenes ficticias creadas.')
