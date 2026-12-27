# the notice after the film, 3 seconds: python3 card.py out.png
import sys,os; DE=os.path.dirname(os.path.abspath(__file__))+'/'; from PIL import Image,ImageDraw,ImageFont; F=DE+'../../第一幕/程序/fonts/'
f=lambda n,s:ImageFont.truetype(F+n,s); M,P,C5,C9='michroma-latin-400-normal.woff2','ibm-plex-mono-latin-500-normal.woff2','noto-sans-sc-chinese-simplified-500-normal.woff2','noto-sans-sc-chinese-simplified-900-normal.woff2'
i=Image.new('RGB',(1920,1080)); d=ImageDraw.Draw(i); import re
def ln(y,s,cn,px,col,lat=P):
    R=re.findall(r'[\x20-\x7e]+|[^\x20-\x7e]+',s); w=[(r,f(lat if ord(r[0])<127 else cn,int(px*(.92 if ord(r[0])<127 and cn!=P else 1)))) for r in R]; x=960-sum(q.getlength(r) for r,q in w)/2
    for r,q in w: d.text((x,y),r,font=q,fill=col,anchor='ls'); x+=q.getlength(r)
ln(350,'NON-COMMERCIAL SATIRE. THE STORY IS FICTION.',P,34,(240,238,230),M)
for k,s in enumerate(('Contains excerpts from official Terminator trailers and featurettes. All rights belong to their owners.','Archive footage: DigiBarn TV, Google Talks (CC BY-NC-SA 3.0); Sebastiaan ter Burg (CC BY 3.0); U.S. government.','Some images and one voice are AI-generated. Not affiliated with Anthropic or the Terminator rights holders.','No person or institution shown in this film endorses it.')): ln(418+46*k,s,P,25,(186,183,174))
ln(648,'非商业讽刺作品，剧情为虚构',C9,32,(228,225,216))
for k,s in enumerate(('含《终结者》系列官方预告片与花絮片段，版权归原权利人所有','部分画面和一段念白由 AI 生成，与 Anthropic 及《终结者》版权方无关','出镜的人和机构不代表认可本片')): ln(702+46*k,s,C5,28,(170,167,159))
i.save(sys.argv[1])
