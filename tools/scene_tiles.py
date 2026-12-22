"""Five commit tiles (empty to busiest), lit from the right by the black hole. Small transparent sprites."""
from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"
reset(480, 96, 256, transparent=True); M = std(); LV = [None, (.62, .13, .035), (1, .20, .035), (1, .36, .05), (1, .66, .26)]; PW = [0, .55, 1.0, 1.7, 2.6]
for i in range(5):
    x = (i - 2) * 16; b = mat(f"t{i}", (.105, .112, .175) if i == 0 else (.10, .05, .03), .35, .28, emit=(LV[i], PW[i]) if i else None, Coat_Weight=.6, Coat_Roughness=.08)
    if i:                                                                       # lit from inside: brighter in the middle
        N, L = b.node_tree.nodes, b.node_tree.links; tc = N.new("ShaderNodeTexCoord"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "LENGTH"; mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 1.5; mr.inputs[2].default_value = 6.4; mr.inputs[3].default_value = PW[i] * 1.5; mr.inputs[4].default_value = PW[i] * .42; L.new(tc.outputs["Object"], vm.inputs[0]); L.new(vm.outputs["Value"], mr.inputs[0]); L.new(mr.outputs[0], N["Principled BSDF"].inputs["Emission Strength"])
    prism(rrect(10, 10, 1.9, 8), -2, 1.6, b, .75, 4, loc=(x, 0, 0))
world(.05, (.4, .45, .9)); area((120, 10, 45), (0, 0, 0), (30, 60), 90000, (1, .62, .32)); area((-30, 40, 90), (0, 0, 0), (80, 50), 42000, (.60, .66, 1)); camera((0, 0, 400), (0, 0, 0), ortho=80); render(EXR / "tiles.exr")
L = layers(EXR / "tiles.exr"); f = film(bloom(L[""], 1.2, .04, (2, 5)), .1, 1.12, 1.1)
for i in range(5): save(OUT / f"tile-{i}.webp", f[4:92, i * 96 + 4:i * 96 + 92], L["alpha"][4:92, i * 96 + 4:i * 96 + 92], 88)
cv2.imwrite(str(WORK / "r" / "tiles.png"), (f * L["alpha"][..., None] * 255)[..., ::-1].repeat(2, 0).repeat(2, 1))
