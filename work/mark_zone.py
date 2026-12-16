from PIL import Image,ImageDraw,ImageFont
im=Image.open('work/photos/IMG_3177-dec.jpg').convert('RGB').resize((900,1200),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
d.line([(505,660),(562,677)],fill='#ffffff',width=21)
d.line([(505,660),(562,677)],fill='#007c91',width=11)
d.line([(570,674),(644,645),(815,645)],fill='#ffffff',width=10)
d.line([(570,674),(644,645),(815,645)],fill='#007c91',width=5)
d.rounded_rectangle((620,552,875,635),radius=12,fill='white')
d.text((634,564),'Зона хомута',font=ImageFont.truetype(font,29),fill='#124455')
d.text((634,600),'под кнопкой',font=ImageFont.truetype(font,23),fill='#124455')
im.save('outputs/Karcher-clamp-location.jpg',quality=93)
