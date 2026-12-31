# Story (1080x1920) from any finished ANC post image.
# Usage: python3 templates/story.py post.jpg story.jpg "Short hook line (max ~32 letters)"
# Text and post stay inside the safe area (top 250 px and bottom 300 px are covered by the app's own buttons).
import sys,pathlib
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageEnhance
src,out=sys.argv[1:3]; line=sys.argv[3] if len(sys.argv)>3 else ''
F=str(pathlib.Path(__file__).parent/'fonts/Poppins-Bold.ttf'); W,H=1080,1920
p=Image.open(src).convert('RGB')
s=max(W/p.width,H/p.height); b=p.resize((round(p.width*s),round(p.height*s)))
b=b.crop(((b.width-W)//2,(b.height-H)//2,(b.width-W)//2+W,(b.height-H)//2+H)).filter(ImageFilter.GaussianBlur(60))
b=Image.blend(ImageEnhance.Brightness(b).enhance(.55),Image.new('RGB',(W,H),(4,58,32)),.72)
k=min(920/p.width,1150/p.height); c=p.resize((round(p.width*k),round(p.height*k)),Image.LANCZOS)
x,y=(W-c.width)//2,390+(1150-c.height)//2
m=Image.new('L',c.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,c.width-1,c.height-1),34,fill=255)
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((x,y+16,x+c.width,y+c.height+16),34,fill=170)
b.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(28))); b.paste(c,(x,y),m)
d=ImageDraw.Draw(b)
if line:
    z=60
    while d.textlength(line,ImageFont.truetype(F,z))>920 and z>36: z-=2
    d.text((W/2,y-68),line,font=ImageFont.truetype(F,z),fill='white',anchor='mm')
b.save(out,quality=92)
