import numpy as np

try:
    _trapz = np.trapezoid
except AttributeError:
    _trapz = np.trapz

def load_csv(path):
    data = np.genfromtxt(path, delimiter=",", skip_header=1)
    data = data[~np.isnan(data).any(axis=1)]
    return data[:, 0], data[:, 1]

class TensileTest:
    def __init__(self, force_N, disp_mm, L0_mm, A0_mm2):
        self.F = np.asarray(force_N, float)
        self.d = np.asarray(disp_mm, float)
        self.L0 = float(L0_mm)
        self.A0 = float(A0_mm2)
        self.stress = self.F / self.A0
        self.strain = self.d / self.L0

    def youngs_modulus(self, lo=5e-4, hi=2.5e-3):
        m = (self.strain >= lo) & (self.strain <= hi)
        if m.sum() < 2:
            m = self.strain <= 2e-3
        E, b = np.polyfit(self.strain[m], self.stress[m], 1)
        return float(E), float(b)

    def offset_yield(self, offset=0.002):
        E, _ = self.youngs_modulus()
        line = E * (self.strain - offset)
        diff = self.stress - line
        idx = np.where((diff[:-1] >= 0) & (diff[1:] < 0))[0]
        if idx.size == 0:
            return None
        i = idx[0]
        s0, s1 = diff[i], diff[i + 1]
        t = s0 / (s0 - s1)
        return float(self.stress[i] + t * (self.stress[i + 1] - self.stress[i]))

    def uts(self):
        return float(np.max(self.stress))

    def elongation(self):
        return float(np.max(self.strain) * 100.0)

    def toughness(self):
        return float(_trapz(self.stress, self.strain)) / 1e6

    def resilience(self):
        sy = self.offset_yield()
        if sy is None:
            return None
        i = int(np.argmax(self.stress >= sy))
        return float(_trapz(self.stress[: i + 1], self.strain[: i + 1])) / 1e6

    def report(self):
        E, _ = self.youngs_modulus()
        sy = self.offset_yield()
        uts = self.uts()
        el = self.elongation()
        rz = self.resilience()
        lines = [
            f"L0        : {self.L0:.3f} mm",
            f"A0        : {self.A0:.3f} mm^2",
            f"E         : {E:,.0f} MPa ({E/1000:.2f} GPa)",
            f"Yield Rp  : {sy:,.1f} MPa" if sy else "Yield Rp  : n/a",
            f"UTS       : {uts:,.1f} MPa",
            f"Elong     : {el:.2f} %",
            f"Toughness : {self.toughness():.4f} MJ/m^3",
            f"Resilience: {rz:.4f} MJ/m^3" if rz else "Resilience: n/a",
        ]
        return "\n".join(lines)

def demo():
    strain = np.linspace(0, 0.22, 2000)
    E = 210000.0
    elastic = E * strain
    plastic = 350 + 300 * (1 - np.exp(-strain * 25))
    stress = np.minimum(elastic, plastic + 250)
    stress = np.clip(stress, None, 520)
    return stress * 100.0, strain * 50.0
