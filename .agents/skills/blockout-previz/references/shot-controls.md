# 逐镜制作控制：从取舍到执行

搭建人物、写动作、编译提示词前读。这里的清单控制“展示哪些动作信息”，不替导演自动决定拍法。完整可运行示例是 [shot-plan.json](../examples/shot-plan.json)，示例比例、人物和事件均非本集默认值。

## 工作文件与顺序

本集工作目录保存 `镜头控制.json`；所有帧从1开始、区间含首尾，秒数=(帧−1)/fps，旋转控制为弧度。脚本可从skill目录直接使用；跨独立项目复制完整skill，不引用旧集的制作脚本。

只改既有工程一段时，设置 `frame_range: [起帧, 止帧]`，保留原工程全局帧号；shots、events、segments只覆盖该范围。实际导出提示词再换成段内秒数，不为了通过工具把旧时间轴重排或改写其他镜头。

1. 从剧本和已有确认写每镜视角/摄影、角色功能和事件。运行校验；失败修正对应字段。
2. 编译草稿得到 `制作控制.json`，据此构造需要的部位。背景不统一建完整活动关节；只为关键局部建立控制。不要凭镜表标题自动猜“该演什么”。
3. 制作连续调度，所有新增角色关键帧经 `Controls.key()`；已有工程登记原控制器，不重建。相机继续按导演设计制作。
4. 输出低成本正常速度粗剪；保存实际观看记录，修复叙事/摄影和不想让模型继承的动作；局部细节可升降级但不得删改剧情结果。
5. 保存工程、另进程重开，以同一清单恢复控制绑定并执行全帧核验。正式编译绑定清单、工程和粗剪审核版本；不能套用旧通过记录。

```text
python <skill目录>/scripts/shot_contract.py <工作目录>/镜头控制.json
python <skill目录>/scripts/shot_contract.py <工作目录>/镜头控制.json --out <全新草稿目录>
python <skill目录>/scripts/shot_contract.py <工作目录>/镜头控制.json --out <全新交付目录> --copy-assets --final --review <粗剪审核.json> --animation-audit <动作核验.json>
```

`--out`须为新目录，避免覆盖用户改过的提示词。草稿没有视觉通过资格，编译器不渲染视频、不上传素材、不调用Seedance。现有实际视频按同一段落范围放入对应目录，并另核验帧率、画幅和切点。

## 每镜每角色的选择

|profile|何时用|最多允许的活动控制|
|---|---|---|
|background|仅建立位置/身份；主角也可用|root_position、root_rotation；不需要移动时controls为空|
|reaction|本镜承担发现、倾听、判断或重心变化|以上＋head_rotation、body_rotation|
|contact|动作因果依赖持物、接触、命中、倒地等|以上＋实际需要的left/right_hand、left/right_foot|
|specified|剧情/用户确切指定细节，前三类不足|明确列出的face、fingers、secondary、dance；须绑定kind=specified且有来源的事件|

“最多允许”不是自动全部创建/动画。`controls`只列本镜真正需要的项，逐项写reason、对应events。非根节点活动必须在对应事件时间内发生；根节点的出入/连续位置也需写清理由。`visible=false`只允许根节点活动，不给画外人物制作无意义细节。

**静态轮廓与活动控制分开**：可以保留中性完整人体、固定持物姿态、萌宠耳尾外形；无需为轮廓建立表演曲线。宠物与特殊模型复用本集资产，不调用人形工厂替代。人形工厂是简化备用代理，不覆盖用户已确认角色外观与尺寸。

背景升为关键角色时才增加该镜所需控制；降回背景后，局部保持连续稳定状态，不为“重置”强行归零造成跳动。工具会检查事件结束后的插值漂移。人物根轨迹、视线关系与正在持续的接触不能因换profile而断开。

删细节后仍要看懂谁、为什么、做了什么、结果怎样。若省略步态导致滑步，先调整参考表示或采用合格动作参考，再用小样验证；不能靠“自然走路”四字断言已解决。缺正式编舞时保持队形和关键状态，不通过升级specified为临时四拍循环找理由。

## 清单结构

- `actors`：稳定id、显示名、kind（人形默认为human）、本集height_m/color、initial_position初始位置、proxy_label可读代理色称呼、身份assets。保留用户尺寸/颜色，不从示例复制。编译器只为本次镜头出现过的角色生成制作控制，按可见角色生成上传对应。
- `assets`：id、confirmed/candidate/missing、purpose、path。路径相对清单；confirmed可复制并核验SHA；候选列在缺项文件，不进正式绑定句。
- `shots`：连续且不重叠的frames、id、pov、intent、camera_lock、actors、events、直接需要的环境/道具assets。`camera_lock`写最终摄影，不写“修正某镜遮挡”等制作历史。
- 镜内角色：profile、visible、reason、controls、generate。`generate`写该角色本镜具体的自然表演自由度，不给每镜粘贴同一组情绪形容词。
- `events`：全局唯一id、kind、frames、actors、source、cause、action、result、anchors。镜头只引用与其时间重叠的事件。对白另放dialogue，保持原文和说话人。
- 动作事件kind=action至少有approach/result起止锚点；接触/命中kind=contact/impact另写contact_point，anchors至少含approach、contact、result三阶段，接近先于接触，结果不早于接触。每个anchor指向actor/channel、frame、value三维数值，可附tolerance；单位/控制空间写在制作记录，contact_point只写最终可见接触。确需多参与者对齐时给双方锚点，不能只登记一方就声称双方接触验证通过。
- `segments`：按镜头边界连续覆盖本次制作范围；不把一个关键事件/一句对白截成两半。需拆长事件时，先按剧本完整子动作设计新边界并记录衔接，不能删事件或加速对白来通过校验。
- `platform`：未确定为`{"verified": false}`。核实后记录entry/model/mode/evidence、max_output_seconds、max_reference_seconds；据实际入口填，不把网上某版本上限硬编码。其他格式/数量限制在上传表人工核对。

简短片段：

```json
"npc": {
  "profile": "contact",
  "visible": true,
  "reason": "本镜必须看清商品被放下",
  "controls": {
    "right_hand": {"reason": "保留持物、放下位置及松手结果", "events": ["put_down"]}
  },
  "generate": "自然完成发力、手腕衔接和手指松开；不得改成扔出商品。"
}
```

## Blender接入

在**新工作工程**里导入脚本，参考：

```python
from shot_contract import read
from blender_controls import Controls, build_proxy
plan = read("镜头控制.json")
controls = Controls(plan)
proxy = build_proxy(controls, "npc")  # 只为该角色被声明过的局部建立活动链
controls.key("npc", "right_hand", 72, [0.30, -0.25, 0.10])
```

对已有模型使用 `controls.register(actor_id, channel, bpy.data.objects[具体控制器], "location")` 或 `rotation_euler`。一个控制通道对应一个三维变换属性；手脚位置位于实际控制器父级的局部空间，根位置通常是世界空间。不要混用局部/世界坐标。骨骼/表情等复杂绑定可用明确的驱动控制器适配；未经适配不能声称已检查。

所有相关代理物件加`previz_actor`稳定ID，不能只给受检控制器打标、把其他活动肢体藏在检查外。原模型的额外动画先查清是否用户保留项，再局部处理，不能为了过检查删除手改。人形工厂使用保存到blend的原生IK，不依赖临时Python回调；未声明的手/脚没有活动链，手指/表情/舞步没有默认生成器。

保存后另进程重开：

```python
import json
guard = Controls.recover(plan)
result = guard.audit()
open("动作核验.json", "w", encoding="utf8").write(json.dumps(result, ensure_ascii=False, indent=2))
assert result["passed"], result["errors"]
```

核验覆盖整段整数帧上的已注册控制值，检查未声明动作/属性、越界插值、可达范围和数值锚点。**它不能证明真实网格接触、道具绑定、摄影遮挡或情绪成立**；特殊绑定、未登记动画、约束后的最终世界形态需要额外适配与实际画面检查。必须另核验接触物件、动作结果和摄影机里的可读性，不能将控制目标到位当作画面已合格。

## 粗剪记录和失效规则

只把实际看过、且问题已处理的项设为true；生成字段结构不等于完成审核。

```json
{
  "plan_hash": "由fingerprint(plan)得到",
  "blend_sha256": "这次粗剪所用已保存工程的SHA256",
  "video": "粗剪文件相对本记录的路径",
  "video_sha256": "实际粗剪文件SHA256",
  "covered_frames": [1, 144],
  "rate": 1,
  "checks": {
    "story_readability": true,
    "camera_and_continuity": true,
    "unwanted_motion": true,
    "critical_actions": true
  },
  "unresolved": []
}
```

模型周期看播放画面，不等于逐帧或听辨验收；另记截图和具体时间范围。完整粗剪或“整片＋变更片段”的复查必须能追溯到最终版本；不能未看就填写全覆盖。更改清单、工程或粗剪后旧记录失效，按实际受影响范围重查再形成新记录。正式编译核对三个哈希及Blender全帧结果，**不自动制造创作通过结论**。

## 验证工具本身

```text
python <skill目录>/scripts/test_contract.py
blender --background --factory-startup --python <skill目录>/scripts/test_blender_controls.py -- <独立测试目录>
blender --background <独立测试目录>/controls_test.blend --python <skill目录>/scripts/test_blender_controls.py -- <独立测试目录> --reopen
```

测试只能在新建的独立目录、factory-startup或该测试保存的blend上运行，不对用户工程执行。它检验流程约束、按需构造、原生IK重开与拒绝错误的行为，不检验专业导演质量或Seedance生成效果。
