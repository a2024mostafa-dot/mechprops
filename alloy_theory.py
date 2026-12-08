import math

ELEMENTS = {
    "Fe": {"r": 1.26, "vec": 8, "E": 211},
    "Cr": {"r": 1.28, "vec": 6, "E": 279},
    "Ni": {"r": 1.24, "vec": 10, "E": 200},
    "Co": {"r": 1.25, "vec": 9, "E": 209},
    "Mn": {"r": 1.27, "vec": 7, "E": 198},
    "Al": {"r": 1.43, "vec": 3, "E": 70},
    "Cu": {"r": 1.28, "vec": 11, "E": 130},
    "Ti": {"r": 1.47, "vec": 4, "E": 116},
    "V":  {"r": 1.34, "vec": 5, "E": 128},
    "Nb": {"r": 1.43, "vec": 5, "E": 105},
    "Mo": {"r": 1.39, "vec": 6, "E": 329},
    "Ta": {"r": 1.43, "vec": 5, "E": 186},
    "W":  {"r": 1.39, "vec": 6, "E": 411},
    "Zr": {"r": 1.60, "vec": 4, "E": 68},
    "Hf": {"r": 1.58, "vec": 4, "E": 78}
}

def calculate_alloy(composition_pct):
    total_pct = sum(composition_pct.values())
    comp = {k: v / total_pct for k, v in composition_pct.items()}
    E_alloy = sum(frac * ELEMENTS[el]["E"] for el, frac in comp.items())
    vec_alloy = sum(frac * ELEMENTS[el]["vec"] for el, frac in comp.items())
    r_avg = sum(frac * ELEMENTS[el]["r"] for el, frac in comp.items())
    delta = math.sqrt(sum(frac * (1 - ELEMENTS[el]["r"] / r_avg)**2 for el, frac in comp.items()))

    if vec_alloy >= 8.0:
        phase = "FCC (Ductile)"
    elif vec_alloy <= 6.87:
        phase = "BCC (Strong)"
    else:
        phase = "Mixed (FCC + BCC)"

    sigma_0 = 100.0 
    sigma_y = sigma_0 + (1.2 * E_alloy * (delta**2) * 1000)

    return {
        "E_GPa": round(E_alloy, 1),
        "VEC": round(vec_alloy, 2),
        "Delta_pct": round(delta * 100, 2),
        "Phase": phase,
        "YS_MPa": round(sigma_y, 1)
    }
