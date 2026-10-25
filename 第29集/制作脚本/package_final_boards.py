from pathlib import Path
import json,shutil
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料';rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'));dst=REV/'final_boards';dst.mkdir(exist_ok=True);sources={}
for r in rows:
    for f in [r['start'],(r['start']+r['end'])//2,r['end']]:
        name='v16_groupboards' if r['id'] in [47,68] else ('v15_boards' if r['source_shot'] in [33,34] else ('v14_boards' if r['source_shot']==16 else ('v13_patchboards' if r['source_shot'] in [51,75] else 'v12_boards')));p=REV/name/('f_%05d.jpg'%f);assert p.exists(),p;shutil.copy2(p,dst/p.name);sources[str(f)]=name
ee=REV/'final_eevee';ee.mkdir(exist_ok=True)
for name in ['v13_eevee','v14_eevee','v15_eevee','v16_eevee']:
    for p in (REV/name).glob('*.jpg'):shutil.copy2(p,ee/p.name)
(OUT/'镜头表_final.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(REV/'最终图板来源.json').write_text(json.dumps(dict(workbench=sources,eevee='v13完整52张Eevee；v14发现镜头补渲。Workbench其余镜头与最终工程几何、相机、时序相同；灯光在Workbench中不生效。'),ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_BOARD_SOURCES',len(sources),len(list(ee.glob('*.jpg'))))
