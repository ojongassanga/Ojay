import asyncio, edge_tts, os, json, sys
V=sys.argv[1]; out=sys.argv[2]
# (slot start, slot end, text, rate, pitch, volume)
L=[(0.25,1.9,"Ce dimanche !","+0%","+12Hz","+10%"),
   (2.0,4.7,"Ça grille, ça sent bon… le vrai goût de la braise !","+4%","+6Hz","+0%"),
   (5.0,7.7,"Porc, poulet, poisson, kati-kati, érou… tout est là !","+4%","+8Hz","+5%"),
   (7.9,10.1,"Bienvenue chez… Vé-Ka Restaurant !","-8%","+6Hz","+10%"),
   (10.3,12.9,"Le grand buffet de cuisine africaine !","+0%","+8Hz","+5%"),
   (13.2,14.9,"Enfants, cinq mille. Adultes, dix mille.","+2%","+4Hz","+0%"),
   (15.15,16.9,"Et… une bouteille offerte !","+0%","+16Hz","+15%"),
   (17.15,19.9,"Tous les dimanches, à partir du treize décembre !","+6%","+10Hz","+10%"),
   (20.2,22.6,"À l'Ancien Cheval Blanc… Bonamoussadi, Douala !","-6%","+8Hz","+10%"),
   (23.05,26.3,"Vé-Ka Restaurant… réservez votre dimanche ! Joyeuses fêtes !","-6%","+6Hz","+10%")]
async def main():
    os.makedirs(out,exist_ok=True)
    for i,(a,b,t,r,p,v) in enumerate(L):
        await edge_tts.Communicate(t,V,rate=r,pitch=p,volume=v,proxy=os.environ.get("HTTPS_PROXY")).save(f"{out}/{i:02d}.mp3")
    json.dump([l[:3] for l in L],open(f"{out}/slots.json","w"))
asyncio.run(main())
