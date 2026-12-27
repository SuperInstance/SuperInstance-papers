#!/usr/bin/env python3
"""
Origin-centric Gaussian splat simulation (synthetic, deterministic).

Scene: N=8192 splats, K=64 clusters in a 200x200x200 world box.
Render: exact front-to-back alpha compositing of 2D-projected Gaussians
(x,y -> 256x256 image, z = depth order). No GPU, no learned anything.

Experiments:
 1. Global-frame vs cluster-origin-relative position storage:
    bytes/splat at equal quantization step; render PSNR at equal bits/coord.
    Also a uniform (unclustered) scene for the honest-loss case.
 2. Chain depth L=1..256: cumulative quantization error growth
    (random offsets vs adversarial identical offsets) + render PSNR.
 3. Hierarchical origins as LOD: progressive residual refinement levels,
    PSNR vs bytes/splat at truncation points vs flat global quantization.
"""
import json
import numpy as np

SEED = 20261227
N = 8192
K = 64
EXTENT = 200.0          # world box side, coords in [-100, 100]
IMG = 256
PX_PER_UNIT = IMG / EXTENT   # 1.28 px/unit
PAYLOAD_BYTES = 32.0    # non-position attrs (scale/rot/color/opacity), illustrative
ORIGIN_OVERHEAD_BYTES = 18.0  # per cluster: origin 3xf32 (12B) + extent 3xf16 (6B)


def make_scene(rng, clustered=True):
    if clustered:
        centers = rng.uniform(-80, 80, size=(K, 3))
        assign = rng.integers(0, K, size=N)
        pos = centers[assign] + rng.normal(0, 3.0, size=(N, 3))
    else:
        assign = rng.integers(0, K, size=N)  # arbitrary grouping (no locality)
        # spatially partitioned grouping: sort into grid cells instead
        pos = rng.uniform(-100, 100, size=(N, 3))
        cell = np.clip(((pos + 100) / EXTENT * 4).astype(int), 0, 3)  # 4x4x4=64 cells
        assign = cell[:, 0] * 16 + cell[:, 1] * 4 + cell[:, 2]
    pos = np.clip(pos, -100, 100)
    sigma = np.exp(rng.normal(np.log(1.2), 0.35, size=N))   # world units
    color = rng.uniform(0.05, 0.95, size=(N, 3))
    opacity = rng.uniform(0.08, 0.30, size=N)
    return pos, assign, sigma, color, opacity


def render(pos, sigma, color, opacity):
    """Exact front-to-back alpha compositing, splats sorted by z (near first)."""
    order = np.argsort(-pos[:, 2])  # larger z = nearer camera
    img = np.zeros((IMG, IMG, 3))
    trans = np.ones((IMG, IMG))
    xy = (pos[:, :2] + 100.0) * PX_PER_UNIT
    sig_px = sigma * PX_PER_UNIT
    for i in order:
        cx, cy = xy[i]
        r = max(2, int(np.ceil(3.0 * sig_px[i])))
        x0, x1 = max(0, int(cx) - r), min(IMG, int(cx) + r + 1)
        y0, y1 = max(0, int(cy) - r), min(IMG, int(cy) + r + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        xs = np.arange(x0, x1) - cx
        ys = np.arange(y0, y1) - cy
        g = np.exp(-(ys[:, None] ** 2 + xs[None, :] ** 2) / (2 * sig_px[i] ** 2))
        a = opacity[i] * g
        w = trans[y0:y1, x0:x1] * a
        img[y0:y1, x0:x1] += w[:, :, None] * color[i]
        trans[y0:y1, x0:x1] *= (1.0 - a)
    return img, trans


def psnr(a, b):
    mse = np.mean((a - b) ** 2)
    return float(10 * np.log10(1.0 / mse)) if mse > 0 else float("inf")


def quantize_range(vals, lo, hi, bits):
    """Uniform scalar quantization of vals (...,d) within [lo,hi] per coord."""
    levels = 2 ** bits - 1
    step = (hi - lo) / levels
    q = np.clip(np.round((vals - lo) / step), 0, levels)
    return lo + q * step


def quantize_global(pos, bits):
    return quantize_range(pos, -100.0, 100.0, bits)


def cluster_bbox(pos, assign):
    mins = np.zeros((K, 3)); maxs = np.zeros((K, 3)); counts = np.zeros(K, int)
    for k in range(K):
        m = assign == k
        counts[k] = m.sum()
        if m.any():
            mins[k] = pos[m].min(axis=0); maxs[k] = pos[m].max(axis=0)
    return mins, maxs, counts


def quantize_local(pos, assign, bits):
    mins, maxs, _ = cluster_bbox(pos, assign)
    out = np.empty_like(pos)
    for k in range(K):
        m = assign == k
        if m.any():
            out[m] = quantize_range(pos[m], mins[k], maxs[k], bits)
    return out


def bits_for_step(ranges, step):
    """Bits/coord needed so quantization step <= target, ranges = widths array."""
    return np.ceil(np.log2(ranges / step + 1))


def exp1(rng):
    res = {}
    for name, clustered in [("clustered", True), ("uniform_gridcells", False)]:
        pos, assign, sigma, color, opacity = make_scene(rng, clustered)
        mins, maxs, counts = cluster_bbox(pos, assign)
        widths = (maxs - mins)[counts > 0]          # per cluster, per coord
        entry = {
            "mean_cluster_width_per_coord": float(widths.mean()),
            "median_cluster_width_per_coord": float(np.median(widths)),
            "mean_cluster_size": float(counts[counts > 0].mean()),
            "equal_step": {},
            "equal_bits_render_psnr": {},
        }
        # bytes/splat at equal quantization step (position only + total w/ payload)
        for step in [0.2, 0.05, 0.01]:
            b_glob = float(bits_for_step(np.array([EXTENT]), step)[0]) * 3
            # local: per-cluster bits averaged weighted by cluster size
            b_loc_per = bits_for_step(widths, step).sum(axis=1)  # bits/splat in cluster
            w = counts[counts > 0] / counts.sum()
            b_loc = float((b_loc_per * w).sum())
            overhead_bits = ORIGIN_OVERHEAD_BYTES * 8 * (counts > 0).sum() / N
            assign_bits = np.log2(K)  # if cluster id stored explicitly per splat
            entry["equal_step"][str(step)] = {
                "global_pos_bytes": b_glob / 8,
                "local_pos_bytes_sorted_implicit": (b_loc + overhead_bits) / 8,
                "local_pos_bytes_explicit_assign": (b_loc + overhead_bits + assign_bits) / 8,
                "global_total_bytes_w_payload": b_glob / 8 + PAYLOAD_BYTES,
                "local_total_bytes_w_payload": (b_loc + overhead_bits) / 8 + PAYLOAD_BYTES,
            }
        # render PSNR at equal bits/coord (position quantization only)
        ref, trans = render(pos, sigma, color, opacity)
        entry["mean_transmittance"] = float(trans.mean())
        for bits in [6, 8, 10]:
            pg = quantize_global(pos, bits)
            pl = quantize_local(pos, assign, bits)
            entry["equal_bits_render_psnr"][str(bits)] = {
                "global_psnr": psnr(ref, render(pg, sigma, color, opacity)[0]),
                "local_psnr": psnr(ref, render(pl, sigma, color, opacity)[0]),
                "global_pos_rmse_units": float(np.sqrt(np.mean((pg - pos) ** 2))),
                "local_pos_rmse_units": float(np.sqrt(np.mean((pl - pos) ** 2))),
            }
        res[name] = entry
    return res


def exp2(rng):
    """Chain of L relative offsets, each quantized to step Delta.
    Endpoint error vs L: random offsets (expect sqrt(L)) and identical
    offsets (correlated quantization error, expect ~L). Then render PSNR
    with per-splat position noise sigma = sqrt(L)*Delta/sqrt(12)."""
    delta = 0.1
    Ls = [1, 2, 4, 8, 16, 32, 64, 128, 256]
    trials = 4000
    chain = {}
    for L in Ls:
        offs = rng.uniform(-2, 2, size=(trials, L, 3))
        q = np.round(offs / delta) * delta
        err_rand = np.sqrt(np.mean((q.sum(axis=1) - offs.sum(axis=1)) ** 2))
        off1 = rng.uniform(-2, 2, size=(trials, 1, 3))
        offs_id = np.repeat(off1, L, axis=1)
        q_id = np.round(offs_id / delta) * delta
        err_id = np.sqrt(np.mean((q_id.sum(axis=1) - offs_id.sum(axis=1)) ** 2))
        chain[str(L)] = {
            "endpoint_rmse_random_units": float(err_rand),
            "sqrtL_prediction": float(np.sqrt(L) * delta / np.sqrt(12)),
            "endpoint_rmse_identical_offsets_units": float(err_id),
        }
    # render degradation: splat pos perturbed by chain-depth noise
    pos, assign, sigma, color, opacity = make_scene(rng, True)
    ref, _ = render(pos, sigma, color, opacity)
    render_psnr = {}
    for L in Ls:
        sig = np.sqrt(L) * delta / np.sqrt(12)
        noisy = pos + rng.normal(0, sig, size=pos.shape)
        render_psnr[str(L)] = {
            "pos_noise_sigma_units": float(sig),
            "pos_noise_sigma_px": float(sig * PX_PER_UNIT),
            "psnr": psnr(ref, render(noisy, sigma, color, opacity)[0]),
        }
    return {"delta": delta, "chain": chain, "render": render_psnr}


def exp3(rng):
    """Hierarchical origins as LOD: coarse cluster origin (level 0, stored
    once per cluster) + residual refined progressively (2 bits/coord/level).
    Truncation after each level = LOD point. Compare flat global quantization
    at same cumulative bits/coord. Also quantify explicit-origin-per-node
    overhead if hierarchy nodes each stored an f32 origin+extent."""
    pos, assign, sigma, color, opacity = make_scene(rng, True)
    ref, _ = render(pos, sigma, color, opacity)
    overhead = ORIGIN_OVERHEAD_BYTES * K / N
    levels = []
    for l in range(1, 6):
        bits = 2 * l
        p_hier = quantize_local(pos, assign, bits)
        p_flat = quantize_global(pos, bits)
        levels.append({
            "level": l,
            "residual_bits_per_coord_cumulative": bits,
            "hier_pos_bytes_per_splat": 3 * bits / 8 + overhead,
            "hier_psnr": psnr(ref, render(p_hier, sigma, color, opacity)[0]),
            "flat_global_pos_bytes_per_splat": 3 * bits / 8,
            "flat_global_psnr": psnr(ref, render(p_flat, sigma, color, opacity)[0]),
        })
    # explicit origin per occupied grid cell (what NOT to do)
    explicit = {}
    for bits in [4, 6, 8, 10]:
        cell = np.clip(((pos + 100) / EXTENT * 2 ** bits).astype(np.int64), 0, 2 ** bits - 1)
        occupied = len(np.unique(cell[:, 0] * 2 ** (2 * bits) + cell[:, 1] * 2 ** bits + cell[:, 2]))
        explicit[str(bits)] = {
            "occupied_cells": int(occupied),
            "explicit_origin_overhead_bytes_per_splat": ORIGIN_OVERHEAD_BYTES * occupied / N,
        }
    return {"levels": levels, "explicit_origin_per_node": explicit,
            "note": "hierarchy buys truncation/LOD/locality; at equal cumulative "
                    "bits its reconstruction is just finer quantization. Origins "
                    "must be implicit (path/cell index) or shared per cluster; "
                    "explicit f32 origin per node swamps the residual savings."}


def exp1b_k_sweep(rng):
    """Bytes/splat at step=0.05 vs number of origins (grid partition of the
    actual splat positions), clustered and uniform scenes."""
    out = {}
    for name, clustered in [("clustered", True), ("uniform", False)]:
        pos, assign, sigma, color, opacity = make_scene(rng, clustered)
        rows = []
        for g in [1, 2, 4, 8, 16, 32]:  # grid g^3 cells = origins
            cell = np.clip(((pos + 100) / EXTENT * g).astype(int), 0, g - 1)
            cid = cell[:, 0] * g * g + cell[:, 1] * g + cell[:, 2]
            total_bits = 0.0; occupied = 0
            for c in np.unique(cid):
                m = cid == c
                occupied += 1
                widths = pos[m].max(axis=0) - pos[m].min(axis=0)
                total_bits += m.sum() * bits_for_step(widths, 0.05).sum()
            overhead_bits = ORIGIN_OVERHEAD_BYTES * 8 * occupied
            rows.append({
                "grid": g, "occupied_origins": int(occupied),
                "mean_splats_per_origin": float(N / occupied),
                "pos_bytes_per_splat_implicit_assign": float((total_bits + overhead_bits) / N / 8),
                "pos_bytes_per_splat_explicit_assign": float((total_bits + overhead_bits) / N / 8 + np.log2(max(occupied,1)) / 8),
            })
        out[name] = rows
    return out


def main():
    rng = np.random.default_rng(SEED)
    out = {"seed": SEED, "N": N, "K": K, "extent": EXTENT, "img": IMG,
           "payload_bytes_assumed": PAYLOAD_BYTES,
           "origin_overhead_bytes_per_cluster": ORIGIN_OVERHEAD_BYTES}
    out["exp1"] = exp1(rng)
    out["exp2"] = exp2(rng)
    out["exp3"] = exp3(rng)
    out["exp1b_k_sweep"] = exp1b_k_sweep(rng)
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
