"""Homography/animation geometry tests — Phase 4 motion correctness."""
import numpy as np
from PIL import Image

from assetforge import anim


def test_identity_warp_preserves_pixels():
    src = Image.new("RGBA", (40, 60), (200, 30, 30, 255))
    quad = [(0, 0), (40, 0), (40, 60), (0, 60)]
    out = anim.warp_quad(src, quad, (40, 60))
    assert out.getpixel((20, 30))[:3] == (200, 30, 30)


def test_perspective_warp_moves_content():
    src = Image.new("RGBA", (100, 100), (10, 200, 10, 255))
    quad = [(20, 10), (80, 0), (110, 90), (0, 100)]      # skewed
    out = anim.warp_quad(src, quad, (120, 110))
    assert out.getpixel((55, 50))[:3] == (10, 200, 10)   # inside quad carries pixels
    assert out.getpixel((118, 2))[:3] == (0, 0, 0) or out.getpixel((118, 2))[3] == 0


def test_cam_quad_bounds_and_motion():
    q0 = anim.cam_quad(0.0)
    q1 = anim.cam_quad(1.0)
    assert len(q0) == len(q1) == 4
    assert q0 != q1                                       # camera actually moves
    for x, y in q1:
        assert -50 <= x <= 1330 and -50 <= y <= 770       # stays on the 1280x720 canvas


def test_homography_inverse_roundtrip():
    quad = [(30, 40), (990, 60), (975, 700), (285, 682)]
    H = anim._H_from_quad(quad, 1240, 1660)               # canvas -> page
    Hi = np.linalg.inv(H)
    p_canvas, p_page = (500, 300), (600, 800)
    back = anim.project(anim.project(p_canvas, H), Hi)
    assert abs(back[0] - p_canvas[0]) < 1e-6 and abs(back[1] - p_canvas[1]) < 1e-6
    fwd = anim.project(anim.project(p_page, Hi), H)
    assert abs(fwd[0] - p_page[0]) < 1e-6 and abs(fwd[1] - p_page[1]) < 1e-6


def test_fold_factor_geometry():
    # frame at t=0.1 must be strongly folded (right half compressed)
    page = Image.new("RGBA", (400, 300), (220, 210, 190, 255))
    f0 = anim.render_frame(page, {}, [], {"mark": (150, 30, 30), "highlight": (230, 210, 120)},
                           7, 0.10, out_size=(640, 360))
    f1 = anim.render_frame(page, {}, [], {"mark": (150, 30, 30), "highlight": (230, 210, 120)},
                           7, 1.00, out_size=(640, 360))
    a0 = np.array(f0.getchannel("A")); a1 = np.array(f1.getchannel("A"))
    assert (a1 > 0).sum() > (a0 > 0).sum()                 # unfolded covers more canvas
