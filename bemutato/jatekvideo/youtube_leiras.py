"""A YouTube-leírás (../bemutato_leiras.txt) és a magyar felirat (../bemutato_magyar.srt) elkészítése az idővonalból"""
from video import *
I=ITT2+'../'; tt=dict(zip((x[0] for x in JEL),T)); ido2=lambda n:'%d:%02d'%(tt[n]//3000,tt[n]//50%60)
fej=[('hold','The last transmission','Az utolsó adás'),('cim','Title screen','Címkép'),('l1','Level 1: Dead Colony','1. pálya: Dead Colony'),('w1','The weapons','A fegyverek'),('arc','The Arc','Az Arc'),
 ('felho','Hiding in the clouds','Bújócska a felhőben'),('l2','Level 2: Crystal Shafts','2. pálya: Crystal Shafts'),('l3','Level 3: Methane Sea','3. pálya: Methane Sea'),('l4','Level 4: The Foundry','4. pálya: The Foundry'),
 ('l5','Level 5: The Core','5. pálya: The Core'),('b1','The bosses','A főellenségek'),('pont','High scores','Ranglista'),('vege','Out now','Megjelent')]
open(I+'bemutato_magyar.srt','w',encoding='utf-8').write(srt())
open(I+'bemutato_leiras.txt','w',encoding='utf-8').write(f'''=== CÍM / TITLE ===
NIGHT LIGHTNING - Out Now! | A new 2026 shoot 'em up for the Videoton TVC from 1986

=== LEÍRÁS / DESCRIPTION ===
The last transmission was thunder. That moon has no air.

NIGHT LIGHTNING is out now: a brand new vertical shoot 'em up, made in 2026 for the Videoton TV-Computer, a Hungarian home computer from 1986, with the TVC256K++ card. Fly the Wisp over the silent mining colony of the Hollow Moon and find out what is still running down there.

Free download: https://www.tvc.hu

- 5 levels: Dead Colony, Crystal Shafts, Methane Sea, The Foundry, The Core
- 5 bosses. The last one is not in the video: it is yours to find.
- 3 upgradable weapons (Pulse, Scatter, Seeker) and the Arc, your chain lightning
- Ion clouds to hide in
- 3 difficulty settings, saved high scores and an ending
- Keyboard, joystick or USB mouse
- Original soundtrack and digitised speech
- 16 colours, 50 frames per second, Z80 at 3.125 MHz
- Illustrated manual in English and Hungarian

--- MAGYARUL --- (kapcsold be a magyar feliratot!)

Az utolsó adás mennydörgés volt. Azon a holdon nincs levegő.

Megjelent a NIGHT LIGHTNING: vadonatúj, 2026-ban készült, függőlegesen görgő lövöldözős játék az 1986-os Videoton TV-Computerre, TVC256K++ kártyával. A Wisp nevű hajóval repülsz a Hollow Moon elnémult bányakolóniája fölött, hogy kiderítsd, mi működik még odalent.

Ingyen letölthető: https://www.tvc.hu

- 5 pálya: Dead Colony, Crystal Shafts, Methane Sea, The Foundry, The Core
- 5 főellenség. Az utolsó nincs benne a videóban: azt neked kell megtalálnod.
- 3 fejleszthető fegyver (Pulse, Scatter, Seeker) és az Arc, a láncvillám
- Ionfelhők, amelyekben el lehet bújni
- 3 nehézségi fokozat, elmentett ranglista és befejezés
- Billentyűzet, botkormány vagy USB-egér
- Saját zene és digitalizált beszéd
- 16 szín, 50 kép másodpercenként, 3,125 MHz-es Z80
- Képes kézikönyv magyarul és angolul

--- CHAPTERS / FEJEZETEK ---
'''+'\n'.join('%s %s'%(ido2(n),a) for n,a,b in fej)+'''

#Videoton #TVC #retrogaming #shmup #Z80 #8bit #homebrew

=== CÍMKÉK / TAGS ===
Videoton TVC, Videoton TV-Computer, TVC256K, Night Lightning, shoot em up, shmup, vertical shooter, gameplay, Z80, 8-bit, 8 bit, homebrew, retro game, new retro game, retro computer, Hungarian computer, magyar retró, TVC játék, pixel art, chiptune, SID
''')
