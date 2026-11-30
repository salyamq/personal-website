def box(x,y,w,h,label="",fill="#f2f2f2",dash=False,fs=13,anchor="middle"):
    d=' stroke-dasharray="6 4"' if dash else ''
    s=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#555" stroke-width="1.5"{d}/>'
    if label:
        tx = x+w/2 if anchor=="middle" else x+10
        s+=f'<text x="{tx}" y="{y+h/2+5}" font-size="{fs}" text-anchor="{anchor}" font-family="monospace" fill="#222">{label}</text>'
    return s
def lines(x,y,w,n,gap=14):
    return ''.join(f'<rect x="{x}" y="{y+i*gap}" width="{w*(0.92 if i%3 else 1)}" height="6" fill="#ccc"/>' for i in range(n))
def svg(w,h,body,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#fff" stroke="#000"/><text x="10" y="-6" font-size="12">{title}</text>{body}</svg>'
# Desktop home
b=''
b+=box(0,0,1280,64,"",fill="#e6e6e6")
b+=box(40,16,160,32,"[ST] Salim T.",anchor="start")
for i,l in enumerate(["Education","Projects","Activities","Plans","Contact"]): b+=box(400+i*110,18,100,28,l,fs=12)
b+=box(1000,18,240,28,"KK | RU | EN  (lang)",fs=12)
b+=box(280,110,720,40,"H1  Name",fill="#ddd",fs=16)
b+=box(280,160,720,26,"Role line: Information Systems student, KBTU",fs=12)
b+=lines(280,206,720,5)
b+=box(280,290,170,36,"[ View projects ]",fs=12)+box(470,290,170,36,"[ Contact ]",fs=12)
b+=box(280,360,720,26,"Section label: Now",anchor="start",fs=12)
for i in range(3): b+=box(280+i*245,400,230,120,f"Highlight card {i+1}",fs=12)
b+=box(280,550,720,26,"Section label: Selected projects (links)",anchor="start",fs=12)
for i in range(2): b+=box(280+i*370,590,350,90,f"Project row {i+1}",fs=12)
b+=box(0,730,1280,70,"Footer: (c) name | privacy statement link | language links | GitHub | HF",fill="#e6e6e6",fs=12)
open("home-desktop.svg","w").write(svg(1280,800,b,"Home desktop"))
# Mobile home
b=''
b+=box(0,0,360,56,"",fill="#e6e6e6")+box(12,12,110,32,"[ST] Salim",anchor="start",fs=12)
b+=box(190,12,90,32,"KK RU EN",fs=11)+box(292,10,56,36,"[≡]",fs=14)
b+=box(16,80,328,36,"H1 Name",fill="#ddd",fs=15)
b+=box(16,124,328,40,"Role line",fs=11)
b+=lines(16,180,328,8)
b+=box(16,300,328,44,"[ View projects ]",fs=12)+box(16,352,328,44,"[ Contact ]",fs=12)
for i in range(3): b+=box(16,416+i*96,328,84,f"Highlight card {i+1}",fs=12)
b+=box(0,710,360,90,"Footer (stacked)",fill="#e6e6e6",fs=12)
open("home-mobile.svg","w").write(svg(360,800,b,"Home mobile"))
# Mobile menu open
b=''
b+=box(0,0,360,56,"",fill="#e6e6e6")+box(12,12,110,32,"[ST] Salim",anchor="start",fs=12)
b+=box(190,12,90,32,"KK RU EN",fs=11)+box(292,10,56,36,"[×]",fs=14)
for i,l in enumerate(["Home","Education","Projects","Activities","Plans","Contact"]): b+=box(0,56+i*52,360,52,l+(" (current)" if i==0 else ""),fill="#fafafa",anchor="start",fs=13)
b+=box(0,370,360,430,"page content (dimmed)",fill="#eee",dash=True,fs=12)
open("menu-mobile.svg","w").write(svg(360,800,b,"Mobile menu open"))
# Inner page desktop (education/projects/activities share it)
b=''
b+=box(0,0,1280,64,"Header (same as Home; current page underlined)",fill="#e6e6e6",fs=12)
b+=box(280,100,720,40,"H1 Page title",fill="#ddd",fs=16)+lines(280,155,720,2)
for i in range(4):
    y=200+i*120
    b+=box(280,y,140,100,"Date / tag",fs=11)+box(440,y,560,26,"Item title + link",anchor="start",fs=12)+lines(440,y+40,560,4)
b+=box(0,730,1280,70,"Footer",fill="#e6e6e6",fs=12)
open("inner-desktop.svg","w").write(svg(1280,800,b,"Inner page (timeline list) desktop"))
# Contact desktop
b=''
b+=box(0,0,1280,64,"Header",fill="#e6e6e6",fs=12)
b+=box(280,100,720,40,"H1 Contact",fill="#ddd",fs=16)
b+=box(280,160,340,120,"E-mail / GitHub / HF links",fs=12)
b+=box(660,160,340,40,"Label: Name  [__________]",anchor="start",fs=12)
b+=box(660,210,340,40,"Label: E-mail [_________]",anchor="start",fs=12)
b+=box(660,260,340,120,"Label: Message [textarea]",anchor="start",fs=12)
b+=box(660,390,340,24,"! inline error text (page language)",fill="#fff",dash=True,anchor="start",fs=11)
b+=box(660,424,160,40,"[ Send ]",fs=12)
b+=box(280,500,720,160,"Privacy statement section",fs=12)
b+=box(0,730,1280,70,"Footer",fill="#e6e6e6",fs=12)
open("contact-desktop.svg","w").write(svg(1280,800,b,"Contact desktop"))
