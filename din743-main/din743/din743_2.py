import math as m
from dataclasses import dataclass

import din6885
from .din743_3 import *



@dataclass
class Notch:  # German: Kerbe
    diameter: float  # German: d
    """Component diameter at the notch cross-section (Bauteildurchmesser im Kerbquerschnitt)"""

    def sigma_axial(self, F_axial: float) -> float:  # German: sigma_zd
        return F_axial / (m.pi / 4 * self.diameter**2)

    def sigma_bending(self, M_bending: float) -> float:  # German: sigma_b
        return M_bending / (m.pi / 32 * self.diameter**3) * 1000

    def tau_torsion(self, M_torsion: float) -> float:  # German: tau_t
        return M_torsion / (m.pi / 16 * self.diameter**3) * 1000

    def __post_init__(self):
        self.msg_axial = str()  # German: msg_zd
        self.msg_bending = str()  # German: msg_b
        self.msg_torsion = str()  # German: msg_t
        if hasattr(self, "t"):
            self.D: float = self.diameter + 2 * self.t  # German: D


@dataclass
class _K_F_by_shaft_hub:
    """Table 1 (German: Tabelle 1)"""
    def K_Fsigma(self, **_):  # German: K_Fsigma
        return 1
    def K_Ftau(self, **_):  # German: K_Ftau
        return 1


@dataclass
class _K_F_by_formula:
    """Eq. 18 & 19 or 20 & 21 (German: Glg 18 & 19 bzw. 20 & 21)"""
    def _K_Fsigma(self, Rz, sigma_B_d_eff):
        return 1 - 0.22 * m.log(Rz, 10) * (m.log(sigma_B_d_eff / 20, 10) - 1)
    def _K_Ftau(self, Rz, sigma_B_d_eff):
        return 0.575 * self._K_Fsigma(Rz, sigma_B_d_eff) + 0.425

    def K_Fsigma(self, Rz, sigma_B_d_eff):
        if hasattr(self, "Rz_B"):
            return self._K_Fsigma(Rz, sigma_B_d_eff) / self._K_Fsigma(self.Rz_B, sigma_B_d_eff)
        return self._K_Fsigma(Rz, sigma_B_d_eff)
    def K_Ftau(self, Rz, sigma_B_d_eff):
        if hasattr(self, "Rz_B"):
            return self._K_Ftau(Rz, sigma_B_d_eff) / self._K_Ftau(self.Rz_B, sigma_B_d_eff)
        return self._K_Ftau(Rz, sigma_B_d_eff)



@dataclass
class _ExperimentalNotchEffectNumbers(Notch):  # German: _ExperimentelleKerbwirkungszahlen
    def beta_sigma_axial(self, **kwargs):  # German: beta_sigmazd
        beta_d_BK = self.beta_sigma_axial_d_BK(**kwargs)
        K_3_d = K_3(self.diameter, beta_d_BK)
        K_3_d_BK = K_3(self.d_BK, beta_d_BK)
        self.msg_axial += f"\tβ_σzd(d_BK) = {beta_d_BK}\n"
        self.msg_axial += f"\tK_3zd(d_BK) = {K_3_d_BK}\n"
        self.msg_axial += f"\tK_3zd(d) = {K_3_d}\n"
        return beta_d_BK * K_3_d_BK / K_3_d

    def beta_sigma_bending(self, **kwargs):  # German: beta_sigmab
        beta_d_BK = self.beta_sigma_bending_d_BK(**kwargs)
        K_3_d = K_3(self.diameter, beta_d_BK)
        K_3_d_BK = K_3(self.d_BK, beta_d_BK)
        self.msg_bending += f"\tβ_σb(d_BK) = {beta_d_BK}\n"
        self.msg_bending += f"\tK_3b(d_BK) = {K_3_d_BK}\n"
        self.msg_bending += f"\tK_3b(d) = {K_3_d}\n"
        return beta_d_BK * K_3_d_BK / K_3_d

    def beta_tau(self, **kwargs):  # German: beta_tau
        beta_d_BK = self.beta_tau_d_BK(**kwargs)
        K_3_d = K_3(self.diameter, beta_d_BK)
        K_3_d_BK = K_3(self.d_BK, beta_d_BK)
        self.msg_torsion += f"\tβ_τ(d_BK) = {beta_d_BK}\n"
        self.msg_torsion += f"\tK_3t(d_BK) = {K_3_d_BK}\n"
        self.msg_torsion += f"\tK_3t(d) = {K_3_d}\n"
        return beta_d_BK * K_3_d_BK / K_3_d


class Key(din6885.Passfeder, _ExperimentalNotchEffectNumbers, _K_F_by_shaft_hub):  # German: Passfeder
    """Table 1 (German: Tabelle 1)"""
    circumferential_notch = False  # German: umdrehungskerbe
    d_BK = 40

    def __init__(self, key: din6885.Passfeder, i: int):
        super().__init__(key.d_1, key.l, key.form, key.b, key.h, key.t_1)
        super(_ExperimentalNotchEffectNumbers, self).__init__(key.d_1)
        assert i in (1, 2)
        self.i = i

    def beta_sigma_axial_d_BK(self, sigma_B_d: float, **_):  # German: beta_sigmazd_d_BK
        return (3 * (sigma_B_d / 1000)**0.38) * (1.15 if self.i == 2 else 1)
    def beta_sigma_bending_d_BK(self, sigma_B_d: float, **_):  # German: beta_sigmab_d_BK
        return self.beta_sigma_axial_d_BK(sigma_B_d)
    def beta_tau_d_BK(self, sigma_B_d: float, **_):
        return (0.56 * 3 * (sigma_B_d / 1000)**0.38 + 0.1) * (1.15 if self.i == 2 else 1)


@dataclass
class InterferenceFit(_ExperimentalNotchEffectNumbers, _K_F_by_shaft_hub):  # German: Presssitz
    """Table 1 (German: Tabelle 1)"""
    circumferential_notch = True
    d_BK = 40

    def beta_sigma_axial_d_BK(self, sigma_B_d: float, **_):
        return 2.7 * (sigma_B_d / 1000)**0.43
    def beta_sigma_bending_d_BK(self, sigma_B_d: float, **_):
        return self.beta_sigma_axial_d_BK(sigma_B_d)
    def beta_tau_d_BK(self, sigma_B_d: float, **_):
        return 0.65 * self.beta_sigma_bending_d_BK(sigma_B_d)
    

@dataclass
class SharpNotch(_ExperimentalNotchEffectNumbers, _K_F_by_formula):  # German: Spitzkerbe
    """Section 4.2.3 (German: Abschnitt 4.2.3)"""
    circumferential_notch = True
    r = 0.1
    d_BK = 15
    Rz_B = 20

    t: float

    def __post_init__(self):
        super().__post_init__()
        assert 0.05 <= self.t / self.diameter <= 0.2

    def beta_sigma_axial_d_BK(self, sigma_B_d: float, **_):
        return 0.109 * sigma_B_d / 100 + 1.074
    def beta_sigma_bending_d_BK(self, sigma_B_d: float, **_):
        return 0.0923 * sigma_B_d / 100 + 0.985
    def beta_tau_d_BK(self, sigma_B_d: float, **_):
        return 0.8 * self.beta_sigma_bending_d_BK(sigma_B_d)
    

@dataclass
class CircumferentialRectangularGroove(_ExperimentalNotchEffectNumbers, _K_F_by_formula):  # German: UmlaufendeRechtecknut
    """Section 4.2.4 (German: Abschnitt 4.2.4)"""
    circumferential_notch = True
    d_BK = 30
    Rz_B = 20

    t: float
    r: float
    m: float

    def rho_s(self, sigma_S_d):
        return m.pow(10, -(0.514 + 0.00152 - sigma_S_d))

    def beta_s_sigma_axial_d_BK(self, sigma_S_d: float):
        r_f = self.r + 2.9 * self.rho_s(sigma_S_d)
        return min(0.9 * (1.27 + 1.17 * m.sqrt(self.t / r_f)), 4)
    def beta_s_sigma_bending_d_BK(self, sigma_S_d: float):
        r_f = self.r + 2.9 * self.rho_s(sigma_S_d)
        return min(0.9 * (1.14 + 1.08 * m.sqrt(self.t / r_f)), 4)
    def beta_s_tau_d_BK(self, sigma_S_d: float):
        r_f = self.r + self.rho_s(sigma_S_d)
        return min(1.48 + 0.45 * m.sqrt(self.t / r_f), 2.5)

    def beta_sigma_axial_d_BK(self, sigma_S_d: float, **_):
        if self.m / self.t >= 1.4:
            beta = self.beta_s_sigma_axial_d_BK(sigma_S_d)
        else:
            beta = self.beta_s_sigma_axial_d_BK(sigma_S_d) * 1.08 * m.pow(self.m / self.t, -0.2)
        return min(beta, 4)
    def beta_sigma_bending_d_BK(self, sigma_S_d: float, **_):
        if self.m / self.t >= 1.4:
            beta = self.beta_s_sigma_bending_d_BK(sigma_S_d)
        else:
            beta = self.beta_s_sigma_bending_d_BK(sigma_S_d) * 1.08 * m.pow(self.m / self.t, -0.2)
        return min(beta, 4)
    def beta_tau_d_BK(self, sigma_S_d: float, **_):
        if self.m / self.t >= 1.4:
            beta = self.beta_s_tau_d_BK(sigma_S_d)
        else:
            beta = self.beta_s_tau_d_BK(sigma_S_d) * 1.08 * m.pow(self.m / self.t, -0.2)
        return min(beta, 2.5)



@dataclass
class _KnownShapeFactor(Notch, _K_F_by_formula):  # German: _BekannteFormzahl
    """4.3.1"""
    def beta_sigma_axial(self, **kwargs):
        alpha = self.alpha_sigma_axial  # German: alpha_sigmazd
        self.msg_axial += f"\tα_σzd = {alpha}\n"
        n = min(self.n_axial(**kwargs), alpha)
        self.msg_axial += f"\tn_zd = {n}\n"
        return alpha / n

    def beta_sigma_bending(self, **kwargs):
        alpha = self.alpha_sigma_bending  # German: alpha_sigmab
        self.msg_bending += f"\tα_σb = {alpha}\n"
        n = min(self.n_bending(**kwargs), alpha)
        self.msg_bending += f"\tn_b = {n}\n"
        return alpha / n

    def beta_tau(self, **kwargs):
        alpha = self.alpha_tau
        self.msg_torsion += f"\tα_τ = {alpha}\n"
        n = min(self.n_torsion(**kwargs), alpha)
        self.msg_torsion += f"\tn_t = {n}\n"
        return alpha / n

    def n_axial(self, sigma_S_d, hard_surface_layer, **_):  # German: n_zd
        G_s = self.G_s_axial  # German: G_s_zd
        self.msg_axial += f"\tG'_zd = {G_s}\n"
        if hard_surface_layer:
            return 1 + m.sqrt(G_s) * 10 ** -0.7
        else:
            return 1 + m.sqrt(G_s) * 10 ** -(0.33 + sigma_S_d / 712)

    def n_bending(self, sigma_S_d, hard_surface_layer, **_):  # German: n_b
        G_s = self.G_s_bending  # German: G_s_b
        self.msg_bending += f"\tG'_b = {G_s}\n"
        if hard_surface_layer:
            return 1 + m.sqrt(G_s) * 10 ** -0.7
        else:
            return 1 + m.sqrt(G_s) * 10 ** -(0.33 + sigma_S_d / 712)

    def n_torsion(self, sigma_S_d, hard_surface_layer, **_):  # German: n_t
        G_s = self.G_s_torsion  # German: G_s_t
        self.msg_torsion += f"\tG'_t = {G_s}\n"
        if hard_surface_layer:
            return 1 + m.sqrt(G_s) * 10 ** -0.7
        else:
            return 1 + m.sqrt(G_s) * 10 ** -(0.33 + sigma_S_d / 712)


@dataclass
class _ShoulderAndRoundGroove(_KnownShapeFactor):  # German: _AbsatzUndRundnut
    circumferential_notch = True

    def __post_init__(self):
        super().__post_init__()
        if self.diameter / self.D > 0.67 and self.r > 0:
            self.phi = 1 / (4 * m.sqrt(self.t / self.r) + 2)
        else:
            self.phi = 0.

        self.msg_axial += f"\tϕ = {self.phi}\n"
        self.msg_bending += f"\tϕ = {self.phi}\n"
        self.msg_torsion += f"\tϕ = {self.phi}\n"

        self.alpha_sigma_axial = self._alpha(self.A_axial, self.B_axial, self.C_axial, self.z_axial)  # German: alpha_sigmazd
        self.alpha_sigma_bending = self._alpha(self.A_bending, self.B_bending, self.C_bending, self.z_bending)  # German: alpha_sigmab
        self.alpha_tau = self._alpha(self.A_torsion, self.B_torsion, self.C_torsion, self.z_torsion)

    def _alpha(self, A, B, C, z):
        alpha = 1 + 1 / m.sqrt(A * self.r / self.t + 2 * B * self.r / self.diameter * (1 + 2 * self.r / self.diameter)**2 + C * (self.r / self.t)**z * self.diameter / self.D)
        assert self.r / self.t >= 0.03
        assert self.diameter / self.D <= 0.98
        assert alpha <= 6
        return alpha
    

@dataclass
class RoundGroove(_ShoulderAndRoundGroove):  # German: Rundnut
    """Table 2 & 3 (German: Tabelle 2 & 3)"""

    A_axial = 0.22
    A_bending = 0.2
    A_torsion = 0.7
    B_axial = 1.37
    B_bending = 2.75
    B_torsion = 10.3
    C_axial = 0
    C_bending = 0
    C_torsion = 0
    z_axial = 0
    z_bending = 0
    z_torsion = 0

    r: float
    t: float

    @property
    def G_s_axial(self):
        return 2 * (1 + self.phi) / self.r
    @property
    def G_s_bending(self):
        return 2 * (1 + self.phi) / self.r
    @property
    def G_s_torsion(self):
        return 1 / self.r

@dataclass
class Shoulder(_ShoulderAndRoundGroove):  # German: Absatz
    """Table 2 & 3 (German: Tabelle 2 & 3)"""

    A_axial = 0.62
    A_bending = 0.62
    A_torsion = 3.4
    B_axial = 3.5
    B_bending = 5.8
    B_torsion = 19
    C_axial = 0
    C_bending = 0.2
    C_torsion = 1
    z_axial = 0
    z_bending = 3
    z_torsion = 2

    r: float
    t: float

    @property
    def G_s_axial(self):
        return 2.3 * (1 + self.phi) / self.r
    @property
    def G_s_bending(self):
        return 2.3 * (1 + self.phi) / self.r
    @property
    def G_s_torsion(self):
        return 1.15 / self.r

@dataclass
class ReliefGroove(Shoulder):  # German: Freistrich
    """Section 5.2.2 (German: Abschnitt 5.2.2)"""
    pass


@dataclass
class CrossBore(_KnownShapeFactor):  # German: Querbohrung
    """Section 5.2.3 (German: Abschnitt 5.2.3)"""
    circumferential_notch = False

    r: float

    def __post_init__(self):
        super().__post_init__()

        self.G_s_axial = 2.3 / self.r
        self.G_s_bending = 2.3 / self.r + 2 / self.diameter
        self.G_s_torsion = 1.15 / self.r + 2 / self.diameter

        self.alpha_sigma_axial = 3 - (2 * self.r / self.diameter)
        self.alpha_sigma_bending = 3 + 1.4 * (2 * self.r / self.diameter) - 2.8 * m.sqrt(2 * self.r / self.diameter)
        self.alpha_tau = 2.023 - 1.125 * m.sqrt(2 * self.r / self.diameter)

    def sigma_axial(self, F_axial):
        return F_axial / (m.pi * self.diameter**2 / 4 - 2 * self.r * self.diameter)
    def sigma_bending(self, M_bending):
        return M_bending / (m.pi * self.diameter**3 / 32 - self.r * self.diameter**2 / 3) * 1000
    def tau_torsion(self, M_torsion):
        return M_torsion / (m.pi * self.diameter**3 / 16 - self.r * self.diameter**2 / 3) * 1000



def K_1(material_type: Werkstoff.Art, d_eff, tensile_strength: bool):  # German: K_1
    """
    Eq. 10-14 (German: Glg 10-14)
    tensile_strength: True for sigma_B, False for sigma_S
    """
    yield_strength = not tensile_strength  # German: streckgrenze
    if material_type == Werkstoff.Art.Nitrierstahl or tensile_strength and material_type == Werkstoff.Art.Baustahl:
        if d_eff <= 100:
            return 1.
        elif d_eff < 300:
            return 1 - 0.23 * m.log(d_eff / 100, 10)
        elif d_eff <= 500:
            return 0.89
    elif yield_strength and material_type == Werkstoff.Art.Baustahl:
        if d_eff <= 32:
            return 1.
        elif d_eff < 300:
            d_B = 16
            return 1 - 0.26 * m.log(d_eff / 2 / d_B, 10)
        elif d_eff <= 500:
            return 0.75
    elif material_type == Werkstoff.Art.CrNiMoEinsatzstahl or tensile_strength and Werkstoff.Art.vergüteterStahl:
        d_B = 16
        if d_eff <= 16:
            return 1.
        elif d_eff < 300:
            return 1 - 0.26 * m.log(d_eff / d_B, 10)
        elif d_eff <= 500:
            return 0.67
    elif material_type == Werkstoff.Art.andererEinsatzstahl:
        if d_eff <= 16:
            return 1.
        elif d_eff < 150:
            d_B = 16
            return 1 - 0.41 * m.log(d_eff / d_B, 10)
        elif d_eff <= 500:
            return 0.6
    elif material_type == Werkstoff.Art.vergüteterStahl:
        d_B = 16
        if d_eff <= 16:
            return 1.
        elif d_eff < 300:
            return 1 - 0.34 * m.log(d_eff / d_B, 10)
        elif d_eff <= 500:
            return 0.57

    raise NotImplementedError


def K_2_axial(d):  # German: K_2_zd
    """Eq. 15 (German: Glg 15)"""
    return 1

def K_2_bending(d):  # German: K_2_b
    """Eq. 16 (German: Glg 16)"""
    if 7.5 <= d < 150:
        return 1 - 0.2 * m.log(d / 7.5, 10) / m.log(20, 10)
    elif d >= 150:
        return 0.8
    raise NotImplementedError

def K_2_torsion(d):  # German: K_2_t
    """Eq. 16 (German: Glg 16)"""
    return K_2_bending(d)


def K_3(d, alpha):  # German: K_3
    if 7.5 <= d < 150:
        return 1 - 0.2 * m.log(alpha, 10) * m.log(d / 7.5, 10) / m.log(20, 10)
    elif d >= 150:
        return 1 - 0.2 * m.log(alpha)
    raise NotImplementedError