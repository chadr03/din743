import math as m
from typing import Literal




def _safe_division(a: float, b: float):  # German: _sichere_division
    if b == 0:
        if a == 0:
            return 0
        return a * float("inf")
    return a / b



def tensile_strength_effective(K_1B_d_eff: float, sigma_B_d_B: float):  # German: sigma_B_d_eff
    """743-2 Section 7"""
    return K_1B_d_eff * sigma_B_d_B

def tensile_strength(K_1B_d_eff: float, sigma_B_d_B: float):  # German: sigma_B_d
    return K_1B_d_eff * sigma_B_d_B

def yield_strength(K_1S_d_eff: float, sigma_S_d_B: float):  # German: sigma_S_d
    """Section 5.2."""
    return K_1S_d_eff * sigma_S_d_B


def K_sigma_axial(beta_sigma_axial: float, K_2_axial_d: float, K_Fsigma: float, K_V: float):  # German: K_sigmazd
    """Eq. 8"""
    return (beta_sigma_axial / K_2_axial_d + 1 / K_Fsigma - 1) / K_V

def K_sigma_bending(beta_sigma_bending: float, K_2_bending_d: float, K_Fsigma: float, K_V: float):  # German: K_sigmab
    """Eq. 8"""
    return K_sigma_axial(beta_sigma_bending, K_2_bending_d, K_Fsigma, K_V)

def K_tau(beta_tau: float, K_2t_d: float, K_Ftau: float, K_V: float):  # German: K_tau
    """Eq. 9"""
    return K_sigma_axial(beta_tau, K_2t_d, K_Ftau, K_V)


def sigma_axial_WK(sigma_axialW_d_B: float, K_1B_d_eff: float, K_sigma_axial: float):  # German: sigma_zdWK
    """Eq. 5"""
    return sigma_axialW_d_B * K_1B_d_eff / K_sigma_axial

def sigma_bending_WK(sigma_bendingW_d_B: float, K_1B_d_eff: float, K_sigma_bending: float):  # German: sigma_bWK
    """Eq. 6"""
    return sigma_axial_WK(sigma_bendingW_d_B, K_1B_d_eff, K_sigma_bending)

def tau_torsion_WK(tau_torsionW_d_B: float, K_1B_d_eff: float, K_tau: float):  # German: tau_tWK
    """Eq. 7"""
    return sigma_axial_WK(tau_torsionW_d_B, K_1B_d_eff, K_tau)


def sigma_axial_bFK(K_1S_d_eff: float, K_2F_axial: float, gamma_F_axial: float, sigma_S_d_B: float):  # German: sigma_zd_bFK
    """Eq. 31"""
    return K_1S_d_eff * K_2F_axial * gamma_F_axial * sigma_S_d_B

def tau_torsion_FK(K_1S_d_eff: float, K_2F_torsion: float, gamma_F_torsion: float, sigma_S_d_B: float):  # German: tau_tFK
    """Eq. 32"""
    return sigma_axial_bFK(K_1S_d_eff, K_2F_torsion, gamma_F_torsion, sigma_S_d_B) / m.sqrt(3)


def _ADK(case: Literal[1, 2], mv: float, a: float, FK: float, WK: float, psi: float, _print):  # German: _ADK
    if case == 1:
        l = mv
        r = (FK - WK) / (1 - psi)
        if l <= r:
            res = WK - psi * mv        # Eq. 10 - 12
        else:
            res = FK - mv              # Eq. 13 & 14
    else:
        l = _safe_division(mv, a)
        r = (FK - WK) / (WK - FK * psi)
        if l <= r:
            res = WK / (1 + psi * l)   # Eq. 15 - 17
        else:
            res = FK / (1 + l)         # Eq. 18 & 19

    _print("Case ", case, ", ", l, " <= " if l <= r else " > ", r, sep="")
    return res

def ADK(case: Literal[1, 2],
        sigma_axial_m: float, sigma_bending_m: float, tau_torsion_m: float,
        sigma_axial_a: float, sigma_bending_a: float, tau_torsion_a: float,
        sigma_axial_FK: float, sigma_bending_FK: float, tau_torsion_FK: float,
        sigma_axial_WK: float, sigma_bending_WK: float, tau_torsion_WK: float,
        psi_axial_sigmaK: float, psi_bending_sigmaK: float, psi_tauK: float,
        _print):  # German: ADK
    """Eq. 10 - 19, 23 & 24
    Returns sigma_mv, tau_mv, sigma_axial_ADK, sigma_bending_ADK, tau_torsion_ADK
    """

    if sigma_axial_m + sigma_bending_m < 0:
        H = m.pow(sigma_bending_m + sigma_axial_m, 3) / abs(sigma_bending_m + sigma_axial_m) + 3 * tau_torsion_m**2
        sigma_mv = H / abs(H) * m.sqrt(abs(H))
    else:
        sigma_mv = m.sqrt((sigma_axial_m + sigma_bending_m)**2 + 3 * tau_torsion_m**2)    # Eq. 23

    if sigma_mv < 0:
        tau_mv = 0.
    else:
        tau_mv = sigma_mv / m.sqrt(3)   # Eq. 24
    
    return (sigma_mv, tau_mv,
            _ADK(case, sigma_mv, sigma_axial_a, sigma_axial_FK, sigma_axial_WK, psi_axial_sigmaK, _print),
            _ADK(case, sigma_mv, sigma_bending_a, sigma_bending_FK, sigma_bending_WK, psi_bending_sigmaK, _print),
            _ADK(case, tau_mv, tau_torsion_a, tau_torsion_FK, tau_torsion_WK, psi_tauK, _print))


def psi_axial_sigmaK(sigma_axial_WK, K_1B_d_eff, sigma_B_d_B):  # German: psi_zdsigmaK
    """Eq. 20"""
    return sigma_axial_WK / (2 * K_1B_d_eff * sigma_B_d_B - sigma_axial_WK)

def psi_bending_sigmaK(sigma_bending_WK, K_1B_d_eff, sigma_B_d_B):  # German: psi_bsigmaK
    """Eq. 21"""
    return psi_axial_sigmaK(sigma_bending_WK, K_1B_d_eff, sigma_B_d_B)

def psi_tauK(tau_torsion_WK, K_1B_d_eff, sigma_B_d_B):  # German: psi_tauK
    """Eq. 22"""
    return psi_axial_sigmaK(tau_torsion_WK, K_1B_d_eff, sigma_B_d_B)


def gamma_F_axial(alpha: float, circumferential_notch: bool, hard_surface_layer: bool):  # German: gamma_Fzd
    """Table 2"""
    if not circumferential_notch or hard_surface_layer:
        return 1.
    else:
        if alpha < 1.5:
            return 1.
        elif alpha < 2:
            return 1.05
        elif alpha < 3:
            return 1.1
        else:
            return 1.15

def gamma_F_bending(alpha: float, circumferential_notch: bool, hard_surface_layer: bool):  # German: gamma_Fb
    """Table 2"""
    return gamma_F_axial(alpha, circumferential_notch, hard_surface_layer)

def gamma_F_torsion():  # German: gamma_Ft
    """Table 2"""
    return 1.


def K_2F_axial():  # German: K_2Fzd
    """Table 3"""
    return 1.

def K_2F_bending(hard_surface_layer: bool, hollow_shaft: bool):  # German: K_2Fb
    """Table 3"""
    if hard_surface_layer:
        return 1.
    elif hollow_shaft:
        return 1.1
    else:
        return 1.2

def K_2F_torsion(hard_surface_layer: bool, hollow_shaft: bool):  # German: K_2Ft
    """Table 3"""
    if hard_surface_layer:
        return 1.
    elif hollow_shaft:
        return 1.
    else:
        return 1.2


def safety_factor_fatigue(sigma_axial_a: float, sigma_bending_a: float, tau_torsion_a: float, sigma_axial_ADK: float, sigma_bending_ADK: float, tau_torsion_ADK: float):  # German: S_Dauer
    sqrt = m.sqrt((_safe_division(sigma_axial_a, sigma_axial_ADK) + _safe_division(sigma_bending_a, sigma_bending_ADK))**2 + _safe_division(tau_torsion_a, tau_torsion_ADK)**2)
    return _safe_division(1, sqrt)

def safety_factor_deformation(sigma_axial_max: float, sigma_bending_max: float, tau_torsion_max: float, sigma_axial_FK: float, sigma_bending_FK: float, tau_torsion_FK: float):  # German: S_Verform
    return safety_factor_fatigue(sigma_axial_max, sigma_bending_max, tau_torsion_max, sigma_axial_FK, sigma_bending_FK, tau_torsion_FK)


