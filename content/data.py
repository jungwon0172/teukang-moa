# -*- coding: utf-8 -*-
"""신청처·글 자료를 읽는 부분. 내용은 places*.txt, guides.txt, vs.txt, regions.txt에서 고칩니다."""
import os,glob
HERE=os.path.dirname(os.path.abspath(__file__))
def rd(f): return open(os.path.join(HERE,f),encoding='utf-8').read()
CATS={'culture':('백화점·마트 문화센터','문화센터','C-01'),'public':('도서관·공공 강연','공공강연','C-02'),'business':('경영자·직무 특강','직무특강','C-03'),'salon':('북토크·살롱 모임','북토크','C-04'),'oneday':('원데이클래스·액티비티','원데이클래스','C-05')}
REG={'seoul':'서울','gyeonggi':'경기·인천','busan':'부산·경남','daegu':'대구·경북','daejeon':'대전·충청','gwangju':'광주·전라','ulsan':'울산','gangwon':'강원'}
DAYS={'am':'이른 아침','wd':'평일 낮','eve':'평일 저녁','we':'주말'}
WHO={'solo':'혼자','kids':'아이와','work':'직장인','parents':'부모님','boss':'임원·팀장'}
FEE={'free':'무료·저비용','mix':'무료·유료 섞임','paid':'유료'}
# 번호는 예전 순서를 지킵니다(1~19). 새로 넣는 곳은 뒤에 붙입니다.
ORDER='hyundai-culture lotte-culture shinsegae-academy emart-culture galleria-culture akplaza-academy homeplus-culture seoul-library nl-library sll hankyung-academy igm kpc ksa trevari inabooks kyobo-vora taling frip seoul-citizen-univ national-museum sac-academy snu-lecture acc busan-library daegu-library ulsan-library daejeon-citizen eventus munto somssidang lottemart-culture'.split()
LV={'official':'공식 페이지로 확인','report':'보도·안내 글로 확인','part':'일부만 확인'}
LEVEL={}
for k,v in {'official':'hyundai-culture akplaza-academy seoul-library nl-library sll hankyung-academy igm kpc ksa inabooks kyobo-vora taling seoul-citizen-univ sac-academy snu-lecture busan-library eventus','report':'lotte-culture shinsegae-academy galleria-culture homeplus-culture national-museum acc daegu-library ulsan-library daejeon-citizen','part':'emart-culture lottemart-culture trevari frip munto somssidang'}.items():
    for x in v.split(): LEVEL[x]=k
P={}
for f in ('places1.txt','places2.txt','places3.txt'):
    for b in rd(f).split('@@')[1:]:
        h,b=b.split('\n',1); i,n,c,u=h.split('|'); m,body=b.split('\n--\n',1)
        d=dict(id=i,name=n,cat=c,url=u,body=body.strip(),faq=[],end='')
        for l in m.split('\n'):
            k,v=l.split(':',1); v=v.strip()
            if k=='faq': d['faq'].append(tuple(v.split('|',1)))
            else: d[k]=v
        d['fee'],d['feel']=d['fee'].split('|')
        for k in ('reg','day','who'): d[k]=[x for x in d[k].split(',') if x]
        d['steps']=d['steps'].split('>')
        d['src']=[tuple(x.split('|')) for x in d.get('src','').split(';') if x]
        P[i]=d
for b in rd('places_more.txt').split('@@')[1:]:
    i,t=b.split('\n',1); P[i]['body']+='\n'+t.strip()
assert set(ORDER)==set(P),set(ORDER)^set(P)
PL=[P[i] for i in ORDER]
for n,p in enumerate(PL,1): p['num']='%03d'%n; p['lv']=LEVEL[p['id']]
LIVE=[p for p in PL if not p['end']]
GUIDES=[]
for g in rd('guides.txt').split('@@')[1:]:
    h,b=g.split('\n',1); s,k,t,d,r=h.split('|'); GUIDES.append(dict(id=s,kind=k,title=t,desc=d,rel=r.split(','),body=b.strip()))
VS=[]
for g in rd('vs.txt').split('@@')[1:]:
    h,b=g.split('\n',1); ab,t=h.split('|'); a,c=ab.split(','); VS.append(dict(id=a+'-vs-'+c,a=P[a],b=P[c],line=t,body=b.strip()))
RG=[]
for g in rd('regions.txt').split('@@')[1:]:
    h,b=g.split('\n',1); s,t,r=h.split('|'); RG.append(dict(id=s,name=t,rel=r.split(','),body=b.strip()))
# 일정: id, 신청처, 제목, 접수 시작, 접수 마감, 행사 시작, 행사 끝, 시간, 비용, 장소, 링크, 메모
B='https://library.busan.go.kr/busanlibrary/module/teach/index.do?menu_idx=15'
EV=[
('museum-1230','national-museum','큐레이터와의 대화 (이인상 주제전 등)','','','2026-12-30','2026-12-30','18:00-19:30','상설전시 무료','국립중앙박물관 전시실','https://www.tournews21.com/news/articleView.html?idxno=149645','신청 없이 6시나 7시에 전시실로 가면 됩니다.'),
('kyobo-0104','kyobo-vora','북앤스테이지: 도서×뮤지컬 『두 도시 이야기』','','','2027-01-04','2027-01-04','','상세에서 확인','필더스페이스','https://store.kyobobook.co.kr/lecture-lounge','시작 시간과 남은 자리는 상품 상세에서 확인하세요.'),
('sac-seohwa','sac-academy','서화 겨울특강 〈묵향에 빠진 겨울〉','2026-12-15','','2027-01-05','2027-02-20','주 1회, 총 6회','25만~28만 원','예술의전당 서예박물관 3층','https://www.sac.or.kr/site/main/board/academy_stats/319681','선착순입니다. 강좌별 남은 자리를 확인하세요.'),
('inabooks-0106','inabooks','북토크: 오십, 살 집을 생각하다','','','2027-01-06','2027-01-06','','20,000원','최인아책방','https://inabooks.com/category/%EB%B6%81%ED%86%A0%ED%81%AC/24/','12월 23일에 신청할 수 있는 상태였습니다. 당일 취소는 안 됩니다.'),
('busan-board','busan-library','초등 3~6학년 수학 보드게임','2026-12-24','2027-01-02','2027-01-07','2027-01-28','16:00-18:00','상세에서 확인','부산도서관 꿈뜨락 어린이실',B,'12월 25일에 16명 가운데 13명이 신청한 상태였습니다.'),
('busan-pilsa','busan-library','금요필사 (2027년 1월)','2026-12-18','2026-12-28','2027-01-08','2027-01-29','10시·14시·19시 가운데 하나','상세에서 확인','부산도서관 2층 책마루',B,'오전은 대기만 받고 있었습니다. 오후와 저녁 회차를 확인하세요.'),
('igm-0108','igm','IGM 트렌드 조찬 1월','','','2027-01-08','2027-01-08','07:00-09:00','1회 300,000원','롯데호텔 서울','https://www.igm.or.kr/class/view/366181','자리와 식사 준비가 있어 며칠 전에 신청하는 편이 안전합니다.'),
('ulsan-winter','ulsan-library','울산도서관 겨울방학 특강','2026-12-29','','2027-01-10','2027-02-04','강좌별','무료, 재료비 별도','울산도서관','https://www.cnbnews.com/news/articleView.html?idxno=1030195','12월 29일 오전 10시에 누리집에서 선착순으로 받습니다.'),
('kyobo-0117','kyobo-vora','2027 재테크 인사이트','','','2027-01-17','2027-01-17','','상세에서 확인','세종대학교 대양홀','https://store.kyobobook.co.kr/lecture-lounge','광화문이 아니라 세종대에서 열립니다.'),
('igm-0212','igm','IGM 트렌드 조찬 2월','','','2027-02-12','2027-02-12','07:00-09:00','1회 300,000원','롯데호텔 서울','https://www.igm.or.kr/class/view/366181','1회 참석권 기준 금액입니다.'),
('hk-sales','hankyung-academy','세일즈 특강: 구매전환을 이끄는 설득의 기술','','2027-02-10','2027-02-15','2027-02-15','14:00-17:00','180,000원','한경아카데미','https://ac.hankyung.com/user/crse/view/C1608270100108','임수진 강사의 3시간 특강입니다.'),
('igm-0305','igm','IGM 트렌드 조찬 3월','','','2027-03-05','2027-03-05','07:00-09:00','1회 300,000원','롯데호텔 서울','https://www.igm.or.kr/class/view/366181','1회 참석권 기준 금액입니다.'),
('hk-law','hankyung-academy','2027 개정 노동법부터 취업규칙까지','','2027-03-17','2027-03-23','2027-03-23','13:30-17:30','200,000원','한경아카데미','https://ac.hankyung.com/user/crse/view/C1602270100103','정원이 10명으로 표시되어 있습니다.'),
('ksa-ai','ksa','AI 윤리전문가 과정 (1회차)','','','2027-04-07','2027-04-09','09:30-17:30','780,000원','강남 교육장','https://www.ksaedu.or.kr/front/btoc/crs/off/crssesDetail.html?crscd=COL0107165&crsClsfid=1894782','교육 5근무일 전까지 접수를 권장합니다.'),
('kpc-control','kpc','공공기관 내부통제실무','','','2027-06-23','2027-06-25','수 14시, 목·금 9시 30분','760,000원','KPC 서울본부','https://www.kpc.or.kr/PTWED003_dtil_view.do?ecno=46648','집합과 온라인을 고를 수 있습니다.'),
]
# 아직 공지가 없는 접수: 지난번 날짜로 잡은 '공지 확인하는 날'
GUESS=[
('g-daegu','daegu-library','대구도서관 겨울 특강 공지 확인','2027-01-04','2026년 특강은 1월 17일에 시작했습니다.'),
('g-daejeon','daejeon-citizen','대전시민대학 1학기 접수 공지 확인','2027-01-08','2026년에는 1월 13일 오전 9시에 접수를 시작했습니다.'),
('g-lotte','lotte-culture','롯데 문화센터 봄학기 접수 공지 확인','2027-01-15','2026년 대구점·상인점은 1월 22일 기존 회원, 23일 신규 회원이었습니다.'),
('g-galleria','galleria-culture','갤러리아 문화센터 봄학기 접수 공지 확인','2027-01-18','2026년에는 1월 23일부터 2월 28일까지 모집했습니다.'),
('g-shinsegae','shinsegae-academy','신세계 아카데미 봄학기 접수 공지 확인','2027-01-28','2026년에는 2월 3일 기존 회원, 4일 신규 회원이었습니다.'),
('g-seoul','seoul-citizen-univ','서울시민대학 계절학기 접수 공지 확인','2027-01-29','2026년에는 2월 5일 오전 9시 30분에 접수를 시작했습니다.'),
]
TERMS=[('학기제','석 달 정도를 한 묶음으로 정해 여는 방식입니다. 문화센터는 보통 봄·여름·가을·겨울 네 학기입니다.'),('정원','받을 수 있는 가장 많은 사람 수입니다. 정원 10명이면 열한 번째 사람은 대기해야 합니다.'),('최소 인원','수업을 열기 위해 필요한 사람 수입니다. 모자라면 폐강될 수 있습니다.'),('폐강','신청한 사람이 적거나 사정이 생겨 수업이 없어지는 것입니다. 수강료를 돌려받습니다.'),('휴강','그날만 쉬는 것입니다. 보충 수업이 있는지 확인하세요.'),('대기','자리가 나면 순서대로 연락받는 신청입니다. 연락이 오면 정해진 시간 안에 결제해야 합니다.'),('선착순','먼저 신청한 사람이 자리를 얻는 방식입니다. 접수가 시작되는 시각이 중요합니다.'),('기존 회원','지난 학기에 수업을 들은 사람입니다. 하루 먼저 신청할 수 있는 곳이 있습니다. 기준은 지점마다 다릅니다.'),('정회원','도서관에 직접 가서 신분을 확인하고 대출번호를 받은 회원입니다. 온라인 가입만으로는 신청이 안 되는 곳이 있습니다.'),('수강료','수업을 듣는 값입니다. 재료비가 들어 있지 않을 수 있습니다.'),('재료비','꽃, 음식, 물감처럼 수업에서 쓰는 물건값입니다. 강사에게 따로 내기도 합니다.'),('원데이클래스','하루에 끝나는 수업입니다. 한두 시간에서 네 시간쯤 걸립니다.'),('특강','정규 과정과 따로 여는 짧은 강의입니다. 보통 한두 번으로 끝납니다.'),('북토크','책을 쓴 사람이 책 이야기를 하고 질문을 받는 행사입니다.'),('조찬','아침 식사입니다. 조찬 강연은 아침 7시쯤 식사와 함께 듣는 강연입니다.'),('최고위 과정','회사 대표와 임원이 몇 달 동안 함께 듣는 과정입니다. 사람을 사귀는 목적이 큽니다.'),('집합 교육','한 장소에 모여 직접 듣는 교육입니다. 온라인 교육과 구분하려고 씁니다.'),('라이브·실시간','정해진 시간에 화상으로 듣는 수업입니다. 교실에 가지 않습니다.'),('법인회원','회사가 단체로 가입한 회원입니다. 직원이 교육을 신청할 때 할인받기도 합니다.'),('환급','고용보험이 교육비의 일부를 회사에 돌려주는 것입니다. 취소해서 돌려받는 환불과 다릅니다.'),('위약금','약속을 취소할 때 빼는 돈입니다. 날짜가 가까울수록 커지는 곳이 많습니다.'),('노쇼','신청하고 말없이 가지 않는 것입니다. 다음 신청이 제한되기도 합니다.'),('큐레이터','박물관이나 미술관에서 전시를 기획하고 연구하는 사람입니다.'),('호스트·튜터','플랫폼에서 직접 모임이나 수업을 여는 사람입니다. 플랫폼 직원이 아닙니다.'),('학점은행제','대학 밖에서 들은 수업을 학점으로 모아 학위를 받을 수 있게 하는 제도입니다.')]
SIT=[('solo','혼자','말을 하지 않아도 되는 곳부터 시작하세요.',[('national-museum','신청 없이 가서 30분만 듣고 나올 수 있습니다.'),('inabooks','작은 책방이라 질문하기 쉽습니다.'),('somssidang','손을 쓰느라 침묵이 어색하지 않습니다.')],'go-alone'),
('kids','아이와','아이의 낮잠 시간과 나이부터 맞추세요.',[('emart-culture','개월 수로 나뉜 보호자 동반 수업이 있습니다.'),('ulsan-library','유아부터 청소년까지 무료 겨울 특강을 엽니다.'),('hyundai-culture','하루나 한 달짜리 유아 강좌를 고를 수 있습니다.')],'with-kids'),
('after','퇴근 후','시작 시각과 회사에서 가는 시간을 먼저 보세요.',[('seoul-library','12월 작가 강연이 금요일 저녁 7시에 열렸습니다.'),('kyobo-vora','2026년 명강의가 저녁 7시 30분에 시작했습니다.'),('national-museum','수요일 6시와 7시에 해설이 있습니다.')],'after-work'),
('parents','부모님께','혼자 다닐 수 있는 거리인지 먼저 확인하세요.',[('seoul-citizen-univ','4주 이하 강좌가 무료입니다.'),('sll','50플러스센터의 짧은 강좌를 찾을 수 있습니다.'),('sac-academy','서예와 민화를 깊게 배울 수 있습니다.')],'parents-gift'),
('free','무료만','공공 기관부터 보고, 플랫폼의 무료 행사는 주최자를 확인하세요.',[('seoul-library','회원이면 저자 강연을 신청할 수 있습니다.'),('acc','광주에서 무료 저녁 인문강좌를 엽니다.'),('daejeon-citizen','2026년 전 강좌가 무료였습니다.')],'free-lectures')]
