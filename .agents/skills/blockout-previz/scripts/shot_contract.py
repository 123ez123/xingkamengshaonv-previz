"""Shot-level production controls and segment prompts. Python stdlib only."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil

BASE = {'root_position', 'root_rotation'}
REACTION = BASE | {'head_rotation', 'body_rotation'}
CONTACT = REACTION | {'left_hand', 'right_hand', 'left_foot', 'right_foot'}
CHANNELS = CONTACT | {'face', 'fingers', 'secondary', 'dance'}
PROFILES = {'background': BASE, 'reaction': REACTION, 'contact': CONTACT,
            'specified': CHANNELS}
SAFE_ID = re.compile(r'^[A-Za-z0-9_-]+$')


class ContractError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise ContractError(message)


def fingerprint(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def span(value, label):
    require(isinstance(value, list) and len(value) == 2 and
            all(type(x) is int for x in value) and 1 <= value[0] <= value[1],
            f'{label}: expected inclusive integer frame range')
    return value


def overlaps(a, b):
    return a[0] <= b[1] and b[0] <= a[1]


def text_required(value, label):
    require(isinstance(value, str) and bool(value.strip()), f'{label}: text required')


def vector(value, label):
    require(isinstance(value, list) and len(value) == 3 and
            all(type(v) in (int, float) and math.isfinite(v) for v in value),
            f'{label}: finite xyz vector required')


def index(rows, label):
    require(isinstance(rows, list) and bool(rows), f'{label}: nonempty list required')
    out = {}
    for r in rows:
        k = r.get('id', '')
        require(isinstance(k, str) and SAFE_ID.fullmatch(k) and k not in out,
                f'{label}: invalid/duplicate id {k!r}')
        out[k] = r
    return out


def shot_at(plan, frame):
    return next((s for s in plan['shots'] if s['frames'][0] <= frame <= s['frames'][1]), None)


def scope(plan):
    return plan.get('frame_range', [1, plan['shots'][-1]['frames'][1]])


def permission(plan, actor, channel, frame):
    s = shot_at(plan, frame)
    require(s is not None and actor in s['actors'], f'{actor}@{frame}: no shot role')
    role = s['actors'][actor]
    require(channel in role['controls'], f'{s["id"]}/{actor}: undeclared animation {channel}')
    require(channel in PROFILES[role['profile']], f'{actor}: profile forbids {channel}')
    events = {e['id']: e for e in plan['events']}
    control = role['controls'][channel]
    if channel not in BASE:
        require(any(events[e]['frames'][0] <= frame <= events[e]['frames'][1]
                    for e in control['events']), f'{actor}/{channel}@{frame}: outside event')
    return control


def validate(plan):
    require(plan.get('schema_version') == 1, 'schema_version must be 1')
    require(type(plan.get('fps')) in (int, float) and math.isfinite(plan['fps'])
            and plan['fps'] > 0, 'fps must be positive')
    actors, shots, events, segments = (index(plan[k], k)
                                     for k in ('actors', 'shots', 'events', 'segments'))
    assets = {a['id']: a for a in plan.get('assets', [])}
    require(len(assets) == len(plan.get('assets', [])), 'duplicate asset id')
    for aid, a in assets.items():
        require(SAFE_ID.fullmatch(aid), f'unsafe asset id {aid}')
        require(a.get('status') in ('confirmed', 'candidate', 'missing'), f'{aid}: status')
        text_required(a.get('purpose'), f'{aid}/purpose')
        if a['status'] == 'confirmed':
            text_required(a.get('path'), f'{aid}/path')
    for aid, a in actors.items():
        text_required(a.get('name'), f'{aid}/name')
        require(type(a.get('height_m')) in (int, float) and a['height_m'] > 0,
                f'{aid}: height_m')
        vector(a.get('color'), f'{aid}/color')
        if 'initial_position' in a:
            vector(a['initial_position'], f'{aid}/initial_position')
        require(all(0 <= x <= 1 for x in a['color']), f'{aid}: color outside 0..1')
        require(set(a.get('assets', [])) <= assets.keys(), f'{aid}: unknown asset')
    scope_start, scope_end = span(scope(plan), 'frame_range')
    expected_start = scope_start
    for s in shots.values():
        a, b = span(s['frames'], s['id'])
        require(a == expected_start, f'{s["id"]}: gap or overlap in shot coverage')
        expected_start = b + 1
        for field in ('pov', 'intent', 'camera_lock'):
            text_required(s.get(field), f'{s["id"]}/{field}')
        require(set(s.get('assets', [])) <= assets.keys(), f'{s["id"]}: unknown asset')
        require(set(s.get('events', [])) <= events.keys(), f'{s["id"]}: unknown event')
        require(len(s.get('events', [])) == len(set(s.get('events', []))), 'duplicate shot event')
        for aid, role in s['actors'].items():
            require(aid in actors and role.get('profile') in PROFILES, f'{s["id"]}: actor/profile')
            require(type(role.get('visible')) is bool, f'{aid}: visible must be bool')
            text_required(role.get('reason'), f'{s["id"]}/{aid}/reason')
            text_required(role.get('generate'), f'{s["id"]}/{aid}/generate')
            require(isinstance(role.get('controls'), dict), f'{aid}: controls must be object')
            for ch, rule in role['controls'].items():
                require(ch in PROFILES[role['profile']], f'{s["id"]}/{aid}: {ch} exceeds profile')
                require(role['visible'] or ch in BASE, f'{aid}: offscreen detail animation')
                text_required(rule.get('reason'), f'{aid}/{ch}/reason')
                require(set(rule.get('events', [])) <= set(s['events']), f'{aid}/{ch}: out-of-shot event')
                if ch not in BASE:
                    require(bool(rule.get('events')), f'{aid}/{ch}: event justification required')
                    for eid in rule['events']:
                        require(aid in events[eid]['actors'], f'{aid}/{ch}: unrelated event')
                if ch in CHANNELS - CONTACT:
                    require(role['profile'] == 'specified', f'{aid}/{ch}: specified profile required')
                    require(any(events[e]['kind'] == 'specified' for e in rule['events']),
                            f'{aid}/{ch}: explicit specified event required')
    final_frame = expected_start - 1
    require(final_frame == scope_end, 'shots do not cover declared frame_range')
    for e in events.values():
        span(e['frames'], e['id'])
        require(scope_start <= e['frames'][0] <= e['frames'][1] <= final_frame, f'{e["id"]}: outside timeline')
        require(e.get('kind') in ('reaction', 'action', 'contact', 'impact', 'specified'),
                f'{e["id"]}: unknown kind')
        require(bool(e.get('actors')) and set(e['actors']) <= actors.keys(), f'{e["id"]}: actors')
        for field in ('source', 'cause', 'action', 'result'):
            text_required(e.get(field), f'{e["id"]}/{field}')
        active = [s for s in shots.values() if overlaps(s['frames'], e['frames'])]
        require(all(e['id'] in s['events'] for s in active), f'{e["id"]}: missing from overlapping shot')
        require(all(overlaps(s['frames'], e['frames']) for s in shots.values() if e['id'] in s['events']),
                f'{e["id"]}: event leaks into unrelated shot')
        anchors = e.get('anchors', [])
        if e['kind'] == 'action':
            require(len(anchors) >= 2 and {'approach', 'result'} <= {x.get('phase') for x in anchors},
                    f'{e["id"]}: action needs start and result anchors')
            require(max(x['frame'] for x in anchors if x['phase'] == 'approach') <
                    min(x['frame'] for x in anchors if x['phase'] == 'result'), f'{e["id"]}: reversed action')
        if e['kind'] in ('contact', 'impact'):
            require(len(anchors) >= 3, f'{e["id"]}: approach/contact/result anchors required')
            roles = {x.get('phase') for x in anchors}
            require({'approach', 'contact', 'result'} <= roles, f'{e["id"]}: missing action phase')
            require(max(x['frame'] for x in anchors if x['phase'] == 'approach') <
                    min(x['frame'] for x in anchors if x['phase'] == 'contact') and
                    max(x['frame'] for x in anchors if x['phase'] == 'contact') <=
                    min(x['frame'] for x in anchors if x['phase'] == 'result'), f'{e["id"]}: invalid causal order')
            text_required(e.get('contact_point'), f'{e["id"]}/contact_point')
        for an in anchors:
            require(type(an.get('frame')) is int and e['frames'][0] <= an['frame'] <= e['frames'][1],
                    f'{e["id"]}: anchor frame')
            require(an.get('actor') in e['actors'], f'{e["id"]}: anchor actor')
            vector(an.get('value'), f'{e["id"]}/anchor value')
            require(type(an.get('tolerance', 1e-4)) in (float, int) and
                    math.isfinite(an.get('tolerance', 1e-4)) and an.get('tolerance', 1e-4) >= 0,
                    f'{e["id"]}: invalid anchor tolerance')
            permission(plan, an['actor'], an['channel'], an['frame'])
    expected_start = scope_start
    for sg in segments.values():
        a, b = span(sg['frames'], sg['id'])
        require(a == expected_start and b <= final_frame, f'{sg["id"]}: segment coverage')
        expected_start = b + 1
        for s in shots.values():
            if overlaps(s['frames'], sg['frames']):
                require(a <= s['frames'][0] and s['frames'][1] <= b, f'{sg["id"]}: cuts through shot')
        for e in events.values():
            if overlaps(e['frames'], sg['frames']):
                require(a <= e['frames'][0] and e['frames'][1] <= b,
                        f'{sg["id"]}: splits causal event {e["id"]}; redesign boundary')
    require(expected_start == final_frame + 1, 'segments do not cover complete timeline')
    dids = set()
    for d in plan.get('dialogue', []):
        require(d['id'] not in dids, 'duplicate dialogue id')
        dids.add(d['id']); span(d['frames'], d['id'])
        text_required(d.get('text'), d['id'])
        require(sum(s['frames'][0] <= d['frames'][0] <= d['frames'][1] <= s['frames'][1]
                    for s in segments.values()) == 1, f'{d["id"]}: split/missing dialogue')
    warnings = []
    platform = plan.get('platform', {})
    if platform.get('verified') is True:
        for k in ('entry', 'model', 'mode', 'evidence'):
            text_required(platform.get(k), f'platform/{k}')
        for k in ('max_output_seconds', 'max_reference_seconds'):
            require(type(platform.get(k)) in (int, float) and platform[k] > 0, f'platform/{k}')
            require(all((s['frames'][1]-s['frames'][0]+1)/plan['fps'] <= platform[k]
                        for s in segments.values()), f'platform/{k}: segment too long')
    else:
        warnings.append('平台入口/版本/模式未核实：可制作本地预演，不能声称可直接上传。')
    return warnings


def build_spec(plan):
    validate(plan)
    spec = {'plan_hash': fingerprint(plan), 'actors': {}, 'shots': plan['shots'],
            'events': plan['events'], 'fps': plan['fps']}
    for a in plan['actors']:
        roles = [s['actors'][a['id']] for s in plan['shots'] if a['id'] in s['actors']]
        if not roles:
            continue
        controls = sorted({c for r in roles for c in r['controls']})
        spec['actors'][a['id']] = {**a, 'controls': controls,
            'articulated_parts': [x for x in controls if x in CONTACT - REACTION],
            'detail_channels': [x for x in controls if x in CHANNELS - CONTACT],
            'base_geometry': '连贯的中性轮廓；仅声明的部位建立活动控制，不添加默认表演循环'}
    return spec


def segment_payload(plan, seg):
    shots = [s for s in plan['shots'] if overlaps(s['frames'], seg['frames'])]
    eids = {e for s in shots for e in s['events']}
    events = [e for e in plan['events'] if e['id'] in eids]
    actors = {a['id']: a for a in plan['actors']}
    assets = set()
    for s in shots:
        assets.update(s.get('assets', []))
        for aid, role in s['actors'].items():
            if role['visible']:
                assets.update(actors[aid].get('assets', []))
    return {'shots': shots, 'events': events,
            'assets': [a for a in plan.get('assets', []) if a['id'] in assets],
            'dialogue': [d for d in plan.get('dialogue', [])
                         if seg['frames'][0] <= d['frames'][0] <= d['frames'][1] <= seg['frames'][1]]}


def prompt(plan, seg):
    payload = segment_payload(plan, seg); start = seg['frames'][0]; fps = plan['fps']
    names = {a['id']: a['name'] for a in plan['actors']}
    def clock(fr):
        return f'{(fr[0]-start)/fps:.3f}—{(fr[1]-start+1)/fps:.3f}秒'
    lines = [f'{seg["id"]}：{(seg["frames"][1]-start+1)/fps:.3f}秒',
             '参考职责：预演规定镜头、空间关系和以下关键事件。正式图片规定身份与外观。',
             '生成完整自然角色；代理颜色仅标记身份。下面分别写出必须保持和自由表演。']
    if plan.get('style'):
        lines.append(plan['style'])
    for s in payload['shots']:
        lines += ['', f'{clock(s["frames"])}｜跟随{names.get(s["pov"], s["pov"])}：{s["intent"]}',
                  f'摄影保持：{s["camera_lock"]}']
        for aid, r in s['actors'].items():
            if not r['visible']:
                continue
            lock = '；'.join(v['reason'] for v in r['controls'].values()) or '保持位置、比例与身份轮廓'
            lines += [f'{names[aid]}｜保留：{lock}。', f'{names[aid]}｜自然表演：{r["generate"]}']
    lines += ['', '本段关键事件：']
    for e in payload['events']:
        lines.append(f'{clock(e["frames"])}｜{e["cause"]} → {e["action"]} → {e["result"]}')
        if e.get('contact_point'):
            lines.append('接触/作用位置：' + e['contact_point'])
    if payload['dialogue']:
        lines += ['', '本段原文对白：']
        for d in payload['dialogue']:
            lines.append(f'{clock(d["frames"])} {names.get(d["speaker"],d["speaker"])}：{d["text"]}')
    lines += ['', '当前段正式素材映射（本地标签，平台尚未点选）：']
    definitions = {a['id']: a for a in plan['actors']}
    visible = {aid for s in payload['shots'] for aid, r in s['actors'].items() if r['visible']}
    confirmed = {a['id'] for a in payload['assets'] if a['status'] == 'confirmed'}
    for aid, a in definitions.items():
        if aid in visible:
            label = a.get('proxy_label', '代理色RGB '+str(a['color']))
            refs = '、'.join('@'+x for x in a.get('assets', []) if x in confirmed)
            lines.append(f'{a["name"]}＝{label}；外观参考：{refs or "正式图缺失/待确认"}')
    for a in payload['assets']:
        if a['status'] == 'confirmed':
            lines.append(f'@{a["id"]}：{a["purpose"]}')
    return '\n'.join(lines) + '\n'


def review_check(plan, review, base):
    require(review.get('plan_hash') == fingerprint(plan), 'review stale after plan change')
    require(review.get('covered_frames') == scope(plan), 'incomplete roughcut review')
    require(review.get('rate') == 1, 'review must use real playback speed')
    require(not review.get('unresolved'), 'unresolved roughcut issues')
    for name in ('story_readability', 'camera_and_continuity', 'unwanted_motion', 'critical_actions'):
        require(review.get('checks', {}).get(name) is True, f'review incomplete: {name}')
    path = (base / review['video']).resolve()
    require(path.is_file(), 'review video missing')
    require(hashlib.sha256(path.read_bytes()).hexdigest() == review.get('video_sha256'), 'review video changed')


def compile_plan(plan_path, out, copy_assets=False, review_path=None, final=False, animation_audit=None):
    plan_path, out = Path(plan_path), Path(out)
    plan = read(plan_path); warnings = validate(plan)
    if final:
        require(review_path and animation_audit, 'final reference requires roughcut review and Blender audit')
        ap = Path(animation_audit); audit = read(ap)
        require(audit.get('plan_hash') == fingerprint(plan) and audit.get('passed') is True,
                'Blender audit failed or stale')
        require(audit.get('frames_checked') == scope(plan)[1]-scope(plan)[0]+1 and
                audit.get('frame_range', [1, audit.get('frames_checked')]) == scope(plan), 'incomplete Blender audit')
        blend = (ap.parent/audit['blend_file']).resolve()
        require(blend.is_file() and hashlib.sha256(blend.read_bytes()).hexdigest() == audit.get('blend_sha256'),
                'Blender source changed since audit')
    if review_path:
        rp = Path(review_path); review_check(plan, read(rp), rp.parent)
        if final:
            require(read(rp).get('blend_sha256') == audit.get('blend_sha256'),
                    'roughcut and audited Blender revision differ')
    require(not out.exists(), f'output exists; choose a new revision directory: {out}')
    # Resolve every requested copy before writing any output.
    sources = {}
    if copy_assets:
        for sg in plan['segments']:
            for a in segment_payload(plan, sg)['assets']:
                if a['status'] == 'confirmed':
                    p = (plan_path.parent / a['path']).resolve()
                    require(p.is_file(), f'{a["id"]}: asset missing at {p}')
                    sources[a['id']] = p
    out.mkdir(parents=True)
    def write(p, value):
        p.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')
    write(out/'制作控制.json', build_spec(plan))
    for sg in plan['segments']:
        folder = out/sg['id']; folder.mkdir()
        payload = segment_payload(plan, sg)
        (folder/'生成提示词.txt').write_text(prompt(plan, sg), encoding='utf8')
        write(folder/'本段事件与时码.json', {'frames': sg['frames'], 'fps': plan['fps'], **payload})
        mapping = []
        for a in payload['assets']:
            row = dict(a)
            if a['id'] in sources:
                src = sources[a['id']]; dst = folder/'资产'/f'{a["id"]}{src.suffix}'
                dst.parent.mkdir(exist_ok=True); shutil.copy2(src, dst)
                row['copy'] = str(dst.relative_to(folder))
                row['sha256'] = hashlib.sha256(dst.read_bytes()).hexdigest()
            mapping.append(row)
        write(folder/'素材映射.json', mapping)
        (folder/'缺项与候选.txt').write_text('\n'.join(
            f'{a["id"]}：{a["status"]}，{a["purpose"]}；不可自动绑定'
            for a in payload['assets'] if a['status'] != 'confirmed'), encoding='utf8')
    report = {'plan_hash': fingerprint(plan), 'warnings': warnings,
              'status': 'local_reference_reviewed' if final else 'draft',
              'roughcut_review_record_checked': bool(review_path),
              'visual_quality_proved_by_this_script': False,
              'seedance_generation': 'not_tested', 'uploaded': False}
    write(out/'编译记录.json', report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan'); parser.add_argument('--out')
    parser.add_argument('--copy-assets', action='store_true')
    parser.add_argument('--review', help='roughcut record required by workflow before final reference export')
    parser.add_argument('--final', action='store_true')
    parser.add_argument('--animation-audit')
    args = parser.parse_args()
    try:
        result = (compile_plan(args.plan, args.out, args.copy_assets, args.review, args.final, args.animation_audit)
                  if args.out else {'valid': True, 'warnings': validate(read(args.plan))})
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ContractError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        parser.exit(2, f'ERROR: {exc}\n')


if __name__ == '__main__':
    main()
