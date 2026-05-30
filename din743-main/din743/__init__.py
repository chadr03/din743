"""Implementation of DIN 743 - Calculation of load capacity of shafts and axles.

see https://github.com/hanslhansl/din743.
Translated to English variable and method names. Original German names are provided in comments for cross-reference.
"""

from typing import Literal, Optional

from .din743_1 import *
from .din743_2 import *
from .din743_3 import *

# enable colored console output on windows
import colorama
colorama.just_fix_windows_console()


class ShaftCalculator:
    """Combines all 3 parts of DIN 743 in one class (German: Calculator)"""

    @staticmethod
    def _check_safety(val, min_or_interv, name, full_name, _print):
        is_safe = True
        if val == float("inf"):
            _print("\033[33m", full_name, " not calculated\033[0m", sep="")
        else:
            if isinstance(min_or_interv, tuple):
                res = min_or_interv[0] <= val <= min_or_interv[1]
                if res:
                    _print("\033[32m", name, " = ", val, " in ", min_or_interv, "\033[0m", sep="")
                else:
                    _print("\033[31m", name, " = ", val, " not in ", min_or_interv, ", ", full_name, " is not fulfilled\033[0m", sep="")
                    is_safe = False
            else:
                res = min_or_interv <= val
                if res:
                    _print("\033[32m", name, " = ", val, " >= ", min_or_interv, "\033[0m", sep="")
                else:
                    _print("\033[31m", name, " = ", val, " < ", min_or_interv, ", ", full_name, " is not fulfilled\033[0m", sep="")
                    is_safe = False
        return is_safe

    def __init__(self,
                case: Literal[1, 2],  # German: fall
                material: Material,  # German: werkstoff
                notch: Notch,  # German: kerbe
                d_eff: float,
                F_axial_m: float, F_axial_a: float, F_axial_max: float,  # German: F_zdm, F_zda, F_zdmax
                M_bending_m: float, M_bending_a: float, M_bending_max: float,  # German: M_bm, M_ba, M_bmax
                M_torsion_m: float, M_torsion_a: float, M_torsion_max: float,  # German: M_tm, M_ta, M_tmax
                Rz: float,
                K_V: float,
                hard_surface_layer: bool,  # German: harte_randschicht
                hollow_shaft: bool = False,  # German: hohlwelle

                K_1B_d_eff: Optional[float] = None,
                K_1S_d_eff: Optional[float] = None,
                K_2_axial_d: Optional[float] = None,
                K_2_bending_d: Optional[float] = None,
                K_2_torsion_d: Optional[float] = None,
                K_Fsigma: Optional[float] = None,
                K_Ftau: Optional[float] = None,
                beta_sigma_axial: Optional[float] = None,
                beta_sigma_bending: Optional[float] = None,
                beta_tau: Optional[float] = None,
                K_sigma_axial: Optional[float] = None,
                K_sigma_bending: Optional[float] = None,
                K_tau: Optional[float] = None,
                K_2F_axial: Optional[float] = None,
                K_2F_bending: Optional[float] = None,
                K_2F_torsion: Optional[float] = None,
                S_min: float | tuple[float, float] = 1.2,

                _print=print,
                _assert=False,
                print_all=False):
        """
        In the compression region, sigma_axial_m and sigma_bending_m are negative.
        - d_eff: diameter relevant for heat treatment
        """
        assert(case in (1, 2))

        self.case = case
        self.material = material
        self.notch = notch
        self.d_eff = d_eff
        self.F_axial_m = F_axial_m
        self.F_axial_a = F_axial_a
        self.F_axial_max = F_axial_max
        self.M_bending_m = M_bending_m
        self.M_bending_a = M_bending_a
        self.M_bending_max = M_bending_max
        self.M_torsion_m = M_torsion_m
        self.M_torsion_a = M_torsion_a
        self.M_torsion_max = M_torsion_max
        self.Rz = Rz
        self.K_V = K_V
        self.hard_surface_layer = hard_surface_layer
        self.hollow_shaft = hollow_shaft

        self.K_1B_d_eff = K_1B_d_eff
        self.K_1S_d_eff = K_1S_d_eff
        self.K_2_axial_d = K_2_axial_d
        self.K_2_bending_d = K_2_bending_d
        self.K_2_torsion_d = K_2_torsion_d
        self.K_Fsigma = K_Fsigma
        self.K_Ftau = K_Ftau
        self.beta_sigma_axial = beta_sigma_axial
        self.beta_sigma_bending = beta_sigma_bending
        self.beta_tau = beta_tau
        self.K_sigma_axial = K_sigma_axial
        self.K_sigma_bending = K_sigma_bending
        self.K_tau = K_tau
        self.K_2F_axial = K_2F_axial
        self.K_2F_bending = K_2F_bending
        self.K_2F_torsion = K_2F_torsion

        [_print(key, "=", value) for key, value in vars(self).items() if value is not None]

        self.sigma_axial_m = self.notch.sigma_axial(self.F_axial_m)
        self.sigma_axial_a = self.notch.sigma_axial(self.F_axial_a)
        self.sigma_axial_max = self.notch.sigma_axial(self.F_axial_max)
        _print("sigma_axial_m =", self.sigma_axial_m)
        _print("sigma_axial_a =", self.sigma_axial_a)
        _print("sigma_axial_max =", self.sigma_axial_max)

        self.sigma_bending_m = self.notch.sigma_bending(self.M_bending_m)
        self.sigma_bending_a = self.notch.sigma_bending(self.M_bending_a)
        self.sigma_bending_max = self.notch.sigma_bending(self.M_bending_max)
        _print("sigma_bending_m =", self.sigma_bending_m)
        _print("sigma_bending_a =", self.sigma_bending_a)
        _print("sigma_bending_max =", self.sigma_bending_max)

        self.tau_torsion_m = self.notch.tau_torsion(self.M_torsion_m)
        self.tau_torsion_a = self.notch.tau_torsion(self.M_torsion_a)
        self.tau_torsion_max = self.notch.tau_torsion(self.M_torsion_max)
        _print("tau_torsion_m =", self.tau_torsion_m)
        _print("tau_torsion_a =", self.tau_torsion_a)
        _print("tau_torsion_max =", self.tau_torsion_max)

        self.sigma_B_d_B = self.material.sigma_B_d_B
        self.sigma_S_d_B = self.material.sigma_S_d_B
        _print("sigma_B_d_B =", self.sigma_B_d_B)
        _print("sigma_S_d_B =", self.sigma_S_d_B)

        axial_a = self.sigma_axial_a != 0 or print_all
        bending_a = self.sigma_bending_a != 0 or print_all
        torsion_a = self.tau_torsion_a != 0 or print_all
        axial_max = self.sigma_axial_max != 0 or print_all
        bending_max = self.sigma_bending_max != 0 or print_all
        torsion_max = self.tau_torsion_max != 0 or print_all

        self.sigma_axialW_d_B = self.material.sigma_axialW_d_B
        self.sigma_bendingW_d_B = self.material.sigma_bendingW_d_B
        self.tau_torsionW_d_B = self.material.tau_torsionW_d_B
        if axial_a:
            _print("sigma_axialW_d_B =", self.sigma_axialW_d_B)
        if bending_a:
            _print("sigma_bendingW_d_B =", self.sigma_bendingW_d_B)
        if torsion_a:
            _print("tau_torsionW_d_B =", self.tau_torsionW_d_B)

        if self.K_1B_d_eff is None:
            self.K_1B_d_eff = din743_2.K_1(material_type=self.material.type, d_eff=self.d_eff, tensile_strength=True)
        if self.K_1S_d_eff is None:
            self.K_1S_d_eff = din743_2.K_1(material_type=self.material.type, d_eff=self.d_eff, tensile_strength=False)
        _print("K_1B_d_eff =", self.K_1B_d_eff)
        _print("K_1S_d_eff =", self.K_1S_d_eff)

        if self.K_2_axial_d is None:
            self.K_2_axial_d = din743_2.K_2_axial(d=self.notch.diameter)
        if self.K_2_bending_d is None:
            self.K_2_bending_d = din743_2.K_2_bending(d=self.notch.diameter)
        if self.K_2_torsion_d is None:
            self.K_2_torsion_d = din743_2.K_2_torsion(d=self.notch.diameter)
        if axial_a:
            _print("K_2_axial_d =", self.K_2_axial_d)
        if bending_a:
            _print("K_2_bending_d =", self.K_2_bending_d)
        if torsion_a:
            _print("K_2_torsion_d =", self.K_2_torsion_d)

        self.sigma_B_d_eff = din743_1.tensile_strength_effective(self.K_1B_d_eff, self.sigma_B_d_B)
        _print("sigma_B_d_eff =", self.sigma_B_d_eff)
        self.sigma_B_d = din743_1.tensile_strength(self.sigma_B_d_B, self.K_1B_d_eff)
        _print("sigma_B_d =", self.sigma_B_d)
        self.sigma_S_d = din743_1.yield_strength(self.sigma_S_d_B, self.K_1S_d_eff)
        _print("sigma_S_d =", self.sigma_S_d)

        if self.K_Fsigma is None:
            self.K_Fsigma = self.notch.K_Fsigma(Rz=self.Rz, sigma_B_d_eff=self.sigma_B_d_eff)
        if self.K_Ftau is None:
            self.K_Ftau = self.notch.K_Ftau(Rz=self.Rz, sigma_B_d_eff=self.sigma_B_d_eff)
        if axial_a or bending_a:
            _print("K_Fsigma =", self.K_Fsigma)
        if torsion_a:
            _print("K_Ftau =", self.K_Ftau)

        if self.beta_sigma_axial is None:
            self.beta_sigma_axial = self.notch.beta_sigma_axial(sigma_B_d=self.sigma_B_d, sigma_S_d=self.sigma_S_d, hard_surface_layer=self.hard_surface_layer)
        if self.beta_sigma_bending is None:
            self.beta_sigma_bending = self.notch.beta_sigma_bending(sigma_B_d=self.sigma_B_d, sigma_S_d=self.sigma_S_d, hard_surface_layer=self.hard_surface_layer)
        if self.beta_tau is None:
            self.beta_tau = self.notch.beta_tau(sigma_B_d=self.sigma_B_d, sigma_S_d=self.sigma_S_d, hard_surface_layer=self.hard_surface_layer)

        if axial_a:
            _print(getattr(self.notch, 'msg_axial', ''), end="")
            _print("beta_sigma_axial =", self.beta_sigma_axial)
        if bending_a:
            _print(getattr(self.notch, 'msg_bending', ''), end="")
            _print("beta_sigma_bending =", self.beta_sigma_bending)
        if torsion_a:
            _print(getattr(self.notch, 'msg_torsion', ''), end="")
            _print("beta_tau =", self.beta_tau)

        if self.K_sigma_axial is None:
            self.K_sigma_axial = din743_1.K_sigma_axial(self.beta_sigma_axial, self.K_2_axial_d, self.K_Fsigma, self.K_V)
        if self.K_sigma_bending is None:
            self.K_sigma_bending = din743_1.K_sigma_bending(self.beta_sigma_bending, self.K_2_bending_d, self.K_Fsigma, self.K_V)
        if self.K_tau is None:
            self.K_tau = din743_1.K_tau(self.beta_tau, self.K_2_torsion_d, self.K_Ftau, self.K_V)
        if axial_a:
            _print("K_sigma_axial =", self.K_sigma_axial)
        if bending_a:
            _print("K_sigma_bending =", self.K_sigma_bending)
        if torsion_a:
            _print("K_tau =", self.K_tau)

        self.sigma_axial_WK = din743_1.sigma_axial_WK(self.sigma_axialW_d_B, self.K_1B_d_eff, self.K_sigma_axial)
        self.sigma_bending_WK = din743_1.sigma_bending_WK(self.sigma_bendingW_d_B, self.K_1B_d_eff, self.K_sigma_bending)
        self.tau_torsion_WK = din743_1.tau_torsion_WK(self.tau_torsionW_d_B, self.K_1B_d_eff, self.K_tau)
        if axial_a:
            _print("sigma_axial_WK =", self.sigma_axial_WK)
        if bending_a:
            _print("sigma_bending_WK =", self.sigma_bending_WK)
        if torsion_a:
            _print("tau_torsion_WK =", self.tau_torsion_WK)

        self.psi_axial_sigmaK = din743_1.psi_axial_sigmaK(self.sigma_axial_WK, self.K_1B_d_eff, self.sigma_B_d_B)
        self.psi_bending_sigmaK = din743_1.psi_bending_sigmaK(self.sigma_bending_WK, self.K_1B_d_eff, self.sigma_B_d_B)
        self.psi_tauK = din743_1.psi_tauK(self.tau_torsion_WK, self.K_1B_d_eff, self.sigma_B_d_B)
        if axial_a:
            _print("psi_axial_sigmaK =", self.psi_axial_sigmaK)
        if bending_a:
            _print("psi_bending_sigmaK =", self.psi_bending_sigmaK)
        if torsion_a:
            _print("psi_tauK =", self.psi_tauK)

        self.gamma_F_axial = din743_1.gamma_F_axial(getattr(self.notch, 'alpha_sigma_axial', self.beta_sigma_axial), getattr(self.notch, 'circumferential_notch', False), self.hard_surface_layer)
        self.gamma_F_bending = din743_1.gamma_F_bending(getattr(self.notch, 'alpha_sigma_bending', self.beta_sigma_bending), getattr(self.notch, 'circumferential_notch', False), self.hard_surface_layer)
        self.gamma_F_torsion = din743_1.gamma_F_torsion()
        if axial_a or axial_max:
            _print("gamma_F_axial =", self.gamma_F_axial)
        if bending_a or bending_max:
            _print("gamma_F_bending =", self.gamma_F_bending)
        if torsion_a or torsion_max:
            _print("gamma_F_torsion =", self.gamma_F_torsion)

        if self.K_2F_axial is None:
            self.K_2F_axial = din743_1.K_2F_axial()
        if self.K_2F_bending is None:
            self.K_2F_bending = din743_1.K_2F_bending(self.hard_surface_layer, self.hollow_shaft)
        if self.K_2F_torsion is None:
            self.K_2F_torsion = din743_1.K_2F_torsion(self.hard_surface_layer, self.hollow_shaft)
        if axial_a or axial_max:
            _print("K_2F_axial =", self.K_2F_axial)
        if bending_a or bending_max:
            _print("K_2F_bending =", self.K_2F_bending)
        if torsion_a or torsion_max:
            _print("K_2F_torsion =", self.K_2F_torsion)

        self.sigma_axial_FK = din743_1.sigma_axial_bFK(self.K_1S_d_eff, self.K_2F_axial, self.gamma_F_axial, self.sigma_S_d_B)
        self.sigma_bending_FK = din743_1.sigma_axial_bFK(self.K_1S_d_eff, self.K_2F_bending, self.gamma_F_bending, self.sigma_S_d_B)
        self.tau_torsion_FK = din743_1.tau_torsion_FK(self.K_1S_d_eff, self.K_2F_torsion, self.gamma_F_torsion, self.sigma_S_d_B)
        if axial_a or axial_max:
            _print("sigma_axial_FK =", self.sigma_axial_FK)
        if bending_a or bending_max:
            _print("sigma_bending_FK =", self.sigma_bending_FK)
        if torsion_a or torsion_max:
            _print("tau_torsion_FK =", self.tau_torsion_FK)

        self.sigma_mv, self.tau_mv, self.sigma_axial_ADK, self.sigma_bending_ADK, self.tau_torsion_ADK = din743_1.ADK(self.case, self.sigma_axial_m, self.sigma_bending_m, self.tau_torsion_m,
                                                                                                     self.sigma_axial_a, self.sigma_bending_a, self.tau_torsion_a,
                                                                                                     self.sigma_axial_FK, self.sigma_bending_FK, self.tau_torsion_FK,
                                                                                                     self.sigma_axial_WK, self.sigma_bending_WK, self.tau_torsion_WK,
                                                                                                     self.psi_axial_sigmaK, self.psi_bending_sigmaK, self.psi_tauK,
                                                                                                     _print)
        if axial_a or bending_a or torsion_a:
            _print("sigma_mv =", self.sigma_mv)
        if torsion_a:
            _print("tau_mv =", self.tau_mv)
        if axial_a:
            _print("sigma_axial_ADK =", self.sigma_axial_ADK)
        if bending_a:
            _print("sigma_bending_ADK =", self.sigma_bending_ADK)
        if torsion_a:
            _print("tau_torsion_ADK =", self.tau_torsion_ADK)

        self.safety_factor_fatigue = din743_1.safety_factor_fatigue(self.sigma_axial_a, self.sigma_bending_a, self.tau_torsion_a, self.sigma_axial_ADK, self.sigma_bending_ADK, self.tau_torsion_ADK)
        self.safety_factor_deformation = din743_1.safety_factor_deformation(self.sigma_axial_max, self.sigma_bending_max, self.tau_torsion_max, self.sigma_axial_FK, self.sigma_bending_FK, self.tau_torsion_FK)

        assert self._check_safety(self.safety_factor_fatigue, S_min, "safety_factor_fatigue", "Safety against fatigue fracture", _print) or not _assert
        assert self._check_safety(self.safety_factor_deformation, S_min, "safety_factor_deformation", "Safety against permanent deformation", _print) or not _assert

        return