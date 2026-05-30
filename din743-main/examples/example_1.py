

import din743
import din6885

material = din743.S500  # German: werkstoff
K_A = 1.75
K_S = 2.5

# Example: Lamellenkupplung (disc coupling)
lamellenkupplung = din743.ShaftCalculator(
    case=2,  # German: fall
    material=material,
    notch=din743.Key(din6885.PassfederHoheForm(30, 0, din6885.Passfeder.Form.A), 2),
    d_eff=56,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=0,
    M_bending_max=0,
    M_torsion_m=535.93,
    M_torsion_a=0,
    M_torsion_max=535.93 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Ritzel (pinion)
ritzel = din743.ShaftCalculator(
    case=2,
    material=lamellenkupplung.material,
    notch=din743.Key(din6885.PassfederHoheForm(50, 0, din6885.Passfeder.Form.A), 1),
    d_eff=56,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=450.256 * K_A,
    M_bending_max=450.256 * K_S,
    M_torsion_m=535.93,
    M_torsion_a=0,
    M_torsion_max=535.93 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Rad (gear)
rad = din743.ShaftCalculator(
    case=2,
    material=material,
    notch=din743.Key(din6885.PassfederHoheForm(70, 0, din6885.Passfeder.Form.A), 2),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=313.678 * K_A,
    M_bending_max=313.678 * K_S,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Drehstarr (rigid)
drehstarr = din743.ShaftCalculator(
    case=2,
    material=rad.material,
    notch=din743.Key(din6885.PassfederHoheForm(55, 0, din6885.Passfeder.Form.A), 2),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=0,
    M_bending_max=0,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Absatz (shoulder) 1
shoulder1 = din743.ShaftCalculator(
    case=2,
    material=material,
    notch=din743.Shoulder(diameter=60, r=1, t=5),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=135.977 * K_A,
    M_bending_max=135.977 * K_S,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Absatz (shoulder) 2
shoulder2 = din743.ShaftCalculator(
    case=2,
    material=material,
    notch=din743.Shoulder(diameter=70, r=1, t=4),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=131.175 * K_A,
    M_bending_max=131.175 * K_S,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Absatz (shoulder) 3
shoulder3 = din743.ShaftCalculator(
    case=2,
    material=material,
    notch=din743.Shoulder(diameter=60, r=1, t=9),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=6.003 * K_A,
    M_bending_max=6.003 * K_S,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()

# Example: Freistrich (relief groove)
relief_groove1 = din743.ShaftCalculator(
    case=2,
    material=material,
    notch=din743.ReliefGroove(diameter=55.4, r=1, t=2.3),
    d_eff=78,
    F_axial_m=0,
    F_axial_a=0,
    F_axial_max=0,
    M_bending_m=0,
    M_bending_a=0,
    M_bending_max=0,
    M_torsion_m=2933.511,
    M_torsion_a=0,
    M_torsion_max=2933.511 * K_S,
    Rz=16,
    K_V=1,
    hard_surface_layer=False)
print()