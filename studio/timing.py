"""When each frame of the film is taken."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = {"wide": 132, "tall": 132}
END = 0.90                                   # the picture is at rest from here to the end of the stage


def positions(cut):
    """When each frame is taken. Mostly spaced by how far the picture travels (pace.json, from pace.py), so quick moves get more frames."""
    p, path = np.array(json.load(open(f"{HERE}/pace.json"))[cut])[:, :2].T
    s = .65 * path / path[-1] + .35 * p / END
    return np.interp(np.linspace(0, 1, FRAMES[cut]), s, p)
