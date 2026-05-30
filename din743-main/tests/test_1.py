import din743
import din6885

_print = lambda *_, **__: None  #print
_assert = False
print_all = True


def test_MEL1_2024W_1():
    _print("MEL1 2024W #1")
    MEL1_2024W_1 = din743.ShaftCalculator(
        case=1,  # German: fall
        material=din743._50CrMo4,  # German: werkstoff
        notch=din743.Shoulder(84, 4, 8),  # German: Absatz
        d_eff=100,
        F_axial_m=443341.5553,  # German: F_zdm
        F_axial_a=0,  # German: F_zda
        F_axial_max=443341.5553,  # German: F_zdmax
        M_bending_m=23275.43165,  # German: M_bm
        M_bending_a=2909.428956,  # German: M_ba
        M_bending_max=26184.86061,  # German: M_bmax
        M_torsion_m=13965.25899,  # German: M_tm
        M_torsion_a=0,  # German: M_ta
        M_torsion_max=13965.25899,  # German: M_tmax
        Rz=10,
        K_V=1,
        hard_surface_layer=False,  # German: harte_randschicht
        _print=_print,
        print_all=print_all)
    assert 2.3725 <= MEL1_2024W_1.safety_factor_fatigue <= 2.3735
    assert 1.4635 <= MEL1_2024W_1.safety_factor_deformation <= 1.4645
    
def test_MEL1_2024W_2():
    _print("MEL1 2024W #2")
    MEL1_2024W_2 = din743.ShaftCalculator(
        case=2,
        material=din743.C50,
        notch=din743.Key(din6885.PassfederHoheForm(60, 0, din6885.Passfeder.Form.A), 1),
        d_eff=80,
        F_axial_m=0,
        F_axial_a=0,
        F_axial_max=0,
        M_bending_m=0,
        M_bending_a=1402.294,
        M_bending_max=1402.294 * 1.8,
        M_torsion_m=1336.902,
        M_torsion_a=0,
        M_torsion_max=1336.902 * 1.8,
        Rz=25,
        K_V=1,
        hard_surface_layer=True,
        _print=_print,
        print_all=print_all)
    assert 1.4715 <= MEL1_2024W_2.safety_factor_fatigue <= 1.4725
    assert 2.5675 <= MEL1_2024W_2.safety_factor_deformation <= 2.5685
    
def test_MEL1_2024W_4():
    _print("MEL1 2024W #4")
    MEL1_2024W_4 = din743.ShaftCalculator(
        case=2,
        material=din743.S235,
        notch=din743.SharpNotch(60, 10),
        d_eff=80,
        F_axial_m=40000,
        F_axial_a=0,
        F_axial_max=40000 * 1.5,
        M_bending_m=12666.667,
        M_bending_a=0,
        M_bending_max=12666.66667 * 1.5,
        M_torsion_m=0,
        M_torsion_a=0,
        M_torsion_max=0,
        Rz=25,
        K_V=1,
        hard_surface_layer=False,
        _print=_print,
        print_all=print_all)
    assert 0.2735 <= MEL1_2024W_4.safety_factor_deformation <= 0.2745
    
def test_MEL1_2022W():
    _print("MEL1 2022W")
    MEL1_2022W = din743.ShaftCalculator(
        case=2,
        material=din743.E335,
        notch=din743.CrossBore(50, 2),
        d_eff=80,
        F_axial_m=0,
        F_axial_a=0,
        F_axial_max=0,
        M_bending_m=0,
        M_bending_a=1088.802 * 1,
        M_bending_max=1088.802 * 2,
        M_torsion_m=596.831,
        M_torsion_a=0,
        M_torsion_max=596.831 * 2,
        Rz=25,
        K_V=1,
        hard_surface_layer=False,
        _print=_print,
        _assert=_assert,
        print_all=print_all)
    assert 1.1045 <= MEL1_2022W.safety_factor_fatigue <= 1.1055
    assert 1.6065 <= MEL1_2022W.safety_factor_deformation <= 1.6075
    