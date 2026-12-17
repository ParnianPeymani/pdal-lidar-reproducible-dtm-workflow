import json, sys

with open(sys.argv[1]) as f:
    s = json.load(f)["summary"]

N = s["num_points"]
b = s["bounds"]
area = (b["maxx"] - b["minx"]) * (b["maxy"] - b["miny"])
density = N / area

print("Points:", N)
print("Area (bbox):", round(area), "m2")
print("Density:", round(density, 2), "pts/m2")
print("Spacing:", round((1 / density) ** 0.5, 3), "m")