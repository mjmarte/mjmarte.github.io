#!/usr/bin/env python3
"""Render the three brains in the Research section. No patient data: a template head and brain, and atlases.

    python3 tools/brain_pictures.py ArterialAtlas_182.nii folder_of_hcp1065_tracts

Needs nilearn, nibabel, scipy, scikit-image, pyvista and pillow. nilearn fetches the MNI ICBM152 2009a
template and the Harvard-Oxford atlas. The arterial atlas is Liu et al., Scientific Data 2023,
https://www.nitrc.org/projects/arterialatlas (CC BY-SA 4.0). The pathways are the HCP1065 tractography atlas, Yeh,
Nature Communications 2022, https://brain.labsolver.org/hcp_trk_atlas.html (IFOF_L.trk and ILF_L.trk).
"""
import pathlib
import sys

import nibabel as nib
import numpy as np
import pyvista as pv
import scipy.sparse as sp
from nilearn import datasets
from nilearn.image import resample_to_img
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage import measure, segmentation

assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
# Johns Hopkins Medicine blue, ruby, teal and gold
NAVY, RUBY, TEAL, GOLD = (np.array(c, float) for c in ((0, 45, 114), (150, 40, 46), (0, 134, 145), (235, 170, 0)))
WHITE = np.array([250, 249, 247.0])
GLASS, SHADOW, OUTLINE, CORE = (np.array(c) / 255 for c in ((138, 150, 172), (24, 34, 58), (60, 72, 98), (214, 217, 224)))
MM = 6.4      # pixels per millimetre in the master
SHOWN = 1.2   # pixels per millimetre on the page; the files hold three times that for sharp screens
# a small ring of five: one electrode over the side of the right hemisphere and four around it, evenly spaced
CENTRE, RING = (64, -16, 34), 34  # a point on the cortex in template space, and millimetres between middle and ring
MNI = ("Drawn from the MNI ICBM152 2009a template. Copyright (C) 1993-2004 Louis Collins, McConnell Brain Imaging Centre, "
       "Montreal Neurological Institute, McGill University. Used with permission of its licence, which asks that this notice "
       "appear in all copies.")
ATLAS = (" The colored area lies in the middle cerebral artery territory of the Digital 3D Brain MRI Arterial Territories Atlas, "
         "(C) 2021 The Johns Hopkins University (Liu et al., Scientific Data 2023). This picture is shared under the same "
         "licence, CC BY-SA 4.0.")

PATHWAYS = (" The pathways are from the HCP1065 tractography atlas (Yeh, Nature Communications 2022), CC BY-SA 4.0. This picture "
            "is shared under the same licence.")


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def ramp(v, low, width):
    return np.clip((v - low) / width, 0, 1)


# ---- surfaces ----------------------------------------------------------------------------------------------------

template = datasets.fetch_icbm152_2009()
A = nib.load(template["gm"]).affine
tissue = nib.load(template["gm"]).get_fdata() + nib.load(template["wm"]).get_fdata()


def surface(volume, level, rounds, band):
    points, faces, _, _ = measure.marching_cubes(volume, level)
    mesh = pv.PolyData((A[:3, :3] @ points.T).T + A[:3, 3], np.c_[np.full(len(faces), 3), faces].ravel())
    mesh = mesh.connectivity("largest").smooth_taubin(n_iter=rounds, pass_band=band)
    return mesh.compute_normals(cell_normals=False, auto_orient_normals=True, split_vertices=False)


def sample(volume, points, affine=A):
    return ndi.map_coordinates(volume, np.linalg.inv(affine[:3, :3]) @ (points.T - affine[:3, 3:]), order=1)


def largest(mask):
    parts, n = ndi.label(mask)
    return parts == np.argmax(ndi.sum(mask, parts, range(1, n + 1))) + 1


def split_brain():
    """1 cerebrum, 2 cerebellum, 3 brainstem: atlas seeds, grown to where the tissue thins out."""
    def atlas(threshold):
        img = datasets.fetch_atlas_harvard_oxford(f"sub-maxprob-thr{threshold}-1mm").maps
        img = resample_to_img(img, nib.load(template["gm"]), interpolation="nearest", force_resample=True, copy_header=True)
        return np.rint(np.asarray(img.dataobj)).astype(int)
    sure, loose = atlas(50), atlas(0)
    xyz = (A[:3, :3] @ np.indices(tissue.shape).reshape(3, -1) + A[:3, 3:]).reshape(3, *tissue.shape)
    seed = np.zeros(tissue.shape, int)
    seed[ndi.binary_erosion((sure > 0) & (sure != 8), iterations=2)] = 1
    seed[ndi.binary_erosion(sure == 8, iterations=2)] = 3
    rest = (tissue > 0.4) & (loose == 0) & (xyz[1] < -34) & (xyz[2] < -14)
    parts, n = ndi.label(ndi.binary_erosion(rest, iterations=3))
    seed[parts == np.argmax(ndi.sum(rest, parts, range(1, n + 1))) + 1] = 2
    return segmentation.watershed(-ndi.gaussian_filter(tissue, 0.8), seed, mask=tissue > 0.15)


def brain_surface(parts):
    v = ndi.gaussian_filter(tissue, 0.55)
    seam = ndi.binary_dilation(parts == 2) & ndi.binary_dilation(parts == 1)  # opened a little, so the two shade apart
    return surface(np.where(ndi.gaussian_filter(seam.astype(float), 0.7) > 0.35, v * 0.45, v), 0.55, 26, 0.09)


def head_surface():
    head = ndi.gaussian_filter(nib.load(template["t1"]).get_fdata(), 0.9) > 28  # half the brightness of the scalp
    head = ndi.binary_closing(np.pad(head, 12), iterations=8)[12:-12, 12:-12, 12:-12]
    for z in range(head.shape[2]):
        head[:, :, z] = ndi.binary_fill_holes(head[:, :, z])
    pad = np.pad(largest(head).astype(np.float32), ((0, 0), (0, 0), (6, 0)), mode="edge")
    mesh = surface(ndi.gaussian_filter(pad, 1.8)[:, :, 6:], 0.5, 40, 0.03)
    open_neck = mesh.extract_cells(np.where(mesh.cell_centers().points[:, 2] > -71.2)[0]).extract_surface(algorithm="dataset_surface")
    return open_neck.compute_normals(cell_normals=False, auto_orient_normals=True, split_vertices=False)


# ---- what is colored ------------------------------------------------------------------------------------------------

def right_cerebellum(parts, points):
    """The right hemisphere of the cerebellum, split from the middle along its own folds, as a weight per point."""
    inside, x = parts == 2, A[0, 0] * np.indices(tissue.shape)[0] + A[0, 3]
    seed = np.zeros(tissue.shape, int)
    seed[inside & (x > 13)], seed[inside & (x < -13)], seed[inside & (np.abs(x) < 1.6)] = 1, 2, 3
    lobes = segmentation.watershed(-ndi.gaussian_filter(tissue, 0.7), seed, mask=ndi.binary_dilation(inside))
    right = largest(ndi.binary_opening(lobes == 1, ndi.generate_binary_structure(3, 1), iterations=4))
    right = ndi.binary_dilation(right, iterations=2) & (lobes == 1)
    w = sample(ndi.gaussian_filter(right.astype(float), 1.0), points)
    whole = sample(ndi.gaussian_filter(inside.astype(float), 0.8), points)
    w = np.where(points[:, 0] > 0, np.minimum(w * 1.35, whole * 1.05 - 0.02), 0)
    # near the top the hemisphere runs into the middle without a fold, so the colour stops 8 mm from the midline there
    edge = ramp(points[:, 2], -30, 6) * 8
    w = np.clip(w * np.clip((points[:, 0] - edge) / 1.2 + 0.5, 0, 1), 0, 1)
    return ramp(w, 0.35, 0.3)


def right_mca(brain, atlas_file, centre):
    """An example stroke, not a patient: the frontal and parietal parts of the right middle cerebral artery's
    territory, down to the Sylvian fissure and out to about 5 cm from the middle electrode."""
    atlas = nib.load(atlas_file)
    territory = np.isin(np.asarray(atlas.dataobj)[..., 0], (8, 10, 16))  # frontal, parietal, insular
    territory = ndi.gaussian_filter(ndi.binary_dilation(territory, iterations=2).astype(np.float32), 1.6)
    # the file's header gives no origin; this is the standard 182 x 218 x 182 grid of the template at 1 mm
    grid = np.array([[-1, 0, 0, 90], [0, 1, 0, -126], [0, 0, 1, -72], [0, 0, 0, 1.0]])
    p, f = brain.points, brain.faces.reshape(-1, 4)[:, 1:]
    i, j = np.r_[f[:, 0], f[:, 1], f[:, 2], f[:, 1], f[:, 2], f[:, 0]], np.r_[f[:, 1], f[:, 2], f[:, 0], f[:, 0], f[:, 1], f[:, 2]]
    near = sp.csr_matrix((np.ones(len(i)), (i, j)), shape=(len(p),) * 2)
    near = sp.diags(1 / np.maximum(np.asarray(near.sum(1)).ravel(), 1)) @ near

    def smooth(v, rounds):
        for _ in range(rounds):
            v = 0.5 * v + 0.5 * (near @ v)
        return v
    w = ramp(smooth(sample(territory, p, grid) * (p[:, 0] > 0), 40), 0.25, 0.5)
    w = smooth(w * (p[:, 0] > 4), 45)
    away = np.linalg.norm((p - (centre[0] - centre[1] * 22)) * np.array([0.6, 1, 1]), axis=1)
    # a slow, fixed wobble keeps the front and back edges from looking like a circle
    rng = np.random.default_rng(4)
    wobble = sum(np.sin(p @ rng.normal(size=3) * k + rng.uniform(0, 6.28)) for k in (0.06, 0.08, 0.11, 0.14))
    away += 10 * wobble / np.abs(wobble).max()
    return ramp(w * (1 - ramp(away, 50, 8)), 0.35, 0.3)


def on_scalp(head, point):
    """Move a point on the cortex out to the scalp, along the head's own surface direction there."""
    tree, normals, p = cKDTree(head.points), head["Normals"], np.array(point, float)
    n = unit(normals[tree.query(p, k=60)[1]].mean(0))
    for _ in range(3):
        distance, hit = tree.query(p + np.linspace(0, 45, 181)[:, None] * n)
        q = head.points[hit[np.argmin(distance)]]
        n = unit(normals[tree.query(q, k=400)[1]].mean(0))
    return q, n


def ring(head, centre):
    q, n = on_scalp(head, centre)
    tree, normals = cKDTree(head.points), head["Normals"]
    a = unit(np.cross([0, 0, 1.0], n))
    b = np.cross(n, a)
    out = [(q, n)]
    for t in np.radians((45, 135, 225, 315)):
        d, p, m = a * np.cos(t) + b * np.sin(t), q, n
        for _ in range(17):  # walk along the scalp in 2 mm steps, so the spacing follows its curve
            d = unit(d - m * (d @ m))
            p = head.points[tree.query(p + d * RING / 17, k=12)[1]].mean(0)
            m = unit(normals[tree.query(p, k=400)[1]].mean(0))
        out.append((p, m))
    return out


def cup(q, n, r=8.4, h=6.0):
    """An electrode holder: a short round cup with a soft rim."""
    turn = np.linspace(0, np.pi / 2, 9)
    profile = ([(0, h - 1.4), (r - 2.7, h - 1.4), (r - 2.2, h)] + [(r - 1.5 + 1.5 * np.sin(t), h - 1.5 + 1.5 * np.cos(t)) for t in turn]
               + [(r, 0), (r + 1.1, -0.3), (r + 1.1, -1.4)])
    a = unit(np.cross(n, [0.3, 0.1, 1]))
    b = np.cross(n, a)
    g = np.array([[q + n * z + s * (a * np.cos(t) + b * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 97)] for s, z in profile])
    mesh = pv.StructuredGrid(g[..., 0], g[..., 1], g[..., 2]).extract_surface(algorithm="dataset_surface").triangulate()
    return mesh.compute_normals(cell_normals=False, split_vertices=True, feature_angle=38, consistent_normals=True)


# ---- pictures ----------------------------------------------------------------------------------------------------

def picture(brain, colours, head, camera, focus, electrodes, name, notice, size=1500, pathways=(), shown=SHOWN):
    """Three passes from one camera, put together by hand: the brain, the glass head, the electrodes."""
    eye, focus = unit(camera), np.array(focus, float)
    right = unit(np.cross((0, 0, 1.0), eye))
    up = np.cross(eye, right)

    def stage(background="white", depth=False):
        p = pv.Plotter(off_screen=True, window_size=(size, size), lighting="none")
        p.set_background(background)
        p.camera_position = [tuple(focus + eye * 600), tuple(focus), (0, 0, 1)]
        p.enable_parallel_projection()
        p.camera.parallel_scale = size / 2 / MM
        if depth:
            p.enable_ssao(radius=8, bias=0.4, kernel_size=128)
        p.enable_anti_aliasing("ssaa")
        return p

    def light(p, key, fill, top):
        for d, power in ((eye + up * 0.9 + right * 0.5, key), (eye * 0.8 - right, fill), (up, top)):
            p.add_light(pv.Light(position=tuple(focus + d * 400), focal_point=tuple(focus), intensity=power, light_type="scene light"))

    def shot(p):
        p.camera.clipping_range = (50, 1200)
        image = p.screenshot(None, transparent_background=True, return_img=True)
        p.close()
        return np.asarray(image, float) / 255

    def unlit(mesh, v):
        mesh, p = mesh.copy(), stage("black")
        mesh["rgb"] = (np.c_[v, v, v].clip(0, 1) * 255).astype(np.uint8)
        p.add_mesh(mesh, scalars="rgb", rgb=True, lighting=False)
        return shot(p)[..., 0]

    colour, alpha = np.zeros((size, size, 3)), np.zeros((size, size))

    def put(c, a):
        nonlocal colour, alpha
        colour = c * a[..., None] + colour * (1 - a[..., None])
        alpha = a + alpha * (1 - a)

    p, tinted = stage(depth=True), brain.copy()
    tinted["rgb"] = np.clip(colours, 0, 255).astype(np.uint8)
    p.add_mesh(tinted, scalars="rgb", rgb=True, smooth_shading=True, ambient=0.64, diffuse=0.42, specular=0.04)
    light(p, 0.72, 0.30, 0.20)
    image = shot(p)
    put(image[..., :3], image[..., 3])

    if pathways:  # the cortex fades to glass and the pathways show inside it
        base = colour.copy()
        colour = 1 - (1 - colour) * 0.55
        p = stage(depth=True)
        for lines, tint in pathways:
            p.add_mesh(lines, color=tuple(tint / 255), smooth_shading=True, ambient=0.45, diffuse=0.6, specular=0.25, specular_power=20)
        light(p, 0.85, 0.30, 0.25)
        image = shot(p)
        put(image[..., :3], image[..., 3])
        put(base, unlit(brain, np.where(np.abs(colours - WHITE).sum(1) > 60, 0.92, 0.10) * (brain["Normals"] @ eye > 0)))

    if head is not None:
        facing, points = head["Normals"] @ eye, head.points
        fade = ramp(points[:, 2], -70, 58)
        fade = fade * fade * (3 - 2 * fade) * (1 - ramp(points[:, 1], 78, 16) * np.clip((5 - points[:, 2]) / 25, 0, 1)) * (facing > 0)
        put(GLASS, unlit(head, (0.07 + 0.66 * (1 - facing.clip(0, 1)) ** 2.4) * fade))
        shine = unit(eye + unit(-0.25 * eye + up - 0.55 * right))
        put(np.ones(3), unlit(head, (head["Normals"] @ shine).clip(0, 1) ** 26 * fade * 0.55))

    if electrodes:
        p = stage()
        for q, n in electrodes:
            p.add_mesh(cup(q, n), color=(0.93, 0.93, 0.94), smooth_shading=True, ambient=0.44, diffuse=0.60, specular=0.25, specular_power=30)
            p.add_mesh(pv.Disc(center=q + n * 4.75, inner=0, outer=6.0, normal=n, c_res=96), color=tuple(CORE), ambient=0.60, diffuse=0.40)
            p.add_mesh(pv.Cylinder(center=q + n * 5.6, direction=n, radius=2.3, height=2.6, resolution=60), color=(0.36, 0.39, 0.46), smooth_shading=False, ambient=0.5, diffuse=0.5)
        light(p, 0.78, 0.30, 0.16)
        image = shot(p)
        a = image[..., 3]
        put(SHADOW, ndi.gaussian_filter(np.roll(a, (8, -3), (0, 1)), 7 * MM / 6.36) * 0.5 * (1 - a) * np.clip(alpha * 4, 0, 1))
        put(OUTLINE, np.clip((ndi.grey_dilation(a, size=(5, 5)) - a) * 0.35, 0, 1))
        put(image[..., :3], a)

    rgb = np.where(alpha[..., None] > 1e-4, colour / np.maximum(alpha, 1e-6)[..., None], 1)
    im = Image.fromarray((np.dstack([rgb, alpha]).clip(0, 1) * 255).round().astype(np.uint8), "RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    im = im.resize([round(side * shown * 3 / MM) for side in im.size], Image.LANCZOS)
    exif = Image.Exif()
    exif[0x8298] = notice
    im.save(assets / name, "WEBP", quality=88, alpha_quality=92, method=6, exif=exif)
    print(name, "shown at", *(round(side / 3, 1) for side in im.size))


def pars_triangularis(points):
    atlas = datasets.fetch_atlas_harvard_oxford("cort-maxprob-thr0-1mm")
    img = resample_to_img(atlas.maps, nib.load(template["gm"]), interpolation="nearest", force_resample=True, copy_header=True)
    k = [i for i, name in enumerate(atlas.labels) if "pars triangularis" in name][0]
    mask = ndi.binary_dilation(np.rint(np.asarray(img.dataobj)) == k, iterations=3)
    return ramp(sample(ndi.gaussian_filter(mask.astype(float), 2.5), points) * (points[:, 0] < -30), 0.45, 0.15)


def pathway(file, count, seed=3):
    lines = [np.asarray(s) for s in nib.streamlines.load(file).streamlines]
    length = np.array([np.linalg.norm(np.diff(s, axis=0), axis=1).sum() for s in lines])
    lines = [s for s, n in zip(lines, length) if n > np.percentile(length, 35)]
    pick = np.random.default_rng(seed).choice(len(lines), min(count, len(lines)), replace=False)
    return pv.merge([pv.lines_from_points(ndi.gaussian_filter1d(lines[i], 2, axis=0)).tube(radius=0.55, n_sides=8) for i in pick])


def main(atlas_file, tracts):
    parts = split_brain()
    brain, head = brain_surface(parts), head_surface()
    electrodes = ring(head, CENTRE)

    def tint(w, colour):
        return WHITE + (colour - WHITE) * w[:, None]
    picture(brain, tint(right_cerebellum(parts, brain.points), NAVY), head, (0.42, -1, -0.12), (0, -14, 14), None,
            "fig-cerebellum.webp", MNI)
    picture(brain, tint(right_mca(brain, atlas_file, electrodes[0]), RUBY), head, (1, -0.10, 0.18), (0, -12, 12), electrodes,
            "fig-mca-stroke.webp", MNI + ATLAS)
    tracts = pathlib.Path(tracts)
    lines = [(pathway(tracts / "ILF_L.trk", 260), GOLD), (pathway(tracts / "IFOF_L.trk", 260), TEAL)]
    picture(brain, tint(pars_triangularis(brain.points), RUBY), None, (-1, -0.12, 0.14), (0, -14, 12), None,
            "fig-pathways.webp", MNI + PATHWAYS, pathways=lines, shown=1.42)


if __name__ == "__main__":
    main(*sys.argv[1:])
