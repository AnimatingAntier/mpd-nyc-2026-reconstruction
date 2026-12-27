"""第 37 镜 · 牌面参数对照。

先打开 37.blend 的副本。调用一次 apply('bare' / 'pitch' / 'phase' / 'turn')，
即可得到对照页中相应的设置。每种示例都以未改动的文件为起点。
本模块只改当前会话，未包含保存操作。
"""
import math
import bpy

def values(group, prefix):
    return next(n for n in group.nodes if n.name.startswith(prefix) and n.type=='VALUE')

def apply(choice):
    scene=bpy.context.scene
    if not scene.name.startswith('37') or scene.get('source_first')!=1186:
        raise ValueError('请先打开第 37 镜')
    groups=bpy.data.node_groups
    blade=groups['37  ·  R1  /  流动覆膜']
    register=groups['37  ·  基准网格与微孔   /   Register']
    if choice=='bare':
        # Lift just R1's laminate. Its raised type and bright lip stay put.
        values(blade,'覆盖率').outputs[0].default_value=0.0
    elif choice=='pitch':
        # The optical pass reads this value and divides it into four.
        values(register,'格距').outputs[0].default_value=63.0
    elif choice=='phase':
        # Advance the wave without changing the travel of the hinge.
        wave=values(blade,'流速').outputs[0]
        links=[link.to_socket for link in wave.links]
        node=blade.nodes.new('ShaderNodeMath')
        node.operation='ADD';node.label='相位前移  /  弧度'
        node.location=(-1215,35);node.hide=True
        node.inputs[1].default_value=math.pi
        blade.links.new(wave,node.inputs[0])
        for pin in links:blade.links.new(node.outputs[0],pin)
    elif choice=='turn':
        joint=scene.objects['路牌转轴  /  R2']
        joint.delta_rotation_euler[2]+=math.radians(32.)
    elif choice!='main':
        raise KeyError(choice)
    bpy.context.view_layer.update()
