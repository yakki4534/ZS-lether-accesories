"""Where the picture is at every moment of the film. python pace.py [--again]  ->  pace.json and src/data/pace.ts

For each cut, at closely spaced film positions p:
  path   how far the picture has travelled so far, in frame heights, so frames and scrolling can be spaced by movement
  warp   a 2D affine map (a b c d e f, in fractions of the frame) that follows the leather in view. The map from one
         moment to another, warp(q) * inverse(warp(p)), lets the player carry a frame to a position between two frames.
"""
import json, os, sys
from film import *
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = .0025


def measure(cut):
    F = Film(cut, "cognac")
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (1600, 900) if cut == "wide" else (780, 1387)
    rng, P = np.random.default_rng(1), []
    for o in meshes():
        if "card" in o.name:
            continue
        V = o.data.vertices
        for i in rng.choice(len(V), min(len(V), 260), replace=False):
            P.append((o, V[int(i)].co.copy(), V[int(i)].normal.copy()))
    ps = np.arange(0, END + 1e-9, STEP)
    seen, face = [], []
    for p in ps:
        F.set(float(p)); bpy.context.view_layer.update()
        cam = sc.camera
        row, ok = [], []
        for o, co, no in P:
            w = o.matrix_world @ co
            q = world_to_camera_view(sc, cam, w)
            row.append((q.x, 1 - q.y))
            ok.append((o.matrix_world.to_3x3() @ no).normalized().dot((cam.matrix_world.translation - w).normalized()) > .25)
        seen.append(row); face.append(ok)
    X, ok = np.array(seen), np.array(face)
    A, path, out, err = np.eye(3), 0.0, [], 0.0
    aspect = sc.render.resolution_x / sc.render.resolution_y
    for i in range(len(ps)):
        if i:
            a, b = X[i - 1], X[i]
            m = ok[i - 1] & ok[i] & (np.abs(a - .5) < .55).all(1) & (np.abs(b - .5) < .55).all(1)
            G = np.c_[a[m], np.ones(m.sum())]
            M = np.linalg.lstsq(G, b[m], rcond=None)[0].T
            err = max(err, float(np.sqrt((((G @ M.T - b[m]) * (aspect, 1)) ** 2).sum(1).mean())))
            A = np.vstack([M, (0, 0, 1)]) @ A
            path += float(np.sqrt((((b[m] - a[m]) * (aspect, 1)) ** 2).sum(1).mean()))
        out.append([round(float(ps[i]), 4), round(path, 4), *[round(float(v), 5) for v in (A[0, 0], A[1, 0], A[0, 1], A[1, 1], A[0, 2], A[1, 2])]])
    print(cut, "travels", round(path, 2), "frame heights; worst misfit per step", round(err, 5), flush=True)
    return out


if __name__ == "__main__":
    if "--again" in sys.argv or not os.path.exists(f"{HERE}/pace.json"):
        json.dump({c: measure(c) for c in ("wide", "tall")}, open(f"{HERE}/pace.json", "w"))
    # The scroll: half by film position, half by movement, so no stretch of scrolling moves the picture much faster than another.
    rows = []
    for cut, table in json.load(open(f"{HERE}/pace.json")).items():
        p, path = np.array(table)[:, :2].T
        x = .93 * (.5 * p / END + .5 * path / path[-1])
        rows.append(f"  {cut}: [{', '.join(f'{v:.4g}' for v in np.interp(np.arange(0, END + .001, .02), p, x))}],")
    open(f"{HERE}/../src/data/pace.ts", "w").write(
        "/** Made by studio/pace.py. How far down the stage each film position sits, every 0.02 of the film. */\n"
        "export const PACE = {\n" + "\n".join(rows) + "\n} as const\n")
