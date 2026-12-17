#!/usr/bin/env python3
"""
verify_f1.py  (Member 5)

Independent check of Member 3's validation numbers. Run from the project root after Pipelines A, B and
B_mult22 have written their *_classified.laz files and with 00_raw/input_cropped_by_member2.laz present
(the cropped file of Member 2, which still has the provider classes; SHA-256 cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44).

For every pipeline it prints precision, recall, F1 and roof leakage against the provider ground class (2), and
the share of every provider class that the noise filter removed. Recall uses ALL provider ground points
as denominator, so points removed by the noise filter count as missed (same definition as Member 3).
Needs: laspy (pip install "laspy[lazrs]") and numpy.
"""
import laspy
import numpy as np

def keys_and_classes(path):
    las = laspy.read(path)
    x = np.rint(np.asarray(las.x) * 100).astype(np.int64)
    y = np.rint(np.asarray(las.y) * 100).astype(np.int64)
    z = np.rint(np.asarray(las.z) * 100).astype(np.int64)
    classes = np.asarray(las.classification).astype(np.int64)
    return list(zip(x.tolist(), y.tolist(), z.tolist())), classes

input_keys, provider_class = keys_and_classes("00_raw/input_cropped_by_member2.laz")
provider_lookup = {}
for key, cls in zip(input_keys, provider_class):
    provider_lookup[key] = cls          # duplicates of an identical XYZ are very rare; last one wins
n_input = len(input_keys)
provider_ground_total = int((provider_class == 2).sum())
print("input points:", n_input, "provider ground points:", provider_ground_total)

def evaluate(label, classified_path):
    out_keys, out_class = keys_and_classes(classified_path)
    kept = set(out_keys)
    prov = np.array([provider_lookup.get(k, 0) for k in out_keys])
    predicted_ground = out_class == 2
    provider_ground = prov == 2
    tp = int((predicted_ground & provider_ground).sum())
    fp = int((predicted_ground & ~provider_ground).sum())
    precision = tp / (tp + fp)
    recall = tp / provider_ground_total          # removed points count as missed (same as Member 3)
    f1 = 2 * precision * recall / (precision + recall)
    leak = 100.0 * int(((prov == 6) & predicted_ground).sum()) / int(predicted_ground.sum())
    removed_classes = {}
    for key, cls in zip(input_keys, provider_class):
        if key not in kept:
            removed_classes[int(cls)] = removed_classes.get(int(cls), 0) + 1
    print(f"{label}: output {len(out_keys)}, ground {int(predicted_ground.sum())}, "
          f"precision {precision:.4f}, recall {recall:.4f}, F1 {f1:.4f}, roof leak {leak:.3f}%")
    if removed_classes:
        shares = {c: "%.1f%% of class (%d)" % (100.0 * n / int((provider_class == c).sum()), n)
                  for c, n in sorted(removed_classes.items())}
        print("   removed by noise filter, by provider class:", shares)

evaluate("A", "03_processed/pipeline_A_classified.laz")
evaluate("B (multiplier 3.0)", "03_processed/pipeline_B_classified.laz")
evaluate("B (multiplier 2.2)", "03_processed/pipeline_B_mult22_classified.laz")
