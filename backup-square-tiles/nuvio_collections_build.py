import json,uuid,sys
P=sys.argv[1]
d=json.load(open(P)); base=d[0]
keep={c['title']:c for c in d}
AIO='https://aiometadata.elfhosted.com/stremio/25d9d464-1d55-4df2-b43b-8546a8d70113'
def coll(title,folders,cid=None):
    c={k:v for k,v in base.items() if k!='folders'}
    old=keep.get(title)
    c.update(id=(old['id'] if old else cid or str(uuid.uuid4())),title=title,pinToTop=False,folders=folders)
    return c
def folder(title,emo,sources,shape='SQUARE'):
    return {"id":str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-folder:'+title)),"title":title,"coverImageUrl":None,"focusGifUrl":None,"focusGifEnabled":True,
            "coverEmoji":emo,"tileShape":shape,"hideTitle":False,"sources":sources,"catalogSources":[],"heroBackdropUrl":None,"heroVideoUrl":None,"titleLogoUrl":None}
def disc(title,sort,mt='MOVIE',**flt):
    return {"provider":"tmdb","tmdbSourceType":"DISCOVER","title":title,"mediaType":mt,"sortBy":sort,"filters":flt}
def tm(kind,tid,title,sort,mt='MOVIE'):
    return {"provider":"tmdb","tmdbSourceType":kind,"title":title,"tmdbId":tid,"mediaType":mt,"sortBy":sort}
def aio(cid,title,typ='movie'):
    s={"provider":"addon","addonId":"aio-metadata","addonBaseUrl":AIO,"addonName":"AIOMetadata","type":typ,"catalogId":cid,"catalogName":title,"title":title,"genre":"None"}
    return s
# Franchises (TMDB collection ids; Marvel = company 420)
fr=[('Marvel','🦸',None),('Star Wars','⚔️',10),('Harry Potter','🧙',1241),('Lord of the Rings','💍',119),('The Hobbit','🐉',121938),
    ('James Bond','🍸',645),('Mission: Impossible','💣',87359),('Fast & Furious','🏎️',9485),('Jurassic Park','🦖',328),('Indiana Jones','🤠',84),
    ('Back to the Future','⏰',264),('Pirates of the Caribbean','🏴‍☠️',295),('The Dark Knight','🦇',263),('John Wick','🕴️',404609),('The Matrix','💊',2344),
    ('The Godfather','🌹',230),('The Hunger Games','🏹',131635),('Home Alone','🏠',9888)]
F=[]
for t,e,i in fr:
    if i is None: F.append(folder(t,e,[tm('COMPANY',420,'Newest','primary_release_date.desc'),tm('COMPANY',420,'Popular','popularity.desc')]))
    else: F.append(folder(t,e,[tm('COLLECTION',i,'In Order','original')]))
# Decades
dec=[('2020s','🆕','2020-01-01','2029-12-31',500),('2010s','📱','2010-01-01','2019-12-31',1000),('2000s','💿','2000-01-01','2009-12-31',1000),
     ('1990s','📼','1990-01-01','1999-12-31',1000),('1980s','🕹️','1980-01-01','1989-12-31',500),('1970s','🕺','1970-01-01','1979-12-31',300)]
D=[folder(t,e,[disc('Popular','popularity.desc',releaseDateGte=a,releaseDateLte=b,voteCountGte=200),
               disc('Top Rated','vote_average.desc',releaseDateGte=a,releaseDateLte=b,voteCountGte=v),
               disc('Bollywood','popularity.desc',releaseDateGte=a,releaseDateLte=b,voteCountGte=20,withOriginalLanguage='hi')]) for t,e,a,b,v in dec]
# Genres
gen=[('Sci-Fi','🚀','878'),('Romance','❤️','10749'),('Crime','🚔','80'),('Action','💥','28'),('Comedy','😂','35'),('Rom-Com','💕','10749,35'),
     ('Thriller','🕵️','53'),('Horror','👻','27'),('Drama','🎭','18'),('Family','👨‍👩‍👧','10751'),('Animation','🎨','16'),('War','🎖️','10752')]
G=[folder(t,e,[disc('Popular','popularity.desc',withGenres=g,voteCountGte=200),disc('Top Rated','vote_average.desc',withGenres=g,voteCountGte=1000),
               disc('Newest','primary_release_date.desc',withGenres=g,voteCountGte=100)]) for t,e,g in gen]
# Themes (TMDB keywords)
th=[('Christmas','🎄','207317'),('Musicals','🎵','4344'),('Sports Movies','🏅','6075'),('Space','🪐','9882'),('Heists','💰','10051'),('Superheroes','🦸','9715'),
    ('Spies','🕶️','470'),('Presidents','🇺🇸','833|365774|8986'),('Courtroom','⚖️','33519'),('Coming of Age','🎒','10683'),('Dystopia','🌆','4565')]
T=[folder(t,e,[disc('Popular','popularity.desc',withKeywords=k,voteCountGte=100),disc('Top Rated','vote_average.desc',withKeywords=k,voteCountGte=300)]) for t,e,k in th]

# Non-fiction / True Stories
N=[folder('Based on a True Story','📖',[disc('Popular','popularity.desc',withKeywords='9672',voteCountGte=200),disc('Top Rated','vote_average.desc',withKeywords='9672',voteCountGte=500)]),
   folder('Biopics','🎞️',[disc('Popular','popularity.desc',withKeywords='5565|14641',voteCountGte=100),disc('Top Rated','vote_average.desc',withKeywords='5565|14641',voteCountGte=300)]),
   folder('True Crime','🔎',[disc('Movies','popularity.desc',withKeywords='33722',voteCountGte=50),disc('Series','popularity.desc','TV',withKeywords='33722',voteCountGte=20)]),
   folder('History','🏛️',[disc('Popular','popularity.desc',withGenres='36',voteCountGte=200),disc('Top Rated','vote_average.desc',withGenres='36',voteCountGte=500)]),
   folder('Documentaries','🎥',[disc('Popular','popularity.desc',withGenres='99',voteCountGte=100),disc('Top Rated','vote_average.desc',withGenres='99',voteCountGte=300)]),
   folder('Docuseries','📺',[disc('Popular','popularity.desc','TV',withGenres='99',withoutGenres='10764|10767',voteCountGte=50),disc('Top Rated','vote_average.desc','TV',withGenres='99',withoutGenres='10764|10767',voteCountGte=200)])]
# Stars / Directors
def ppl(kind,lst,emo):
    return [folder(n,emo,[tm(kind,i,'Most Famous','vote_count.desc'),tm(kind,i,'Top Rated','vote_average.desc'),tm(kind,i,'Newest','primary_release_date.desc')]) for n,i in lst]
S=ppl('PERSON',[('Tom Hanks',31),('Tom Cruise',500),('Leonardo DiCaprio',6193),('Denzel Washington',5292),('Matthew McConaughey',10297),('Jake Gyllenhaal',131),
               ('Shah Rukh Khan',35742),('Aamir Khan',52763),('Amitabh Bachchan',35780),('Hrithik Roshan',78749),('Deepika Padukone',53975),
               ('Priyanka Chopra',77234),('Alia Bhatt',1108120)],'⭐')
R=ppl('DIRECTOR',[('Christopher Nolan',525),('Steven Spielberg',488),('Denis Villeneuve',137427),('Quentin Tarantino',138),('Martin Scorsese',1032),('Greta Gerwig',45400),('James Cameron',2710),('Guillermo del Toro',10828),('Wes Anderson',5655),('Hayao Miyazaki',608),
                 ('Rajkumar Hirani',85675),('Sanjay Leela Bhansali',42804),('Zoya Akhtar',80386),('Karan Johar',35736)],'🎬')
# Awards (AIOMetadata rows)
A=[folder('Oscars','🏆',[aio('mdblist.110942','Best Picture Winners'),aio('mdblist.105612','Best Picture Nominees')]),
   folder('Emmys','📺',[aio('mdblist.244483','Emmy Winners','series')]),
   folder('Golden Globes','🌐',[aio('mdblist.224208','Best Picture Winners')]),
   folder('BAFTA','🎭',[aio('mdblist.210162','Best Film Winners')]),
   folder("Cannes",'🌴',[aio('mdblist.230471',"Palme d'Or Winners")])]
for f in A: f['catalogSources']=[{k:v for k,v in s.items() if k!='provider'} for s in f['sources']]

# Kids / Studios / TV
def comp(title,ids,emo=''):
    return folder(title,emo,[disc('Popular','popularity.desc',withCompanies=ids,voteCountGte=50),disc('Top Rated','vote_average.desc',withCompanies=ids,voteCountGte=200),
                             disc('Newest','primary_release_date.desc',withCompanies=ids,voteCountGte=20)])
K=[folder('Kids TV','',[disc('Popular','popularity.desc','TV',withGenres='10762',voteCountGte=20),disc('Top Rated','vote_average.desc','TV',withGenres='10762',voteCountGte=100)]),
   folder('Animated Movies','',[disc('Popular','popularity.desc',withGenres='16,10751',voteCountGte=200),disc('Top Rated','vote_average.desc',withGenres='16,10751',voteCountGte=1000),disc('Newest','primary_release_date.desc',withGenres='16,10751',voteCountGte=50)]),
   comp('Pixar','3'),comp('Disney Animation','6125|158526'),comp('DreamWorks','521'),comp('Illumination','6704'),comp('Studio Ghibli','10342')]
ST=[comp('A24','41077|293354'),comp('Neon','90733'),comp('Searchlight','43|127929'),comp('Blumhouse','3172'),
    comp('Yash Raj Films','1569'),comp('Dharma Productions','19146'),comp('Red Chillies','2343')]
def tvk(title,**f):
    return folder(title,'',[disc('Popular','popularity.desc','TV',voteCountGte=20,**f),disc('Top Rated','vote_average.desc','TV',voteCountGte=100,**f)])
CT=[tvk('Late Night & Talk',withGenres='10767',withOriginalLanguage='en'),
    tvk('News & Current Affairs',withGenres='10763',withOriginCountry='US|GB'),
    tvk('Sketch Comedy',withKeywords='156203',withOriginalLanguage='en'),
    folder('Stand-up','',[disc('Popular Specials','popularity.desc',withKeywords='9716',voteCountGte=20)]+
        [tm('PERSON',i,n,'vote_count.desc') for n,i in [('Gabriel "Fluffy" Iglesias',86498),('Hasan Minhaj',552252),('Trevor Noah',131133),('Vir Das',119828),('Nate Bargatze',1337794),('John Mulaney',933558),
          ('Jim Gaffigan',84407),('Sebastian Maniscalco',299743),('Ali Wong',591835),('Taylor Tomlinson',2534682),('Jerry Seinfeld',16377),
          ('Dave Chappelle',4169),('Bill Burr',109708),('Zakir Khan',1835237)]]),
    folder('Sitcoms','',[disc('Popular','popularity.desc','TV',withKeywords='193171',withoutGenres='16',voteCountGte=200),
                         disc('Comfort Classics','vote_count.desc','TV',withKeywords='193171',withoutGenres='16',voteCountGte=200,releaseDateLte='2012-12-31'),
                         disc('Top Rated','vote_average.desc','TV',withKeywords='193171',withoutGenres='16',voteCountGte=500)]),
    tvk('Hindi Comedy & Talk',withGenres='10767',withOriginalLanguage='hi')]
CT[-1]['sources'][0]['filters']['voteCountGte']=1; CT[-1]['sources'][1]['filters']['voteCountGte']=5
GSK='4325|279883|6784'
UN=[folder('Game Shows','',[disc('Popular','popularity.desc','TV',withKeywords=GSK,voteCountGte=3,withOriginalLanguage='en'),
                            disc('Top Rated','vote_average.desc','TV',withKeywords=GSK,voteCountGte=50,withOriginalLanguage='en'),
                            disc('Hindi','popularity.desc','TV',withKeywords=GSK,withOriginalLanguage='hi')]),
    folder('Cooking & Baking','',[disc('Baking','popularity.desc','TV',withKeywords='182282|240810',withGenres='10764',voteCountGte=5),
                                  disc('Cooking','popularity.desc','TV',withKeywords='1918',withoutGenres='16',voteCountGte=20),
                                  disc('Top Rated','vote_average.desc','TV',withKeywords='1918|182282|240810',withGenres='10764',voteCountGte=50)]),
    folder('Reality & Talent','',[disc('Singing','popularity.desc','TV',withKeywords='186120',withOriginalLanguage='en',voteCountGte=10),
                                  disc('Other Talent','popularity.desc','TV',withKeywords='8290|210417|10104',withoutKeywords='186120|824|305127',withOriginalLanguage='en',voteCountGte=10),
                                  disc('Competitions','popularity.desc','TV',withGenres='10764',withKeywords='271',withoutKeywords='186120|8290|210417|10104|824|305127|4325',withOriginalLanguage='en',voteCountGte=20)]),
    tvk('Travel',withKeywords='9935',withGenres='99|10764',withoutGenres='16|10765'),
    folder('Home & DIY','',[disc('Popular','popularity.desc','TV',withKeywords='182804|231230|203925|181602|273139|179867',withoutGenres='16|18|35',voteCountGte=5),
                            disc('Top Rated','vote_average.desc','TV',withKeywords='182804|231230|203925|181602|273139|179867',withoutGenres='16|18|35',voteCountGte=20)]),
    folder('Shark Tank & Business','',[disc('Popular','popularity.desc','TV',withKeywords='171068|160483',withGenres='10764',voteCountGte=3)]),
    folder('Hindi Reality','',[disc('Popular','popularity.desc','TV',withGenres='10764',withOriginalLanguage='hi',voteCountGte=1),
                               disc('Top Rated','vote_average.desc','TV',withGenres='10764',withOriginalLanguage='hi',voteCountGte=10)])]

R2=[folder('IMDb Top 250','',[aio('mdblist.57005','IMDb Top 250')]),folder('IMDb Top 250 TV','',[aio('mdblist.101882','IMDb Top 250 TV','series')]),folder('Rotten Tomatoes Top 300','',[aio('mdblist.103885','Rotten Tomatoes Top 300')]),
    folder('Letterboxd Top 500','',[aio('letterboxd.8HjM','Letterboxd Top 500')])]
for f in R2: f['catalogSources']=[{k:v for k,v in s.items() if k!='provider'} for s in f['sources']]
out=[keep['📺 Streaming Services'],coll('⭐ Top Ranked',R2),coll('🍿 Franchises',F),coll('🕰️ Decades',D),coll('🎭 Genres',G),coll('✨ Themes',T),coll('📖 True Stories',N),
     coll('🌟 Stars',S),coll('🎬 Directors',R),coll('🏆 Awards',A),coll('👶 Kids',K),coll('🏢 Studios',ST),coll('🎙️ Comedy & Talk',CT),coll('🎲 Unscripted',UN),keep['🏟️ Sports'],(keep.get('🇮🇳 Hindi') or coll('🇮🇳 Hindi',[]))]
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)
for c in out: print(c['title'],len(c['folders']))

FL='https://cdn.jsdelivr.net/gh/microsoft/fluentui-emoji@main/assets/'
def fl(name,default=False):
    from urllib.parse import quote
    f=name.lower().replace(' ','_')
    return FL+quote(name)+('/Default/3D/'+f+'_3d_default.png' if default else '/3D/'+f+'_3d.png')
M='https://is1-ssl.mzstatic.com/image/thumb/'
IMG={
 # Top Ranked (app icons)
 'IMDb Top 250':M+'Purple211/v4/6a/42/d5/6a42d57b-d9ac-f744-27a2-bdc479f22a48/IMDbAppIcon-0-0-1x_U007epad-0-1-0-sRGB-85-220.png/512x512bb.jpg', 'IMDb Top 250 TV':M+'Purple211/v4/6a/42/d5/6a42d57b-d9ac-f744-27a2-bdc479f22a48/IMDbAppIcon-0-0-1x_U007epad-0-1-0-sRGB-85-220.png/512x512bb.jpg',
 'Rotten Tomatoes Top 300':M+'Purple211/v4/1f/94/d3/1f94d30a-36b0-f0e4-d47c-de6250a2b930/AppIcon-0-0-1x_U007emarketing-0-11-0-85-220.png/512x512bb.jpg',
 'Letterboxd Top 500':M+'Purple221/v4/cd/57/70/cd5770f5-6216-aec5-7098-175103f33d45/AppIcon-0-0-1x_U007emarketing-0-8-0-sRGB-85-220.png/512x512bb.jpg',
 # Franchises
 'Marvel':fl('Shield'),'Star Wars':fl('Crossed swords'),'Harry Potter':fl('Magic wand'),'Lord of the Rings':fl('Ring'),'The Hobbit':fl('Dragon'),
 'James Bond':fl('Cocktail glass'),'Mission: Impossible':fl('Bomb'),'Fast & Furious':fl('Racing car'),'Jurassic Park':fl('T-rex'),'Indiana Jones':fl('Cowboy hat face'),
 'Back to the Future':fl('Alarm clock'),'Pirates of the Caribbean':fl('Pirate flag'),'The Dark Knight':fl('Bat'),'John Wick':fl('Dog'),'The Matrix':fl('Pill'),
 'Toy Story':fl('Teddy bear'),'Shrek':fl('Ogre'),'The Godfather':fl('Rose'),'The Hunger Games':fl('Bow and arrow'),'Home Alone':fl('House'),
 # Decades
 '2020s':fl('Mobile phone'),'2010s':fl('Laptop'),'2000s':fl('Optical disk'),'90s':fl('Videocassette'),'80s':fl('Joystick'),'70s':fl('Radio'),
 # Genres
 'Action':fl('Collision'),'Comedy':fl('Face with tears of joy'),'Rom-Com':fl('Two hearts'),'Romance':fl('Red heart'),'Thriller':fl('Detective',True),'Horror':fl('Ghost'),
 'Sci-Fi':fl('Rocket'),'Animation':fl('Artist palette'),'Crime':fl('Police car light'),'Drama':fl('Performing arts'),'Family':fl('Teddy bear'),'War':fl('Military medal'),
 # Themes
 'Heists':fl('Money bag'),'Superheroes':fl('High voltage'),'Spies':fl('Ninja',True),'Courtroom':fl('Balance scale'),'Sports Movies':fl('Sports medal'),'Space':fl('Ringed planet'),
 'Coming of Age':fl('Backpack'),'Christmas':fl('Christmas tree'),'Musicals':fl('Musical note'),'Dystopia':fl('Cityscape'),
 # True Stories
 'Based on a True Story':fl('Open book'),'Biopics':fl('Film frames'),'True Crime':fl('Magnifying glass tilted left'),'History':fl('Classical building'),
 'Documentaries':fl('Movie camera'),'Docuseries':fl('Television'),
 # Awards
 'Oscars':fl('Trophy'),'Golden Globes':fl('Crystal ball'),'BAFTA':fl('Performing arts'),'Cannes':fl('Palm tree'),
 # Hindi
 'Movies':fl('Clapper board'),
 'Late Night & Talk':fl('Night with stars'),'Sketch Comedy':fl('Clown face'),'Sitcoms':fl('Couch and lamp'),'Stand-up Specials':fl('Microphone'),'News & Current Affairs':fl('Newspaper'),
 'Game Shows':fl('Game die'),'Reality Competitions':fl('Trophy'),'Cooking & Food':fl('Cooking'),'Home & DIY':fl('Hammer and wrench'),'Travel':fl('Airplane'),'Throwback':fl('Film projector'),'Shows':fl('Television'),
}
STAR=fl('Glowing star'); DIR=fl('Clapper board')
for c in out:
    for f in c['folders']:
        if c['title'] in ('🌟 Stars',): f['coverImageUrl']=STAR
        elif c['title']=='🎬 Directors': f['coverImageUrl']=DIR
        elif f['title'] in IMG and c['title'] not in ('📺 Streaming Services','🏟️ Sports'): f['coverImageUrl']=IMG[f['title']]
        if f.get('coverImageUrl'): f['tileShape']='SQUARE'
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)

TP='https://image.tmdb.org/t/p/w600_and_h900_bestv2/'
PS={'Sci-Fi':'yQvGrMoipbRoddT0ZR8tPoR7NfX','Romance':'uDO8zWDhfWwoFdKS4fzkUJt0Rf0','Crime':'nT97ifVT2J1yMQmeq20Qblg61T','Action':'ulcAi4dKpAjHwYGS08vNyx9H6I9',
 'Comedy':'ek8e8txUyUwd2BNqj6lFEerJfbq','Rom-Com':'1XxL4LJ5WHdrcYcihEZUCgNCpAW','Thriller':'ts996lKsxvjkO2yiYG0ht4qAicO','Horror':'tFXcEccSQMf3lfhfXKSU9iRBpa3','Drama':'Cw4hIUIAmSYfK9QfaUW5igp9La',
 'Family':'1OJ9vkD5xPt3skC6KguyXAgagRZ','Animation':'iiZZdoQBEYBv6id8su7ImL0oCbD','War':'iZf0KyrE25z1sage4SYFLCCrMi9','Christmas':'oOleziEempUPu96jkGs0Pj6tKxj','Musicals':'b9CeobiihCx1uG1tpw8hXmpi7nm',
 'Sports Movies':'raayaQ9WTUGolsYHPWc2bGonu58','Space':'5BHuvQ6p9kfc091Z8RiFNhCwL4b','Heists':'hQQCdZrsHtZyR6NbKH2YyCqd2fR','Superheroes':'jtDv3lCnST0fZRvdYFwR5CVwK2x','Spies':'lMrxYKKhd4lqRzwUHAy5gcx9PSO',
 'Courtroom':'rLOk4z9zL1tTukIYV56P94aZXKk','Coming of Age':'gl66K7zRdtNYGrxyS2YDUP5ASZd','Dystopia':'gajva2L0rPYkEWjzgFlBXCAVBE5','Based on a True Story':'ctjEj2xM32OvBXCq8zAdK3ZrsAj',
 'Biopics':'8Gxv8gSFCU0XGDykEGv7zR1n2ua','History':'sF1U4EUQS8YHUYjNl3pMGNIQyr0','Documentaries':'v4QfYZMACODlWul9doN9RxE99ag','1970s':'lxM6kqilAdpdhqUl2biYp5frUxE','1980s':'an0nD6uq6byfxXCfk6lQBzdL2J1',
 '1990s':'9xjZS2rlVxm8SFx8kPC3aIGCOYQ','2000s':'aDb548BOkFfI4nFm0kx8A3Ezh7H','2010s':'ljsZTbVsrQSqZgWeep2B1QiDKuh','2020s':'v1tRXZ4JtD2Iv6fjkPvT4GiwslV','Christopher Nolan':'Ag2B2KHKQPukjH7WutmgnnSNurZ',
 'Steven Spielberg':'uqx37cS8cpHg8U35f9U5IBlrCV3','Denis Villeneuve':'6izwz7rsy95ARzTR3poZ8H6c5pp','Quentin Tarantino':'vQWk5YBFWF4bZaofAbv0tShwBvQ','Martin Scorsese':'9OkCLM73MIU2CrKZbqiT8Ln1wY2',
 'Greta Gerwig':'iuFNMS8U5cb6xfzi51Dbkovj7vM','Rajkumar Hirani':'66A9MqXOyVFCssoloscw79z8Tew','Sanjay Leela Bhansali':'4IJObbE9c3rO0bZxMwMtt5n9g2n','Zoya Akhtar':'hKO9O715wYxjkQSEv47giCYcyO8',
 'Karan Johar':'5FmtHHDGPofW5Zjns1EM1D8503c','Cannes':'ekstpH614fwDX8DUln1a2Opz0N8','Stand-up':'ku1UvTWYvhFQbSesOD6zteY7bXT','Movies':'yNX9lFRAFeNLNRIXdqZK9gYrYKa','Decades':'ya9bwgqA4eNl5bQ9QqS0jcmRoBS'}
TV='https://artworks.thetvdb.com/banners/'
PT={'True Crime':TV+'posters/303210-2.jpg','Docuseries':TV+'posters/318408-1.jpg','Late Night & Talk':TV+'posters/270261-2.jpg','News & Current Affairs':TV+'posters/73290-2.jpg',
 'Sketch Comedy':TV+'posters/76177-4.jpg','Sitcoms':TV+'posters/73244-1.jpg','Hindi Comedy & Talk':TV+'series/310679/posters/60212baf6e756.jpg','Game Shows':TV+'v4/series/77075/posters/68c412876d3f4.jpg',
 'Cooking & Baking':TV+'posters/184871-6.jpg','Reality & Talent':TV+'v4/series/247824/posters/695fcd755b753.jpg','Travel':TV+'v4/series/425498/posters/67d1a84277509.jpg',
 'Home & DIY':TV+'posters/254292-3.jpg','Shark Tank & Business':TV+'posters/100981-1.jpg','Hindi Reality':TV+'v4/series/161871/posters/6071d5ee38746.jpg','Shows':TV+'v4/series/379446/posters/64f21230a4f0c.jpg'}
POSTER={'Marvel':TP+'RYMX2wcKCBAr24UyPD7xwmjaTn.jpg','Star Wars':TP+'fai0rspsNeJCS69wHNjOdWxcI7P.jpg','Harry Potter':TP+'wuMc08IPKEatf9rnMNXvIDxqP4W.jpg',
 'Lord of the Rings':TP+'6oom5QYQ2yQTMJIbnvbkBL9cHo6.jpg','The Hobbit':TP+'yHA9Fc37VmpUA5UncTxxo3rTGVA.jpg','James Bond':TP+'d0IVecFQvsGdSbnMAHqiYsNYaJT.jpg',
 'Mission: Impossible':TP+'AkJQpZp9WoNdj7pLYSj1L0RcMMN.jpg','Fast & Furious':TP+'gqY0ITBgT7A82poL9jv851qdnIb.jpg','Jurassic Park':TP+'oU7Oq2kFAAlGqbU4VoAE36g4hoI.jpg',
 'Indiana Jones':TP+'ceG9VzoRAVGwivFU403Wc3AHRys.jpg','Back to the Future':TP+'vN5B5WgYscRGcQpVhHl6p9DDTP0.jpg','Pirates of the Caribbean':TP+'poHwCZeWzJCShH7tOjg8RIoyjcw.jpg',
 'The Dark Knight':TP+'qJ2tW6WMUDux911r6m7haRef0WH.jpg','John Wick':TP+'wXqWR7dHncNRbxoEGybEy7QTe9h.jpg','The Matrix':TP+'dXNAPwY7VrqMAo51EKhhCJfaGb5.jpg',
 'The Godfather':TP+'3bhkrj58Vtu7enYsRolD1fZdja1.jpg','The Hunger Games':TP+'apa5G43Hha7kH7wJG0gkkHT7FA9.jpg','Home Alone':TP+'onTSipZ8R3bliBdKfPtsDuHTdlL.jpg',
 
 'A24':TP+'u68AjlvlutfEIcpmbYpKcdi09ut.jpg','Neon':TP+'cgXk2tNYhJZLXdBDO5DidAVzQ82.jpg','Searchlight':TP+'eWdyYQreja6JGCzqHWXpWHDrrPo.jpg','Blumhouse':TP+'d9nBoowhjiiYc4FBNtQkPY7c11H.jpg',
 'Yash Raj Films':TP+'lfRkUr7DYdHldAqi3PwdQGBRBPM.jpg','Dharma Productions':TP+'eJrD94E1msYEa0DygvkvdEKpChm.jpg','Red Chillies':TP+'jFt1gS4BGHlK8xt76Y81Alp4dbt.jpg',
 'Kids TV':'https://artworks.thetvdb.com/banners/v4/series/353546/posters/62f417bda9cdf.jpg','Animated Movies':TP+'m5MDZOIFEFlxGiLuAzWzFSsWcye.jpg','Pixar':TP+'uXDfjJbdP4ijW5hWSBrPrlKpxab.jpg',
 'Disney Animation':TP+'itAKcobTYGpYT8Phwjd8c9hleTo.jpg','DreamWorks':TP+'zscUsmzDJFZjUY8f8BQqMSWlmNQ.jpg','Illumination':TP+'b1BT309QWjtFUlJPLmXmrcHOWEL.jpg','Studio Ghibli':TP+'jUo8cNmU400WtZiJss45HNXlQ2e.jpg',
 'Oscars':'https://artworks.thetvdb.com/banners/posters/85269-1.jpg','Golden Globes':'https://artworks.thetvdb.com/banners/posters/127021-1.jpg',
 'BAFTA':'https://artworks.thetvdb.com/banners/v4/series/235941/posters/65ddc6601000e.jpg','Cannes':TP+'7IiTTgloJzvGI1TAYymCfbfl3vT.jpg'}
SORDER=['Apple TV+','Disney+','HBO Max','Prime Video','Netflix','Hulu','Peacock','Paramount+']
for k,v in PS.items(): POSTER.setdefault(k,TP+v+'.jpg')
POSTER['Cannes']=TP+PS['Cannes']+'.jpg'
POSTER.update(PT)
for c in out:
    if c['title']=='📺 Streaming Services':
        c['folders'].sort(key=lambda f:SORDER.index(f['title']))
    for f in c['folders']:
        f['hideTitle']=False
        if c['title'] not in ('📺 Streaming Services','🏟️ Sports','⭐ Top Ranked','🌟 Stars') and f['title'] in POSTER:
            f['coverImageUrl']=POSTER[f['title']]; f['tileShape']='POSTER'
        elif f.get('coverImageUrl'): f['tileShape']='SQUARE'
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)

missing=[(c['title'],f['title']) for c in out for f in c['folders'] if not f.get('coverImageUrl')]
print('missing images:',missing)

from urllib.parse import quote
PK=json.load(open(__import__('os').path.expanduser('~/gen/picks.json')))
def crop(path): return 'https://images.weserv.nl/?url='+quote('upload.wikimedia.org/wikipedia/commons/'+path.replace('%28','(').replace('%29',')'),safe='')+'&w=400&h=400&fit=cover&output=jpg'
def logo(path,bg='f2f2f2'):
    inner='images.weserv.nl/?url='+quote('image.tmdb.org/t/p/w500'+path,safe='')+'&w=300&h=200&fit=inside&output=png'
    return 'https://images.weserv.nl/?url='+quote(inner,safe='')+'&w=400&h=400&fit=contain&we&cbg='+bg+'&bg='+bg+'&output=jpg'
LOGO={'A24':'/1ZXsGaFPgrgS6ZZGS37AqD5uU12.png','Neon':'/3K9wCZTyDgop3ITK1rDi6T2PckE.png','Searchlight':'/7DLKyL15ETI9645XSr9JcbMV79c.png','Blumhouse':'/rzKluDcRkIwHZK2pHsiT667A2Kw.png',
 'Yash Raj Films':'/lvzN86o3jrP44DIvn4SMBLOl9PF.png','Dharma Productions':'/5Ff25ornzVNhm5skuAvMAR556NB.png','Red Chillies':'/fkrlAFxgAtIHgYJGIQcDggeucKV.png',
 'Pixar':'/1TjvGVDMYsj6JBxOAkUHpPEwLf7.png','Disney Animation':'/tzsMJBJZINu7GHzrpYzpReWhh66.png','DreamWorks':'/3BPX5VGBov8SDqTV7wC1L1xShAS.png','Illumination':'/fOG2oY4m1YuYTQh4bMqqZkmgOAI.png','Studio Ghibli':'/uFuxPEZRUcBTEiYIxjHJq62Vr77.png'}
SKIP=('📺 Streaming Services','🏟️ Sports','⭐ Top Ranked','🍿 Franchises','🌟 Stars','🇮🇳 Hindi')
for c in out:
    if c['title'] in SKIP: continue
    for f in c['folders']:
        t=f['title']; url=None
        if t in LOGO: url=logo(LOGO[t])
        elif c['title']=='🎬 Directors': url=crop(PK['Directors'])
        elif t in PK: url=crop(PK[t])
        if url: f['coverImageUrl']=url; f['tileShape']='SQUARE'
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)
left=[(c['title'],f['title'],(f.get('coverImageUrl') or '')[:60]) for c in out if c['title'] not in SKIP for f in c['folders'] if 'weserv' not in (f.get('coverImageUrl') or '')]
print('NOT UPDATED:',left)

# ---- v3 tiles: clean text tiles for categories (placehold.co), logos for studios, user-picked images ----
from urllib.parse import quote as _q
def TXT(t,bg,fg,font):
    t=t.replace('Home & DIY','Home\n& DIY') if t=='Home & DIY' else t
    words=t.split(' ')
    if len(t)>10 and len(words)>1:
        mid=len(words)//2 if len(words)>2 else 1
        t=' '.join(words[:mid])+'\n'+' '.join(words[mid:])
    return f"https://placehold.co/400x400/{bg}/{fg}/png?text={_q(t,safe='').replace('%0A','%5Cn')}&font={font}"
STYLE={'🕰️ Decades':('111827','fbbf24','playfair-display'),'🎭 Genres':('7f1d1d','ffffff','oswald'),'✨ Themes':('1e3a8a','ffffff','oswald'),
       '📖 True Stories':('064e3b','ffffff','playfair-display'),'🌟 Stars':('312e81','fde68a','playfair-display'),'🎬 Directors':('18181b','ffffff','playfair-display'),
       '🎙️ Comedy & Talk':('7c2d12','ffffff','oswald'),'🎲 Unscripted':('581c87','ffffff','oswald'),'👶 Kids':('0e7490','ffffff','poppins'),'🇮🇳 Hindi':('ff9933','1f2937','poppins')}
USER_IMG={('🇮🇳 Hindi','Movies'):'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRbfUMHfTy6icvfLsGcG_XSP4n_FZ9eCVvO3qGN6_YuhQ&s=10',
          ('🏆 Awards','Cannes'):'https://images.weserv.nl/?url='+_q('platform.vox.com/wp-content/uploads/sites/2/chorus/uploads/chorus_asset/file/16195035/cannes2019.jpg',safe='')+'&w=400&h=600&fit=cover&output=jpg'}
for c in out:
    for f in c['folders']:
        k=(c['title'],f['title'])
        if k in USER_IMG:
            f['coverImageUrl']=USER_IMG[k]; f['tileShape']='POSTER' if c['title']=='🏆 Awards' else 'SQUARE'; continue
        if c['title'] in STYLE and f['title'] not in LOGO:
            bg,fg,font=STYLE[c['title']]
            label=f['title'].replace('Gabriel "Fluffy" Iglesias','Fluffy')
            f['coverImageUrl']=TXT(label,bg,fg,font); f['tileShape']='SQUARE'; f['hideTitle']=True
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)
print('text tiles:',sum('placehold.co' in (f.get('coverImageUrl') or '') for c in out for f in c['folders']))

# ---- v4: user-supplied star photos, merge Top Ranked + Awards, folder order ----
STAR_IMG={  # photo links Ayush supplied
 'Shah Rukh Khan':'https://media.themoviedb.org/t/p/w600_and_h900_face/tKeQhSyXyzlzxNtxFq24iIvzXrC.jpg',
 'Aamir Khan':'https://media.themoviedb.org/t/p/w600_and_h900_face/6uiZSwi2kvd1jZ7X7Xz9W9VGuV4.jpg',
 'Amitabh Bachchan':'https://media.themoviedb.org/t/p/w600_and_h900_face/u69PvpWqGkywSm0YjFiw77j9eqS.jpg',
 'Matthew McConaughey':'https://media.themoviedb.org/t/p/w600_and_h900_face/lCySuYjhXix3FzQdS4oceDDrXKI.jpg',
 'Jake Gyllenhaal':'https://media.themoviedb.org/t/p/w600_and_h900_face/ct2Gh2sJSxd4yaMrSsqSt1HpIC3.jpg',
 'Denzel Washington':'https://media.themoviedb.org/t/p/w600_and_h900_face/jj2Gcobpopokal0YstuCQW0ldJ4.jpg',
 'Leonardo DiCaprio':'https://media.themoviedb.org/t/p/w600_and_h900_face/wo2hJpn04vbtmh0B9utCFdsQhxM.jpg',
 'Tom Cruise':'https://media.themoviedb.org/t/p/w600_and_h900_face/maf8PhSvDCdEwjEMbYfGpojR5RP.jpg',
 'Tom Hanks':'https://media.themoviedb.org/t/p/w600_and_h900_face/oFvZoKI6lvU03n4YoNGAll9rkas.jpg',
 'Alia Bhatt':'https://media.themoviedb.org/t/p/w600_and_h900_face/lAgBZgHKTo6amIO9CfNxUbm1usH.jpg',
 'Priyanka Chopra':'https://media.themoviedb.org/t/p/w600_and_h900_face/hh48u9scic0nITGtzi9b6rJeAtT.jpg',
 'Deepika Padukone':'https://media.themoviedb.org/t/p/w600_and_h900_face/rzvvBQ0r6oiqDdzcsdTRB7jN4Rx.jpg',
 'Hrithik Roshan':'https://media.themoviedb.org/t/p/w600_and_h900_face/d7XGTvyYgmrsA05XOn1YtxYcuY1.jpg',
}
def sq(u): return 'https://images.weserv.nl/?url='+_q(u.replace('https://',''),safe='')+'&w=400&h=400&fit=cover&a=attention&output=jpg'
byt={c['title']:c for c in out}
for f in byt['🌟 Stars']['folders']:   # Stars use portrait tiles so people photos fit
    f['tileShape']='POSTER'
    if f['title'] in STAR_IMG: f['coverImageUrl']=STAR_IMG[f['title']]; f['hideTitle']=False
    elif 'placehold.co/400x400' in f.get('coverImageUrl',''): f['coverImageUrl']=f['coverImageUrl'].replace('/400x400/','/400x600/')
tr=byt.pop('⭐ Top Ranked',None); aw=byt.pop('🏆 Awards',None)
if tr and aw:
    for f in aw['folders']:
        if f.get('coverImageUrl') and 'placehold' not in f['coverImageUrl']:
            u=f['coverImageUrl']
            if 'weserv' in u: u=u.replace('&w=400&h=600','&w=400&h=400')
            else: u=sq(u)
            f['coverImageUrl']=u
        f['tileShape']='SQUARE'
    merged=dict(aw); merged['title']='🏆 Top Ranked & Awards'; merged['folders']=tr['folders']+aw['folders']
    byt['🏆 Top Ranked & Awards']=merged
    for f in merged['folders']:
        if f['title']=='Emmys':
            f['coverImageUrl']='https://images.weserv.nl/?url='+_q('artworks.thetvdb.com/banners/posters/115021-3.jpg',safe='')+'&w=400&h=400&fit=cover&a=attention&output=jpg'; f['tileShape']='SQUARE'
ORDER=['🏟️ Sports','📺 Streaming Services','🎭 Genres','🇮🇳 Hindi','✨ Themes','🕰️ Decades','📖 True Stories','🎙️ Comedy & Talk','🎲 Unscripted',
       '🏆 Top Ranked & Awards','🏢 Studios','🍿 Franchises','👶 Kids','🎬 Directors','🌟 Stars']
out=[byt[t] for t in ORDER if t in byt]+[c for t,c in byt.items() if t not in ORDER]
for c in out: c['pinToTop']=False
# ---- v5: own tiles hosted on GitHub (tv-tiles repo) via jsDelivr ----
import os as _os
_T=_os.path.expanduser('~/mnt/COMPUTER-SCIENCE/tv-tiles')
_U=_os.path.join(_T,'github_user.txt')
if _os.path.exists(_U):
    _user=open(_U).read().strip(); _m=json.load(open(_os.path.join(_T,'tiles.json')))
    for c in out:
        for f in c['folders']:
            k=c['title']+'||'+f['title']
            if k in _m:
                f['coverImageUrl']=f'https://cdn.jsdelivr.net/gh/{_user}/tv-tiles@main/{_m[k]}'; f['hideTitle']=True
    print('github tiles:',sum(1 for c in out for f in c['folders'] if 'jsdelivr.net/gh/' in (f.get('coverImageUrl') or '')))
# ---- v6: director photos + kids images (Ayush's links), Unscripted order ----
DIR_IMG={'James Cameron':'https://media.themoviedb.org/t/p/w600_and_h900_face/9NAZnTjBQ9WcXAQEzZpKy4vdQto.jpg','Hayao Miyazaki':'https://media.themoviedb.org/t/p/w600_and_h900_face/ouhjt9KugzhWtdEyBPipihB3ic8.jpg','Wes Anderson':'https://media.themoviedb.org/t/p/w600_and_h900_face/s03CeUeC5yAXyB1acqP0zGNo2SC.jpg','Guillermo del Toro':'https://media.themoviedb.org/t/p/w600_and_h900_face/gldeyCtKcaqnK1v4Vu9vqayhzUQ.jpg','Karan Johar':'https://media.themoviedb.org/t/p/w600_and_h900_face/zip1x7OXOBxXxcdYvKOgw6MnAWm.jpg','Zoya Akhtar':'https://media.themoviedb.org/t/p/w600_and_h900_face/ukj424TfDZCrRwYwQVAWl2nJ3ON.jpg','Sanjay Leela Bhansali':'https://media.themoviedb.org/t/p/w600_and_h900_face/aQ1TFMLCvemgbfH5BkIwfg20mf4.jpg','Rajkumar Hirani':'https://media.themoviedb.org/t/p/w600_and_h900_face/wNnmF3mzG7kyaTYuFr5uMpHIJSw.jpg','Greta Gerwig':'https://media.themoviedb.org/t/p/w600_and_h900_face/dxKAhpkz4XNwmRzMG5QOpXjPZ1N.jpg','Martin Scorsese':'https://media.themoviedb.org/t/p/w600_and_h900_face/g3DjfKsgZQWZiw30I20hZVk1oMX.jpg','Quentin Tarantino':'https://media.themoviedb.org/t/p/w600_and_h900_face/1gjcpAa99FAOWGnrUvHEXXsRs7o.jpg','Denis Villeneuve':'https://media.themoviedb.org/t/p/w600_and_h900_face/433lXlkdMGXzrpwnKM4Ul1sln15.jpg','Steven Spielberg':'https://media.themoviedb.org/t/p/w600_and_h900_face/tZxcg19YQ3e8fJ0pOs7hjlnmmr6.jpg','Christopher Nolan':'https://media.themoviedb.org/t/p/w600_and_h900_face/xuAIuYSmsUzKlUMBFGVZaWsY3DZ.jpg',}
KIDS_IMG={'Kids TV':'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSewF4oFPSibOPsqdfj_JIq8LJlbPgE_vwfoJgYOO-riA&s=10',
          'Animated Movies':'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSvucDp9UcRWw8ML52Q395upcBEIeUeY1723Xs1ep7odQ&s=10'}
UN_ORDER=['Game Shows','Cooking & Baking','Reality & Talent','Hindi Reality','Travel','Shark Tank & Business','Home & DIY']
for c in out:
    for f in c['folders']:
        if c['title']=='🎬 Directors': f['tileShape']='POSTER'
        if c['title']=='🎬 Directors' and f['title'] in DIR_IMG: f['coverImageUrl']=DIR_IMG[f['title']]; f['tileShape']='POSTER'; f['hideTitle']='jsdelivr' in DIR_IMG[f['title']]
        if c['title']=='👶 Kids' and f['title'] in KIDS_IMG: f['coverImageUrl']=KIDS_IMG[f['title']]; f['tileShape']='SQUARE'; f['hideTitle']=False
    if c['title']=='🎲 Unscripted':
        c['folders'].sort(key=lambda f: UN_ORDER.index(f['title']) if f['title'] in UN_ORDER else 99)
# ---- v7: split Stars into American / Hindi, new stars, Top Ranked renames ----
T7='https://media.themoviedb.org/t/p/w600_and_h900_face/'
NEW={'Matt Damon':(1892,'aCvBXTAR9B1qRjIRzMBYhhbm1fR'),'Harrison Ford':(3,'pjBMJVPpcZK23Vt1nzr1zEBTWrP'),'Brad Pitt':(287,'ajNaPmXVVMJFg9GWmu6MJzTaXdV'),
     'Julia Roberts':(1204,'fQacAdIa1WUNChQ6FgEko13eqOA'),'Emma Stone':(54693,'mstXxlDqhoK0s0molsNpskJ1wLH'),'Zendaya':(505710,'cc5gOrkI2vO1sAWynTjCJ1S9qIn'),
     'Meryl Streep':(5064,'g5cVxQBAQ3AXt3LhdBXtbbN47Uc'),'Anne Hathaway':(1813,'s6tflSD20MGz04ZR2R1lZvhmC4Y'),'Tom Holland':(1136406,'jXNUz2higjqhQhf10TV9lMyJSce')}
US=['Matthew McConaughey','Tom Holland','Brad Pitt','Emma Stone','Jake Gyllenhaal','Harrison Ford','Matt Damon','Leonardo DiCaprio','Zendaya',
    'Tom Hanks','Meryl Streep','Denzel Washington','Anne Hathaway','Tom Cruise','Julia Roberts']
HI=['Shah Rukh Khan','Aamir Khan','Amitabh Bachchan','Hrithik Roshan','Deepika Padukone','Priyanka Chopra','Alia Bhatt']
_st=[c for c in out if c['title']=='🌟 Stars'][0]
_by={f['title']:f for f in _st['folders']}
for n,(pid,img7) in NEW.items():
    f=ppl('PERSON',[(n,pid)],'⭐')[0]; f['tileShape']='POSTER'
    if img7: f['coverImageUrl']=T7+img7+'.jpg'; f['hideTitle']=False
    else: f['coverImageUrl']='https://cdn.jsdelivr.net/gh/ayushgarg-ag/tv-tiles@main/stars/tom-holland.jpg'; f['hideTitle']=True
    _by[n]=f
_am=coll('🇺🇸 American Stars',[_by[n] for n in US],cid=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll:american-stars')))
_hi=coll('🇮🇳 Indian Stars',[_by[n] for n in HI],cid=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll:hindi-stars')))
_i=out.index(_st); out[_i:_i+1]=[_am,_hi]
RN={'IMDb Top 250':'IMDb Top Movies','IMDb Top 250 TV':'IMDb Top TV','Rotten Tomatoes Top 300':'Rotten Tomatoes Top','Letterboxd Top 500':'Letterboxd Top'}
for c in out:
    if c['title']=='🏆 Top Ranked & Awards':
        for f in c['folders']:
            if f['title']=='IMDb Top 250 TV':
                f['coverImageUrl']='https://trailerparkgroup.com/wp-content/uploads/2020/12/1018735262.jpg'; f['hideTitle']=False; f['tileShape']='SQUARE'
            if f['title'] in RN: f['title']=RN[f['title']]
for c in out: c['pinToTop']=False
# ---- v8: final folder order + fresh collection IDs (so every profile places them in file order) ----
ORDER8=['🏟️ Sports','🇮🇳 Hindi','🎭 Genres','✨ Themes','🏆 Top Ranked & Awards','🕰️ Decades','🎙️ Comedy & Talk','🎲 Unscripted','📖 True Stories',
        '🏢 Studios','📺 Streaming Services','🍿 Franchises','👶 Kids','🎬 Directors','🇺🇸 American Stars','🇮🇳 Indian Stars']
_bt={c['title']:c for c in out}
out=[_bt[t] for t in ORDER8 if t in _bt]+[c for c in out if c['title'] not in ORDER8]
for c in out:
    c['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll-v2:'+c['title'])); c['pinToTop']=False
# ---- v9: Hindi "Classics" tab -> "1980s & Earlier" ----
for c in out:
    if c['title']=='🇮🇳 Hindi':
        for f in c['folders']:
            for src in f['sources']:
                if src.get('catalogId')=='tmdb.discover.movie.hindi_classics.garg':
                    src['title']='1980s & Earlier'; src['catalogName']='1980s & Earlier Bollywood'
# ---- v10: awards first in Top Ranked & Awards; new Punjabi folder (Movies / Decades / Shows) ----
for c in out:
    if c['title']=='🏆 Top Ranked & Awards':
        AW=['Oscars','Emmys','Golden Globes','BAFTA','Cannes','IMDb Top Movies','IMDb Top TV','Rotten Tomatoes Top','Letterboxd Top']
        c['folders'].sort(key=lambda f: AW.index(f['title']) if f['title'] in AW else 99)
PA=dict(withOriginalLanguage='pa')
GH='https://cdn.jsdelivr.net/gh/ayushgarg-ag/tv-tiles@main/punjabi/'
_pm=folder('Movies','🎬',[disc('Popular','popularity.desc',voteCountGte=2,**PA),disc('New','primary_release_date.desc',voteCountGte=2,**PA),
                          disc('Top Rated','vote_average.desc',voteCountGte=10,**PA)])
_pd=folder('Decades','⏳',[disc('1990s & Earlier','popularity.desc',voteCountGte=1,releaseDateLte='1999-12-31',**PA),
                          disc('2000s','popularity.desc',voteCountGte=1,releaseDateGte='2000-01-01',releaseDateLte='2009-12-31',**PA),
                          disc('2010s','popularity.desc',voteCountGte=3,releaseDateGte='2010-01-01',releaseDateLte='2019-12-31',**PA),
                          disc('2020s','popularity.desc',voteCountGte=3,releaseDateGte='2020-01-01',**PA)])
_ps=folder('Shows','📺',[disc('Popular','popularity.desc','TV',**PA),disc('Top Rated','vote_average.desc','TV',voteCountGte=1,**PA)])
for f,n in ((_pm,'movies'),(_pd,'decades'),(_ps,'shows')):
    f['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-folder:punjabi-'+n)); f['coverImageUrl']=GH+n+'.jpg'; f['hideTitle']=True; f['tileShape']='SQUARE'
_pj=coll('🌾 Punjabi',[_pm,_pd,_ps]); _pj['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll-v2:🌾 Punjabi')); _pj['pinToTop']=False
out=[c for c in out if c['title']!='🌾 Punjabi']
_hi=[i for i,c in enumerate(out) if c['title']=='🇮🇳 Hindi'][0]
out.insert(_hi+1,_pj)
# ---- v11: Cooking & Baking — wider Cooking tab (catches America's Test Kitchen) + How-To & Food Docs tab ----
for c in out:
    for f in c['folders']:
        if f['title']=='Cooking & Baking':
            src=[x for x in f['sources'] if x.get('title')!='How-To & Food Docs']
            for x in src:
                if x.get('title')=='Cooking':
                    x['filters']={'withKeywords':'1918','withoutGenres':'16','withOriginalLanguage':'en','voteCountGte':1}
            i=[j for j,x in enumerate(src) if x.get('title')=='Cooking'][0]
            src.insert(i+1,disc('How-To & Food Docs','popularity.desc','TV',withGenres='99',withKeywords='1918',withOriginalLanguage='en'))
            f['sources']=src
# ---- v12: Hindi & Punjabi row (TMDB tabs with short names), split Awards / Top Ranked, Indian Stars by popularity ----
HI=dict(withOriginalLanguage='hi')
GH12='https://cdn.jsdelivr.net/gh/ayushgarg-ag/tv-tiles@main/'
_hm=folder('Hindi Movies','🎬',[disc('Popular','popularity.desc',voteCountGte=25,**HI),disc('New','primary_release_date.desc',voteCountGte=5,**HI),
    disc('Top Rated','vote_average.desc',voteCountGte=300,**HI),
    disc('Eros','popularity.desc',withCompanies='3653|114852|7142|160722|49752|103363',voteCountGte=5),
    disc('1980s & Earlier','popularity.desc',voteCountGte=20,releaseDateLte='1989-12-31',**HI),
    disc('1990s','popularity.desc',voteCountGte=50,releaseDateGte='1990-01-01',releaseDateLte='1999-12-31',**HI),
    disc('2000s','popularity.desc',voteCountGte=50,releaseDateGte='2000-01-01',releaseDateLte='2009-12-31',**HI),
    disc('2010s','popularity.desc',voteCountGte=50,releaseDateGte='2010-01-01',releaseDateLte='2019-12-31',**HI),
    disc('2020s','popularity.desc',voteCountGte=30,releaseDateGte='2020-01-01',**HI)])
_hs=folder('Hindi Shows','📺',[disc('Popular','popularity.desc','TV',voteCountGte=20,releaseDateGte='2016-01-01',**HI),
    disc('Top Rated','vote_average.desc','TV',voteCountGte=50,**HI),
    disc('TV Serials','popularity.desc','TV',watchRegion='IN',withWatchProviders='232|237|2336',voteCountGte=2,**HI)])
for f,n in ((_hm,'hindi/hindi-movies.jpg'),(_hs,'hindi/hindi-shows.jpg')):
    f['coverImageUrl']=GH12+n; f['hideTitle']=True; f['tileShape']='SQUARE'
_hp=coll('🇮🇳 Hindi & Punjabi',[_hm,_hs]); _hp['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll-v2:🇮🇳 Hindi & Punjabi')); _hp['pinToTop']=False
_i=[i for i,c in enumerate(out) if c['title']=='🇮🇳 Hindi'][0]
out[_i]=_hp
out=[c for c in out if c['title'] not in ('🌾 Punjabi',)]
# split Top Ranked & Awards
_tr=[c for c in out if c['title']=='🏆 Top Ranked & Awards'][0]
_aw_f=[f for f in _tr['folders'] if f['title'] in ('Oscars','Emmys','Golden Globes','BAFTA','Cannes')]
_rk_f=[f for f in _tr['folders'] if f not in _aw_f]
_aw=coll('🏆 Awards',_aw_f); _aw['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll-v2:🏆 Awards'))
_rk=coll('⭐ Top Ranked',_rk_f); _rk['id']=str(uuid.uuid5(uuid.NAMESPACE_URL,'garg-coll-v2:⭐ Top Ranked'))
for c in (_aw,_rk): c['pinToTop']=False
_i=out.index(_tr); out[_i:_i+1]=[_aw,_rk]
# stars
T12='https://media.themoviedb.org/t/p/w600_and_h900_face/'
NEW12={'Rajesh Khanna':(103883,'e32HlV5NRNKeEh654OKgMQJfU2r'),'Hema Malini':(35781,'dfNRjtvbxisRSBDhCoUMuEFyY3V'),'Dharmendra':(85655,'aagrv7LIDWq0GxZelUPqubCg7sH'),
 'Rekha':(109621,'fTXd5QlWck5CDxijM56YXx2Crob'),'Shammi Kapoor':(110721,'qMv1oc2ZH6GKZ9b7BPtLfP6Y1KA'),'Shashi Kapoor':(88811,'o18vr1sodUFFRnu7gB7ulZCK1kN'),
 'Rishi Kapoor':(35791,'yQOKkmQaksa3hOi72MbPnrqz77k'),'Ranbir Kapoor':(85034,'ymYNHV9luwgyrw17NXHqbOWTQkg'),'Akshay Kumar':(35070,'sR8nASRtTpiwXqkFHjG2jdRBZ7a'),
 'Salman Khan':(42802,'gxKwCCcs777HzsXRpdGsBV87pXn'),'Steven Seagal':(23880,'fGNIEpn3JqOckY3ahnJX9x3qA94')}
_am=[c for c in out if c['title']=='🇺🇸 American Stars'][0]; _in=[c for c in out if c['title']=='🇮🇳 Indian Stars'][0]
_pool={f['title']:f for f in _am['folders']+_in['folders']}
for n,(pid,img) in NEW12.items():
    f=ppl('PERSON',[(n,pid)],'⭐')[0]; f['tileShape']='POSTER'; f['coverImageUrl']=T12+img+'.jpg'; f['hideTitle']=False; _pool[n]=f
IN12=['Shah Rukh Khan','Amitabh Bachchan','Aamir Khan','Deepika Padukone','Priyanka Chopra','Hrithik Roshan','Akshay Kumar','Alia Bhatt','Ranbir Kapoor',
      'Dharmendra','Rekha','Rajesh Khanna','Hema Malini','Rishi Kapoor','Shashi Kapoor','Shammi Kapoor','Salman Khan']
_in['folders']=[_pool[n] for n in IN12]
if 'Steven Seagal' not in [f['title'] for f in _am['folders']]: _am['folders'].append(_pool['Steven Seagal'])
# ---- v13: Hindi tab order, Punjabi tiles, Indian Stars tweak ----
HO=['Popular','New','Top Rated','2020s','2010s','2000s','1990s','1980s & Earlier','Eros']
_hp=[c for c in out if c['title']=='🇮🇳 Hindi & Punjabi'][0]
for f in _hp['folders']:
    if f['title']=='Hindi Movies': f['sources'].sort(key=lambda x: HO.index(x['title']) if x['title'] in HO else 99)
PA13=dict(withOriginalLanguage='pa')
_pm=folder('Punjabi Movies','🎬',[disc('Popular','popularity.desc',voteCountGte=1,**PA13),
    disc('2020s','popularity.desc',voteCountGte=1,releaseDateGte='2020-01-01',**PA13),
    disc('2010s','popularity.desc',voteCountGte=1,releaseDateGte='2010-01-01',releaseDateLte='2019-12-31',**PA13),
    disc('2000s & Earlier','popularity.desc',voteCountGte=1,releaseDateLte='2009-12-31',**PA13)])
_ps=folder('Punjabi Shows','📺',[disc('Popular','popularity.desc','TV',**PA13)])
for f,n in ((_pm,'punjabi/punjabi-movies.jpg'),(_ps,'punjabi/punjabi-shows.jpg')):
    f['coverImageUrl']=GH12+n; f['hideTitle']=True; f['tileShape']='SQUARE'
_hp['folders']=[f for f in _hp['folders'] if not f['title'].startswith('Punjabi')]+[_pm,_ps]
IN13=['Shah Rukh Khan','Amitabh Bachchan','Aamir Khan','Deepika Padukone','Hrithik Roshan','Akshay Kumar','Ranbir Kapoor',
      'Dharmendra','Rekha','Rajesh Khanna','Hema Malini','Rishi Kapoor','Shashi Kapoor','Shammi Kapoor','Alia Bhatt','Priyanka Chopra','Salman Khan']
_in=[c for c in out if c['title']=='🇮🇳 Indian Stars'][0]; _b={f['title']:f for f in _in['folders']}
_in['folders']=[_b[n] for n in IN13]
# ---- v14: Steven Seagal 5th ----
_am=[c for c in out if c['title']=='🇺🇸 American Stars'][0]
_sg=[f for f in _am['folders'] if f['title']=='Steven Seagal']
if _sg:
    _am['folders']=[f for f in _am['folders'] if f['title']!='Steven Seagal']; _am['folders'].insert(4,_sg[0])
json.dump(out,open(P,'w'),ensure_ascii=False,indent=2)
print([c['title'] for c in out])
