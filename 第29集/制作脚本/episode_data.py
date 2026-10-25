from pathlib import Path
import json, wave

EP=Path(__file__).resolve().parents[1]
FPS=24
S=[]
def add(scene,title,duration,view,style,subject='',text='',speaker='',motive=''):
    S.append(dict(id=len(S)+1,scene=scene,title=title,base=duration,view=view,style=style,subject=subject,
                  text=text,speaker=speaker,motive=motive or title))

add('29-1','桃子发现散雾逆流',3,'桃子','cloud_ots','桃子')
add('29-1','四面黑雾迅速回收',2,'桃子','cloud_wide')
add('29-1','黑团凝实收缩',1,'桃子','cloud_close')
add('29-1','黑球骤胀分化',.75,'桃子','cloud_close')
add('29-1','能量球扑向观众',.75,'桃子','attack_pov')
add('29-1','三人失去重心',.75,'桃子','impact')
add('29-1','贴地寻找同伴',1.5,'严诺一','ground','严诺一')
add('29-1','诺一抹灰并质问',5,'严诺一','close','严诺一','明明被我们打散了，怎么又被吸回去了？','严诺一')
add('29-1','步行街负能量被抽走',4,'能量来源插入','street_source')
add('29-1','雪识别能量循环',8.5,'欧阳雪','close','欧阳雪','黑灵力正在借人类世界的失控情绪产生的邪恶力量给它输送能量，只要不切断能量来源，它就能无限重组。','欧阳雪')
add('29-1','更大的云团睁开竖瞳',2.5,'三人','cloud_close')
add('29-1','第二发陡然砸下',.6,'桃子','attack_pov')
add('29-1','贴身跟随三人躲开',1.4,'桃子','evade')
add('29-1','雪把任务交给桃子',14,'欧阳雪与桃子','two','欧阳雪','我们怎么攻击都没用。必须截断它的能量来源。全城人失控的情绪所产生的邪恶力量都在给它输送能量，桃子，你要先净化人们内心的黑灵力','欧阳雪')
add('29-1','桃子面对无从着手的任务',3,'桃子','close','桃子','可是，那么多人，那么分散，我怎么净化？','桃子')
add('29-1','桃子的目光找到三名网络精灵',1.5,'桃子','digital_pov')
add('29-1','网络既能传播黑暗也能传递净化',5,'桃子','close','桃子','既然黑灵力可以借助网络传播，那么净化之力同样可以。','桃子')
add('29-2','诺一等待具体办法',2.3,'严诺一','close','严诺一','桃子，要怎么做？','严诺一')
add('29-2','桃子抓住重组前的时间差',7,'桃子','two','桃子','再把苍冥夜打散一次，我们利用他重新汇聚成型前的这点时差。','桃子')
add('29-2','雪与诺一交换眼神',1,'欧阳雪与严诺一','partners')
add('29-2','雪呼唤冰系伙伴',2,'欧阳雪','call','欧阳雪','冰箭精灵、冰麒麟……','欧阳雪')
add('29-2','诺一呼唤伙伴',2,'严诺一','call','严诺一','幽冥精灵、玄舞精灵……','严诺一')
add('29-2','桃子呼唤花系伙伴',2,'桃子','call','桃子','炮仗花精灵、君子兰精灵……','桃子')
add('29-2','六名精灵合击',2,'三人','defense_wide')
add('29-2','爆炸亮光吞没云团',1.25,'桃子','cloud_wide')
add('29-2','爆炸后黑场',.5,'观众','black')
add('29-2','左灯亮起雪与诺一预备',3,'桃子','lights_left')
add('29-2','右灯找到桃子',2,'欧阳雪与严诺一','light_tao')
add('29-2','三人相视确认',2,'桃子','partners')
add('29-2','雪给出起拍',2,'欧阳雪','close','欧阳雪','5、6、7、8','欧阳雪')
add('29-2','三人第一组歌舞队形',6,'桃子','dance_wide')
add('29-2','桃子交代直播保护身份',13,'桃子与AI精灵','command','桃子','AI精灵，拿手机直播我们的视频，给直播做舞台化特效处理，遮挡校徽、面部特征和真实精灵形态，还有别忘了打上“视频由AI生成的”提示。','桃子')
add('29-2','AI接令举起手机',1.3,'AI精灵','close','AI精灵','收到。','AI精灵')
add('29-2','侧跟三人歌舞',5.5,'桃子','dance_side')
add('29-2','雪限定公开传播入口',7,'欧阳雪与信号精灵','command','欧阳雪','信号精灵，接入公共屏、正在观看的直播和主动打开的推送入口。','欧阳雪')
add('29-2','信号精灵翻跟斗后应答',10,'信号精灵','close','信号精灵','好嘞！看我的，我会让净化信号覆盖当前公开传播通道，太空都能覆盖到的。','信号精灵')
add('29-2','雪被夸张承诺逗出讪笑',6,'欧阳雪','close','欧阳雪','那也不需要到太空那么远，外星人可没被植入暗灵力。','欧阳雪')
add('29-2','回到三人的配合',6,'严诺一','dance_medium')
add('29-2','诺一让入口抵达主动搜索者',8,'严诺一与热搜精灵','command','严诺一','热搜精灵，把直播入口送到正在搜索这件事的人面前，最大程度扩大影响力。','严诺一')
add('29-2','热搜精灵兴奋准备',3,'热搜精灵','close','热搜精灵','总算到我大显身手的时候了！','热搜精灵')
add('29-2','歌舞与幕墙屏衔接',7,'普通路人','screen_transition')
add('29-3','步行街推搡与泄愤',5,'一名路人','street_riot')
add('29-3','歌声让挥起的手迟疑',4,'一名路人','street_pair')
add('29-3','有人挣扎有人主动看屏幕',5,'一名路人','street_turn')
add('29-3','普通人只见屏幕闪烁',3,'普通路人','phone_public')
add('29-3','三位星卡师感知金光剥离黑雾',4,'星卡师主观感知插入','street_purify')
add('29-3','路人蹲下掩面哭泣',4,'蹲下的路人','street_cry')
add('29-3','超市砸物动作停在半空',3,'超市路人','market')
add('29-3','天桥上吼叫的人放下手臂',3,'天桥路人','bridge')
add('29-3','公众直播虚拟角色与声明',5,'普通路人','screen_public')
add('29-4','AI稳定跟拍三人',4,'AI精灵','ai_ots')
add('29-4','信号精灵拉出录音机天线',4,'信号精灵','recorder')
add('29-4','热搜精灵快速操作手机',3,'热搜精灵','typing')
add('29-4','星岚唱跳社团升至第一',2,'网络页面插入','ranking')
add('29-4','桃子持续歌舞',4,'桃子','dance_medium')
add('29-4','桃子心声启动净化',8,'桃子','close','桃子','花语星梦，花香净化之力。驱散附着在情绪上的黑灵力，让大家的内心重新阳光开朗，充满花香吧！','桃子OS')
add('29-4','握紧话筒净化进入歌声',3,'桃子','microphone')
add('29-4','直播中的桃子开始发光',3,'公众直播画面','screen_public')
add('29-4','城市大屏接续亮起',3,'城市传播插入','city_screen')
add('29-4','手机光点响应',2,'星卡师感知插入','phone_gold')
add('29-4','俯瞰净化光点',4,'星卡师感知插入','city_points')
add('29-4','光点连接成线',3,'星卡师感知插入','city_lines')
add('29-4','网络汇成净化光面',4,'星卡师感知插入','city_plane')
add('29-4','天台云团翻涌失去供给',3,'苍冥夜','roof')
add('29-4','苍冥夜发现能量被截断',4,'苍冥夜','villain','苍冥夜','可恶的星卡师！竟然截断我能量。','苍冥夜')
add('29-4','黑团高速俯冲',1.25,'桃子','cloud_dive')
add('29-4','六精灵截住冲击',1.5,'君子兰精灵','defense_hit')
add('29-4','桃子被迫继续表演',2,'桃子','close','桃子')
add('29-4','君子兰举剑立誓',5,'君子兰精灵','close','君子兰精灵','我即使消散也不会让你越过去伤害桃子！','君子兰精灵')
add('29-4','冰箭精灵拉弓回应',2,'冰箭精灵','close','冰箭精灵','我也是。','冰箭精灵')
add('29-4','幽冥横起中式黑缨枪',2,'幽冥精灵','spear')
add('29-4','雪发现敌人衰退',3,'欧阳雪','close','欧阳雪','它的能量在衰退！','欧阳雪')
add('29-4','桃子坚持不要停',2,'桃子','close','桃子','继续唱！不要停！','桃子')
add('29-4','守护线连续受击',3,'守护精灵','defense_hit')
add('29-4','同伴伤痕与艰难支撑',3,'君子兰精灵','defender_close')
add('29-4','桃子红着眼仍然微笑',4,'桃子','close','桃子')
add('29-4','从桃子身边看守护者承压',5,'桃子','defense_ots')
add('29-4','三萌宠焦急盘旋',3,'粉桃','pets_worry')
add('29-4','粉桃突然想到办法',2,'粉桃','pet_idea')
add('29-4','冰果紫珞凑近',2,'粉桃','pets_gather')
add('29-4','三只额头相抵',4,'三萌宠','pets_touch')
add('29-4','闭眼耳尾晃动',4,'三萌宠','pets_close')
add('29-4','三色星光升起',5,'三萌宠','pets_stars')
add('29-4','星光飞向夜空待续',5,'粉桃','stars_sky')

ACTORS={
 '桃子':{'h':1.60,'float':0,'color':(.93,.20,.46),'kind':'girl','pos':(0,-1.0,0)},
 '欧阳雪':{'h':1.60,'float':0,'color':(.26,.65,.95),'kind':'girl','pos':(-2.1,-.1,0)},
 '严诺一':{'h':1.60,'float':0,'color':(.39,.24,.72),'kind':'girl','pos':(2.1,-.1,0)},
 '炮仗花精灵':{'h':1.55,'float':.30,'color':(1,.32,.07),'kind':'fairy','pos':(-4.6,3.1,.30)},
 '君子兰精灵':{'h':1.55,'float':.30,'color':(.95,.66,.12),'kind':'fairy','pos':(-2.9,3.7,.30)},
 '冰箭精灵':{'h':1.55,'float':.30,'color':(.12,.86,.91),'kind':'fairy','pos':(-1.1,4.1,.30)},
 '冰麒麟':{'h':1.55,'float':.30,'color':(.53,.85,1),'kind':'fairy','pos':(1.1,4.1,.30)},
 '幽冥精灵':{'h':1.55,'float':.30,'color':(.30,.34,.48),'kind':'fairy','pos':(2.9,3.7,.30)},
 '玄舞精灵':{'h':1.55,'float':.30,'color':(.67,.27,.78),'kind':'fairy','pos':(4.6,3.1,.30)},
 'AI精灵':{'h':1.55,'float':.30,'color':(.12,.77,.55),'kind':'fairy','pos':(-4.2,-2.7,.30)},
 '热搜精灵':{'h':1.55,'float':.30,'color':(.95,.32,.31),'kind':'fairy','pos':(4.2,-2.7,.30)},
 '信号精灵':{'h':1.55,'float':.30,'color':(.65,.78,.16),'kind':'fairy','pos':(4.8,-.4,.30)},
 '粉桃':{'h':.20,'float':1.43,'color':(1,.43,.68),'kind':'pet','pos':(-.30,-.95,1.43)},
 '冰果':{'h':.20,'float':1.43,'color':(.40,.83,1),'kind':'pet','pos':(-2.4,-.05,1.43)},
 '紫珞':{'h':.20,'float':1.43,'color':(.73,.52,1),'kind':'pet','pos':(1.8,-.05,1.43)},
}

def finalize():
    cursor=1
    voices=[]
    for shot in S:
        trims={31:2,34:1.5,38:2,41:2,50:1,55:1,58:1,61:1,63:1,77:1,84:1}
        duration=shot['base']-trims.get(shot['id'],0)
        if shot['text']:
            path=EP/'02_资产/声音'/('D%02d.wav'%shot['id'])
            if path.exists():
                with wave.open(str(path),'rb') as w: voice_seconds=w.getnframes()/w.getframerate()
                shot['voice_seconds']=voice_seconds
                duration=max(duration,voice_seconds+.7)
            voices.append(dict(id=shot['id'],text=shot['text'],speaker=shot['speaker'],file='D%02d.wav'%shot['id'],rate=1))
        frames=round(duration*FPS)
        shot.update(start=cursor,end=cursor+frames-1,frames=frames,seconds=frames/FPS)
        cursor+=frames
    return voices

if __name__=='__main__':
    for directory in ['00_项目交接','01_剧本','02_资产/声音','02_资产/正式图','04_新版预演','06_输出/审核材料']:
        (EP/directory).mkdir(parents=True,exist_ok=True)
    voices=finalize()
    (EP/'02_资产/声音/对白任务.json').write_text(json.dumps(voices,ensure_ascii=False,indent=2),encoding='utf-8')
    (EP/'04_新版预演/镜头表.json').write_text(json.dumps(S,ensure_ascii=False,indent=2),encoding='utf-8')
    (EP/'02_资产/角色参数.json').write_text(json.dumps(ACTORS,ensure_ascii=False,indent=2),encoding='utf-8')
    print('SHOTS',len(S),'SECONDS',S[-1]['end']/FPS,'DIALOGUE',len(voices))
