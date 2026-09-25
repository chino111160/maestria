from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
W,H = 700,420
# resultados.png
img = Image.new('RGB',(W,H),(255,255,255))
d = ImageDraw.Draw(img)
font = ImageFont.load_default()
d.text((20,10),"Resultados del modelo",font=font,fill=(0,0,0))
# bars area
ox, oy = 40,40
d.text((ox,oy),"Variables (escala 0-1)",font=font,fill=(0,0,0))
bar_max_h = 120
# positions
xs = [ox+40, ox+160, ox+280, ox+400]
vals = [1.0,1.0,0.0,0.0]
for i,xpos in enumerate(xs):
    h = int(bar_max_h*vals[i])
    if h>0:
        d.rectangle([xpos, oy+20 + (bar_max_h-h), xpos+80, oy+20+bar_max_h], fill=(76,175,80))
    else:
        d.rectangle([xpos, oy+20 + bar_max_h, xpos+80, oy+20+bar_max_h], fill=(200,200,200))
    # center label
    cx = xpos+40
    d.text((cx, oy+20+bar_max_h+10), f"x{i+1}", font=font, fill=(0,0,0), anchor="mm")
# Z chart
ox2, oy2 = 40,220
d.text((ox2,oy2),"Valor objetivo Z (escala 0-14)",font=font,fill=(0,0,0))
Z = 14.0
z_max_h = 160
z_h = int((Z/14.0)*z_max_h)
d.rectangle([ox2+260, oy2+20 + (z_max_h-z_h), ox2+260+120, oy2+20+z_max_h], fill=(33,150,243))
d.text((ox2+260+60, oy2+20+z_max_h+10), f"Z = {Z}", font=font, fill=(0,0,0), anchor="mm")
img.save('resultados.png')

# commit_flow.png
W2,H2 = 700,220
img2 = Image.new('RGB',(W2,H2),(255,255,255))
d2 = ImageDraw.Draw(img2)
font = ImageFont.load_default()
d2.text((20,20),"Flujo básico de Git", font=font, fill=(0,0,0))
# boxes
boxes = [(40,50,220,110),(240,50,420,110),(480,50,660,110)]
labels = [("Preparar cambios","git add <archivos>"),("Registrar (commit)","git commit -m \"mensaje\""),("Enviar al remoto","git push origin main")]
for i,box in enumerate(boxes):
    d2.rectangle(box, outline=(0,0,0), width=2)
    d2.text((box[0]+16, box[1]+14), labels[i][0], font=font, fill=(0,0,0))
    d2.text((box[0]+16, box[1]+34), labels[i][1], font=font, fill=(80,80,80))
# arrows
d2.line((220,80,240,80), fill=(0,0,0), width=2)
d2.polygon([(235,75),(245,80),(235,85)], fill=(0,0,0))
d2.line((420,80,480,80), fill=(0,0,0), width=2)
d2.polygon([(475,75),(485,80),(475,85)], fill=(0,0,0))
img2.save('commit_flow.png')
print('CREATED')
