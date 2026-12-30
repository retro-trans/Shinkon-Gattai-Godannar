"""Writes work/glossary/{characters,terms}.json (one source of truth for names; edit here, run again).
Also checks the English script for spellings that contradict it.   py -3.11 tools/mkglossary.py"""
import os,sys,re,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import text
OUT=text.R+'/work/glossary'; W='https://en.wikipedia.org/wiki/Godannar'
C=[ # Japanese, English, gender, role, voice in English, source
('猿渡ゴオ','Goh Saruwatari','male','Pilot of Godannar, Dannar Base ace, Anna\'s husband','Blunt hothead, rough speech, tender with Anna',W),
('葵杏奈','Anna Aoi','female','Goh\'s teenage wife; pilot of Neo/Go Okusaer. Calls him "Goh-chin"','Bright, stubborn, quick to banter',W),
('藤村静流','Shizuru Fujimura','female','Dannar Base pilot (Club Mariner, Core Gunner)','Composed, dry, older-sister tone',W),
('光司鉄也','Tetsuya Kouji','male','Called Kouji (surname). Regular pilot of G-Gunner; devoted to Shizuru','Loud, slangy, over-eager',W),
('葵霧子','Kiriko Aoi','female','Commander of Dannar Base, Anna\'s mother','Tough, sardonic, folksy',W),
('影丸','Kagemaru','male','Deputy commander, gives the briefings','Clipped military',W),
('葵竜也','Tatsuya Aoi','male','Scientist, Kiriko\'s husband, designer of Godannar','Calm, formal',W),
('ミラ・アッカーマン','Mira Ackerman','female','Goh\'s former partner, long thought dead (wiki: "Milla")','Gentle, regretful',W),
('マックス','Max','male','Goh\'s former comrade; infected by the Insania Virus','Bitter; CAPITALS once possessed',W),
('ルウ・ルー','Lou Roux','female','Girl from Cosmo Base, pilot of Cosmo Diver; heroine of the Tale of Sorrow','Serious, vulnerable, growing resolve',W),
('剣','Ken','male','Rogue hunter, pilot of Blade Gainer','Archaic, terse, proud',W),
('ローザ','Rosa','female','Ken\'s lost partner','only mentioned','game script'),
('コナミ','Konami Sasagure','female','Operator at Dannar Base','Energetic, professional',W),
('モモチー','Momoko "Momochi" Momozono','female','Operator at Dannar Base','Polite, soft',W),
('シャドウ','Shadow Dunaway','female','Genesister pilot, North America Base','Cool, commanding',W),
('ルナ','Luna','female','Genesister pilot, Shadow\'s partner','Teasing, affectionate',W),
('モウカク','Moukaku','male','Goddiner pilot, Dino Base','Boisterous warrior',W),
('シュクユウ','Shukuyu','female','Goddiner pilot, Moukaku\'s wife','Sensible, admiring',W),
('ナイト','Knight Valentine','male','Dragliner pilot, Union Base','Smooth playboy',W),
('エリス','Ellis Valentine','female','Dragliner pilot, Knight\'s sister ("Brother")','Exasperated, caring',W),
('エカテリーナ','Ekaterina','female','Volspina pilot','Haughty noblewoman',W),
('ククラチョフ','Kukrachyov','male','Volspina pilot, serves Ekaterina','Humble, formal',W),
('さくら','Sakura Takaya','female','Anna\'s classmate','Snappy',W),
('ひな','Hina Sugiura','female','Anna\'s classmate, always dieting','Goofy',W),
('けい','Kei Shino','female','Anna\'s classmate','Sarcastic',W),
('池山田・土田・清水','Ikeyamada, Tsuchida, Shimizu','male','Anna\'s challengers in After-School Battle','Self-important schoolboys','game script'),
('猿渡忍','Shinobu Saruwatari','female','Goh\'s sister; named in the credits only','-',W),
('神父','Priest','male','Performs the wedding','Ceremonial','game script')]
T=[('愛の物語','Tale of Love','route'),('哀の物語','Tale of Sorrow','route; the original puns on two characters both read "ai"'),('放課後バトル','After-School Battle','mode'),('協力対戦','Co-op Versus','mode'),('ミニロボ','Mini-Robo','mode'),
('ゴーダンナー','Godannar','machine'),('ネオオクサー','Neo Okusaer','machine'),('ゴーオクサー','Go Okusaer','machine'),('コアガンナー','Core Gunner','machine'),('Gガンナー','G-Gunner','machine'),('クラブマリナー','Club Mariner','machine'),('コスモダイバー','Cosmo Diver','machine'),('ブレイドガイナー','Blade Gainer','machine'),('ジェネシスター','Genesister','machine'),('ゴッドダイナー','Goddiner','machine'),('ドラグライナー','Dragliner','machine'),('ヴァルスピナー','Volspina','machine'),('ジェットボーイ','Jet Boy','carrier machine'),('トップライナー','Top Liner','machine (test menu)'),
('ツインドライブモード','Twin Drive Mode','combined form'),('ドライブチェンジ','Drive Change','combination call'),('プラズマドライブ','Plasma Drive','attack'),('ハートブレイカー','Heart Breaker','attack'),('ソウルドライブ','Soul Drive','gauge/attack'),('デスストラッシュ','Death Strash','Ken\'s attack; spelling is the series\' own'),
('擬態獣','Mimetic Beast','enemy'),('融合獣','Fusion Beast','enemy'),('進化獣','Evolved Beast','final enemy'),('インサニア・ウィルス','Insania Virus','disease'),('狂態化','go berserk','effect of the virus'),('メナージュ・ゼロ','Menage Zero','order to destroy a rogue pilot'),('コミッショナーズ','Commissioners','governing body'),('奇岩島','Kigan Island','place'),('クロロニウム','chloronium','ore'),('第三京浜','Third Keihin','place'),('ダンナーベース','Dannar Base','place'),('コスモベース','Cosmo Base','place'),('ダイノベース','Dino Base','place'),('ユニオンベース','Union Base','place'),('北アメリカベース','North America Base','place')]
BAD={r'Jetboy':'Jet Boy',r'Shukuyuu|SHUKUYUU':'Shukuyu',r'Godanner|Go-?Dannar\b':'Godannar',r'\bRou\b|Lou Lou':'Lou',r'Valspinner|Varspinner':'Volspina',r'Death Slash':'Death Strash',r'\bGoo\b|\bGou\b':'Goh',r'\bKoji\b':'Kouji',r'Milla':'Mira'}
def main():
    os.makedirs(OUT,exist_ok=True)
    json.dump([dict(zip(('ja','en','gender','role','voice','source'),c)) for c in C],open(OUT+'/characters.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    json.dump({'policy':['Honorifics kept (Shizuru-san, Saruwatari-san, Goh-chin); -chan dropped by the operators','Possessed or berserk speech (katakana) in CAPITALS','Game codes: Kagemaru, Kiriko etc. as in the name plates'],'terms':[dict(zip(('ja','en','note'),t)) for t in T]},open(OUT+'/terms.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    n=0
    for f in text.BOX:
        for i,t in text.read(f).items():
            for b,g in BAD.items():
                if re.search(b,t): print('%s.%04d'%(f,i),'use',g,':',t); n+=1
    print(len(C),'characters',len(T),'terms;',n,'contradictions in the script')
if __name__=='__main__': main()
