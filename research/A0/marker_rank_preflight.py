"""MarkerRank with bounded conservative fixed-point header ordering.

A valid header is a positive ordering hint only. Every candidate still receives
full warp + full decoder verification; uncertain headers always fall back.
"""
import time
import cv2 as cv
import numpy as np
import unified_candidates as unified
from itertools import combinations
from header_hint import inspect_header


def decode_scene(im, budget=840, stats=None, preflight_budget=16):
    started = time.perf_counter()
    if stats is None:
        stats = {}
    stats.update(groups=0, candidates=0, preflight_calls=0, preflight_valid=0,
                 preflight_uncertain=0, preflight_errors=0, preflight_skipped=0,
                 preflight_seconds=0.0, warps=0, first=None,
                 first_seconds=None, warp_decode_seconds=0.0)
    if budget < 0 or preflight_budget < 0:
        raise ValueError("budget")
    if (not isinstance(im, np.ndarray) or im.dtype != np.uint8 or im.ndim != 3
            or im.shape[2] != 3 or not im.shape[0] or not im.shape[1]
            or im.shape[0] * im.shape[1] > 4000000):
        stats["total_seconds"] = time.perf_counter() - started
        return "INVALID", None
    if budget == 0:
        stats["total_seconds"] = time.perf_counter() - started
        return "SEARCH_INCOMPLETE", None

    gray = cv.cvtColor(im, cv.COLOR_RGB2GRAY)
    _, bw = cv.threshold(gray, 0, 255, cv.THRESH_BINARY_INV | cv.THRESH_OTSU)
    contours, hierarchy = cv.findContours(bw, cv.RETR_TREE, cv.CHAIN_APPROX_SIMPLE)
    pts = []
    if hierarchy is not None:
        for i, contour in enumerate(contours):
            child = hierarchy[0, i, 2]
            if child < 0 or hierarchy[0, child, 2] < 0:
                continue
            area = cv.contourArea(contour)
            child_area = cv.contourArea(contours[child])
            grand_area = cv.contourArea(contours[hierarchy[0, child, 2]])
            if area < 100 or not .3 < child_area / area < .8 or not .08 < grand_area / area < .4:
                continue
            polygon = cv.approxPolyDP(contour, .04 * cv.arcLength(contour, True), True)
            if len(polygon) == 4 and cv.isContourConvex(polygon):
                pts.append((area, polygon.reshape(4, 2).mean(0)))
    if len(pts) > 10:
        stats["total_seconds"] = time.perf_counter() - started
        return "SEARCH_INCOMPLETE", None
    if len(pts) < 4:
        stats["total_seconds"] = time.perf_counter() - started
        return "NOT_FOUND", None

    ranked = []
    for group in combinations(sorted(pts, key=lambda z: -z[0]), 4):
        centers = np.array([p for _, p in group], np.float32)
        mid = centers.mean(0)
        centers = centers[np.argsort(np.arctan2(centers[:, 1] - mid[1], centers[:, 0] - mid[0]))]
        if not cv.isContourConvex(centers):
            continue
        areas = [a for a, _ in group]
        edges = np.linalg.norm(centers - np.roll(centers, 1, axis=0), axis=1)
        if min(edges) < 1:
            continue
        geometry_score = np.log(max(areas) / min(areas)) + np.log(max(edges) / min(edges))
        ranked.append((geometry_score, centers))
    ranked.sort(key=lambda x: x[0])
    stats["groups"] = len(ranked)

    # Build the complete candidate list first. Only the first bounded prefix is
    # preflighted; every untested/uncertain candidate remains in full search.
    candidates = []
    for geometry_score, centers in ranked:
        for grid in (64, 96, 128, 192):
            n = grid + 8
            target = np.float32([[7.5, 7.5], [n - 7.5, 7.5],
                                 [n - 7.5, n - 7.5], [7.5, n - 7.5]]) * 8 - .5
            H = cv.getPerspectiveTransform(centers, target)
            candidates.append((geometry_score, grid, centers, H))
    stats["candidates"] = len(candidates)

    effective_preflight_budget = min(preflight_budget, max(1, budget * 4))
    stats["preflight_budget_effective"] = effective_preflight_budget
    preflight_started = time.perf_counter()
    ordered = []
    for index, (geometry_score, grid, centers, H) in enumerate(candidates):
        if index < effective_preflight_budget:
            stats["preflight_calls"] += 1
            try:
                hint = inspect_header(im, H, grid)
            except Exception:
                hint = {"status": "UNCERTAIN", "reason": "preflight-exception"}
                stats["preflight_errors"] += 1
        else:
            hint = {"status": "UNCERTAIN", "reason": "preflight-budget"}
            stats["preflight_skipped"] += 1
        if hint["status"] == "VALID":
            stats["preflight_valid"] += 1
            priority = 0
        else:
            stats["preflight_uncertain"] += 1
            priority = 1
        ordered.append((priority, index, geometry_score, grid, centers, H))
    stats["preflight_seconds"] = time.perf_counter() - preflight_started
    ordered.sort(key=lambda x: (x[0], x[1]))

    results = set()
    for _, original_index, geometry_score, grid, centers, H in ordered:
        if stats["warps"] >= budget:
            stats["total_seconds"] = time.perf_counter() - started
            return "SEARCH_INCOMPLETE", None
        n = grid + 8
        decode_started = time.perf_counter()
        rectified = cv.warpPerspective(im, H, (n * 8, n * 8),
                                       borderValue=(255, 255, 255))
        stats["warps"] += 1
        results.update(unified.candidates(rectified))
        stats["warp_decode_seconds"] += time.perf_counter() - decode_started
        if results and stats["first"] is None:
            stats["first"] = stats["warps"]
            stats["first_seconds"] = time.perf_counter() - started
        if len(results) > 1:
            stats["total_seconds"] = time.perf_counter() - started
            return "AMBIGUOUS", None
    stats["total_seconds"] = time.perf_counter() - started
    if not results:
        return "NOT_FOUND", None
    return "VERIFIED", results.pop()
