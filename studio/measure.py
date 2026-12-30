"""Prints catalogue dimensions and the screen path of the cardholder's top edge (for the opening light)."""
import json, sys
from film import *
from bpy_extras.object_utils import world_to_camera_view

out = {}
for cut, w, h in (("wide", 1280, 720), ("tall", 640, 1138)):
    F = Film(cut, "cognac"); F.set(0)
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = w, h
    bpy.context.view_layer.update()
    W, H, r, z = 102.0, 74.0, 6.5, -2.0
    P = [(-W / 2, y) for y in np.linspace(5, H - r, 12)]
    P += [(-W / 2 + r - r * math.cos(a), H - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)[1:]]
    P += [(x, H) for x in np.linspace(-W / 2 + r, W / 2 - r, 12)[1:]]
    P += [(W / 2 - r + r * math.sin(a), H - r + r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)[1:]]
    P += [(W / 2, y) for y in np.linspace(H - r, 34, 8)[1:]]
    v = np.array([(x, y, z) for x, y in P])
    V = stand(v) * S
    m = np.array(F.e.matrix_world)
    V = V @ m[:3, :3].T + m[:3, 3]
    q = [world_to_camera_view(sc, sc.camera, Vector(p)) for p in V]
    out[cut] = "M" + "L".join(f"{a.x * w:.1f} {(1 - a.y) * h:.1f}" for a in q)
print("PATHS", json.dumps(out))
for pid, kw in (("zip-pouch", {}), ("loop-keyring", {}), ("travel-wash-bag", {}), ("weekender", {})):
    reset(); BUILD[pid](FINISHES[pid][0], **kw); bpy.context.view_layer.update()
    c = cloud(); print("SIZE", pid, np.round(np.ptp(c, axis=0), 0), "zmax", round(c[:, 2].max()))
