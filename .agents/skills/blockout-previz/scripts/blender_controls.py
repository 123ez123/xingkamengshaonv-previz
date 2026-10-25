"""Use inside Blender: selective proxy construction, guarded keys, read-only audit.

The guard does not infer a performance or replace a visual review. It rejects
undeclared motion and checks numeric action anchors against evaluated controls.
"""
import json
import hashlib
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_contract import ContractError, build_spec, fingerprint, permission, require, scope, validate


class Controls:
    def __init__(self, plan, scene=None):
        validate(plan)
        self.plan = plan
        self.scene = scene or bpy.context.scene
        self.bindings = {}

    def register(self, actor, channel, obj, path):
        require((actor, channel) not in self.bindings, f'duplicate binding: {actor}/{channel}')
        require(path in ('location', 'rotation_euler', 'scale'), 'only xyz transform bindings supported')
        obj['previz_actor'] = actor
        bindings = json.loads(obj.get('previz_controls', '[]'))
        require(not any(b['path'] == path for b in bindings), f'property already bound: {obj.name}/{path}')
        bindings.append({'actor': actor, 'channel': channel, 'path': path})
        obj['previz_controls'] = json.dumps(bindings)
        self.bindings[actor, channel] = (obj, path)

    @classmethod
    def recover(cls, plan, scene=None):
        """Recover saved bindings without changing the saved scene."""
        result = cls(plan, scene)
        for obj in result.scene.objects:
            for item in json.loads(obj.get('previz_controls', '[]')):
                key = item['actor'], item['channel']
                require(key not in result.bindings, f'duplicate saved binding: {key}')
                result.bindings[key] = obj, item['path']
        return result

    def key(self, actor, channel, frame, value):
        require(type(frame) is int, 'key frame must be integer')
        permission(self.plan, actor, channel, frame)
        require((actor, channel) in self.bindings, f'control not constructed: {actor}/{channel}')
        require(len(value) == 3 and all(math.isfinite(v) for v in value), 'finite xyz values required')
        obj, path = self.bindings[actor, channel]
        if 'previz_reach_origin' in obj:
            require((Vector(value)-Vector(obj['previz_reach_origin'])).length <= obj['previz_max_reach'],
                    f'{actor}/{channel}: unreachable contact; revise blocking')
        setattr(obj, path, value)
        obj.keyframe_insert(data_path=path, frame=frame)

    def audit(self, tolerance=1e-4):
        """Evaluate ALL integer frames; detect bypasses, drift and missing anchors.

        Numeric anchor checks concern local control-space xyz/radians only.
        They do not prove visible contact, skin/prop collision, framing or emotion.
        """
        errors = []
        first_frame, last_frame = scope(self.plan)
        original_frame = self.scene.frame_current
        registered = {obj for obj, _ in self.bindings.values()}
        actor_ids = {a['id'] for a in self.plan['actors']}
        for obj in self.scene.objects:
            if obj.get('previz_actor') in actor_ids:
                allowed_paths = {path for target, path in self.bindings.values() if target == obj}
                ad = obj.animation_data
                curves = list(ad.drivers) if ad else []
                action = ad.action if ad else None
                if action:
                    curves += list(getattr(action, 'fcurves', []))
                    for layer in getattr(action, 'layers', []):
                        for strip in layer.strips:
                            for bag in getattr(strip, 'channelbags', []):
                                curves += list(bag.fcurves)
                for curve in curves:
                    active = (bool(getattr(curve, 'driver', None)) or
                              any(first_frame <= k.co.x <= last_frame for k in curve.keyframe_points) or
                              any(abs(curve.evaluate(f)-curve.evaluate(first_frame)) > tolerance
                                  for f in range(first_frame+1, last_frame+1)))
                    if active and curve.data_path not in allowed_paths:
                        errors.append(f'undeclared animated property: {obj.name}/{curve.data_path}')
            if obj.get('previz_actor') in actor_ids and obj not in registered:
                ad = obj.animation_data
                if ad and ad.drivers:
                    errors.append(f'unregistered animated part: {obj.name}')
        previous = {}
        total = last_frame-first_frame+1
        anchors = {}
        for e in self.plan['events']:
            for a in e.get('anchors', []):
                anchors.setdefault(a['frame'], []).append((e['id'], a))
        try:
            for frame in range(first_frame, last_frame + 1):
                self.scene.frame_set(frame)
                for (aid, channel), (obj, path) in self.bindings.items():
                    val = tuple(getattr(obj, path))
                    if 'previz_reach_origin' in obj and path == 'location':
                        if (Vector(val)-Vector(obj['previz_reach_origin'])).length > obj['previz_max_reach'] + tolerance:
                            errors.append(f'unreachable contact: {aid}/{channel}@{frame}')
                    if (aid, channel) in previous:
                        delta = max(abs(a-b) for a, b in zip(val, previous[aid, channel]))
                        if delta > tolerance:
                            try:
                                permission(self.plan, aid, channel, frame)
                            except ContractError as exc:
                                errors.append(f'motion outside contract: frame {frame}: {exc}')
                    previous[aid, channel] = val
                for eid, anchor in anchors.get(frame, []):
                    binding = self.bindings.get((anchor['actor'], anchor['channel']))
                    if not binding:
                        errors.append(f'{eid}: missing anchor control {anchor["actor"]}/{anchor["channel"]}')
                        continue
                    obj, path = binding
                    distance = (Vector(getattr(obj, path))-Vector(anchor['value'])).length
                    if distance > anchor.get('tolerance', tolerance):
                        errors.append(f'{eid}: anchor missed at {frame}, delta={distance:.6f}')
        finally:
            self.scene.frame_set(original_frame)
        blend = Path(bpy.data.filepath) if bpy.data.filepath else None
        return {'plan_hash': fingerprint(self.plan), 'frames_checked': total, 'frame_range': [first_frame,last_frame],
                'passed': not errors, 'errors': errors,
                'blend_file': str(blend) if blend else None,
                'blend_sha256': hashlib.sha256(blend.read_bytes()).hexdigest() if blend and blend.is_file() else None,
                'visual_contact_or_performance_proved': False}


def build_proxy(controls, actor_id, collection=None):
    """Small human fallback; pets/special rigs should register existing controls.

    Body proportions are placeholders. Height/color come ONLY from the supplied
    episode data. Only declared hand/foot controls get an articulated chain.
    Existing user objects are never cleared or modified by this factory.
    """
    spec = build_spec(controls.plan)['actors'][actor_id]
    require(spec.get('kind', 'human') == 'human', 'use a dedicated local proxy for non-humans')
    require(not spec['detail_channels'], 'specified detail needs an explicit custom builder')
    require(not any(o.get('previz_actor') == actor_id for o in controls.scene.objects),
            f'{actor_id}: existing proxy; register existing controls instead of rebuilding')
    col = collection or bpy.data.collections.new('预演控制_' + actor_id)
    if collection is None:
        controls.scene.collection.children.link(col)
    h = spec['height_m']
    material = bpy.data.materials.new('身份_' + actor_id)
    material.diffuse_color = (*spec['color'], 1)

    def adopt(obj, name, parent):
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        col.objects.link(obj); obj.name = actor_id + '_' + name
        obj.parent = parent; obj['previz_actor'] = actor_id
        if obj.type == 'MESH':
            obj.data.materials.append(material)
        return obj

    def empty(name, pos, parent=None):
        obj = bpy.data.objects.new(actor_id+'_'+name, None); col.objects.link(obj)
        obj.parent = parent; obj.location = pos; obj['previz_actor'] = actor_id
        return obj

    def sphere(name, pos, scale, parent):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8)
        obj = adopt(bpy.context.object, name, parent)
        obj.location = pos; obj.scale = scale
        return obj

    def rod(name, a, b, radius, parent):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=radius, depth=1)
        obj = adopt(bpy.context.object, name, parent)
        obj.location = (a+b)*.5; obj.rotation_euler = (b-a).to_track_quat('Z', 'Y').to_euler()
        obj.scale.z = (b-a).length
        return obj

    root = empty('连续根', spec.get('initial_position', (0, 0, 0)))
    body = empty('整体重心', (0, 0, h*.5), root)
    head = empty('脸向', (0, 0, h*.4), body)
    sphere('头', (0, 0, 0), (h*.085, h*.075, h*.10), head)
    sphere('面朝标记', (0, -h*.071, 0), (h*.046, h*.012, h*.056), head)
    sphere('躯干', (0, 0, h*.14), (h*.115, h*.075, h*.20), body)
    sphere('骨盆', (0, 0, 0), (h*.10, h*.065, h*.08), body)
    rod('颈', (0, 0, h*.28), (0, 0, h*.34), h*.035, body)
    controls.register(actor_id, 'root_position', root, 'location')
    controls.register(actor_id, 'root_rotation', root, 'rotation_euler')
    controls.register(actor_id, 'body_rotation', body, 'rotation_euler')
    controls.register(actor_id, 'head_rotation', head, 'rotation_euler')
    for side, sign in [('left', -1), ('right', 1)]:
        for part in ('hand', 'foot'):
            ch = f'{side}_{part}'
            if part == 'hand':
                a = Vector((sign*h*.12, 0, h*.26)); b = Vector((sign*h*.19, -h*.025, -h*.04))
                radius = h*.033
            else:
                a = Vector((sign*h*.065, 0, -h*.025)); b = Vector((sign*h*.075, 0, -h*.46))
                radius = h*.043
            if ch not in spec['articulated_parts']:
                rod(ch+'_中性轮廓', a, b, radius, body)
                sphere(ch+'_末端', b, (radius, radius, radius), body)
                continue
            target = empty(ch+'_目标', b, body)
            controls.register(actor_id, ch, target, 'location')
            midpoint = (a+b)*.5 + Vector((0, -h*.05, 0))
            upper = rod(ch+'_近段', a, midpoint, radius, body)
            lower = rod(ch+'_远段', midpoint, b, radius*.85, body)
            sphere(ch+'_末端', (0, 0, 0), (radius, radius, radius), target)
            target['previz_reach_origin'] = list(a)
            target['previz_max_reach'] = (midpoint-a).length+(b-midpoint).length
            # Native saved IK + armature modifiers: works after reopening without handlers.
            arm_data = bpy.data.armatures.new(actor_id+'_'+ch+'_骨架')
            arm = bpy.data.objects.new(arm_data.name, arm_data); col.objects.link(arm)
            arm.parent = body; arm['previz_actor'] = actor_id
            bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
            bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
            bn1 = arm_data.edit_bones.new('upper'); bn1.head = a; bn1.tail = midpoint
            bn2 = arm_data.edit_bones.new('lower'); bn2.head = midpoint; bn2.tail = b
            bn2.parent = bn1; bn2.use_connect = True
            bpy.ops.object.mode_set(mode='OBJECT')
            ik = arm.pose.bones['lower'].constraints.new('IK')
            ik.target = target; ik.chain_count = 2; ik.use_stretch = False
            for mesh, bone in ((upper, 'upper'), (lower, 'lower')):
                group = mesh.vertex_groups.new(name=bone)
                group.add(list(range(len(mesh.data.vertices))), 1.0, 'REPLACE')
                mod = mesh.modifiers.new('必要局部动作', 'ARMATURE'); mod.object = arm
    root['previz_plan_hash'] = fingerprint(controls.plan)
    root['previz_articulated_parts'] = json.dumps(spec['articulated_parts'])
    return {'root': root, 'body': body, 'head': head,
            'articulated_parts': spec['articulated_parts']}
