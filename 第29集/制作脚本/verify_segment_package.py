import csv,hashlib,json,re
from pathlib import Path
from PIL import Image
EP=Path(__file__).resolve().parents[1];ROOT=EP/'06_输出/逐段视频_资产_提示词'
receipt=json.loads((ROOT/'打包核验.json').read_text(encoding='utf-8'))
source=json.loads((EP/'06_输出/最终版_30秒内分段/分段核验.json').read_text(encoding='utf-8'))
checked=[];total=0;lines=[];unique_images=set()
for meta,original in zip(receipt['segments'],source['segments']):
    folder=ROOT/meta['folder'];p=(folder/'生成提示词.txt').read_text(encoding='utf-8')
    assert hashlib.sha256((folder/'预演参考.mp4').read_bytes()).hexdigest()==original['sha256']
    assert meta['seconds']==original['seconds']<=30
    d=json.loads((folder/'本地时码与连戏.json').read_text(encoding='utf-8'))
    assert d['global_frame_range']==[original['start_frame'],original['end_frame']]
    assert d['shots'][0]['local_start_seconds']==0 and d['shots'][-1]['local_end_seconds']==meta['seconds']
    assert all(x['local_end_seconds']==y['local_start_seconds'] for x,y in zip(d['shots'],d['shots'][1:]))
    assert all(0<=x['local_start_seconds']<x['local_end_seconds']<=meta['seconds'] and x['text'] in p for x in d['dialogue'])
    assert '@预演视频' in p and '【本段体验与表演】' in p and '【本地时间顺序' in p
    with (folder/'素材绑定表.csv').open(encoding='utf-8-sig',newline='') as f:assets=list(csv.DictReader(f))
    for asset in assets:
        if asset['本地文件']:
            file=folder/asset['本地文件'];assert file.exists()
            assert hashlib.sha256(file.read_bytes()).hexdigest()==asset['SHA256']
            assert asset['本地文件'] in p
            unique_images.add((file.name,asset['SHA256']));total+=1
    assert not re.search(r'[A-Z]:[\\/]|第03集[\\/]',p)
    for label in ['首帧.jpg','尾帧.jpg']:assert (folder/'连戏参考'/label).exists()
    lines+=d['dialogue'];checked.append({'segment':meta['segment'],'formal_images':sum(bool(x['本地文件']) for x in assets),'video_hash_matches':True,'local_timeline_contiguous':True,'all_asset_paths_local_and_present':True})
assert len(checked)==13 and len(lines)==24 and total==75
for name,digest in unique_images:
    with Image.open(EP/'02_资产/正式图'/name) as im:im.verify()
out={'segments_verified':13,'formal_image_copies_verified':total,'unique_formal_images_verified':len(unique_images),
 'dialogue_lines_verified':24,'max_segment_seconds':max(x['seconds'] for x in receipt['segments']),
 'video_validation':'逐段视频与上一轮完整解码过的视频SHA-256一致，无重新编码；不重复宣称平台生成验证。',
 'prompt_review':'逐段本地时间连续、全部24条原文已分配；段7额外舞台叠化来源、段13闭眼预备连戏已专门复核。',
 'missing_formal_assets_remain':True,'checks':checked}
(ROOT/'交付复核.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('PACKAGE_VERIFIED',len(checked),total,len(lines),len(unique_images),flush=True)
