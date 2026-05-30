from dataclasses import dataclass
from enum import IntEnum

__all__ = ["Werkstoff", 
              "S185", "S235", "S275", "S355", "S450", "S500", "E295", "E335", "E360",
              "S275N", "S275NL", "S355N", "S355NL", "S420N", "S420NL", "S460N", "S460NL",
              "C10E", "_17Cr3", "_18CrMoS4", "_18CrNiMo7_6", "_16MnCr5", "_20MnCr5",
              "C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60", "_41Cr4", "_34CrMo4", "_42CrMo4", "_50CrMo4", "_36CrNiMo4", "_30CrNiMo8", "_34CrNiMo6",
              "_32CrAlMo7_10", "_34CrAlMo5_10", "_41CrAlMo7_10", "_34CrAlNi7_10", "_8CrMo16_5", "_24CrMo13_6", "_31CrMo12", "_20CrMoV5_7", "_31CrMoV9", "_33CrMoV12_9", "_40CrMoV13_9"
           ]


@dataclass
class Material:  # German: Werkstoff
    class Type(IntEnum):  # German: Art
        StructuralSteel = 0  # German: Baustahl, Table A.1
        WeldableFineGrainSteel = 1  # German: schweißgeeigneterFeinkornbaustahl, Table A.2
        CrNiMoCaseHardeningSteel = 2  # German: CrNiMoEinsatzstahl, Table A.3
        OtherCaseHardeningSteel = 3  # German: andererEinsatzstahl, Table A.3
        QuenchedAndTemperedSteel = 4  # German: vergüteterStahl, Table A.4
        NitridingSteel = 5  # German: Nitrierstahl, Table A.5

    type: Type  # German: art
    sigma_B_d_B: float  # German: sigma_B_d_B
    sigma_S_d_B: float  # German: sigma_S_d_B
    d_B_B: float  # German: d_B_B
    d_B_S: float  # German: d_B_S

    @property
    def sigma_bendingW_d_B(self):  # German: sigma_bW_d_B
        if self.type in (Material.Type.StructuralSteel, Material.Type.WeldableFineGrainSteel, Material.Type.CrNiMoCaseHardeningSteel,
                        Material.Type.OtherCaseHardeningSteel, Material.Type.QuenchedAndTemperedSteel, Material.Type.NitridingSteel):
            return 0.5 * self.sigma_B_d_B
        raise NotImplementedError

    @property
    def sigma_axialW_d_B(self):  # German: sigma_zdW_d_B
        if self.type in (Material.Type.StructuralSteel, Material.Type.WeldableFineGrainSteel, Material.Type.CrNiMoCaseHardeningSteel,
                        Material.Type.OtherCaseHardeningSteel, Material.Type.QuenchedAndTemperedSteel, Material.Type.NitridingSteel):
            return 0.4 * self.sigma_B_d_B
        raise NotImplementedError

    @property
    def tau_torsionW_d_B(self):  # German: tau_tW_d_B
        if self.type in (Material.Type.StructuralSteel, Material.Type.WeldableFineGrainSteel, Material.Type.CrNiMoCaseHardeningSteel,
                        Material.Type.OtherCaseHardeningSteel, Material.Type.QuenchedAndTemperedSteel, Material.Type.NitridingSteel):
            return 0.3 * self.sigma_B_d_B
        raise NotImplementedError
    


# Table A.1 (German: Tabelle A.1)
S185 = Material(Material.Type.StructuralSteel, 290, 185, 100, 16)
S235 = Material(Material.Type.StructuralSteel, 360, 235, 100, 16)
S275 = Material(Material.Type.StructuralSteel, 410, 275, 100, 16)
S355 = Material(Material.Type.StructuralSteel, 470, 355, 100, 16)
S450 = Material(Material.Type.StructuralSteel, 550, 450, 100, 16)
S500 = Material(Material.Type.StructuralSteel, 580, 500, 100, 16)
E295 = Material(Material.Type.StructuralSteel, 470, 295, 100, 16)
E335 = Material(Material.Type.StructuralSteel, 570, 335, 100, 16)
E360 = Material(Material.Type.StructuralSteel, 670, 360, 100, 16)

# Table A.2 (German: Tabelle A.2)
S275N = Material(Material.Type.WeldableFineGrainSteel, 370, 275, 100, 16)
S275NL = Material(Material.Type.WeldableFineGrainSteel, 370, 275, 100, 16)
S355N = Material(Material.Type.WeldableFineGrainSteel, 470, 355, 100, 16)
S355NL = Material(Material.Type.WeldableFineGrainSteel, 470, 355, 100, 16)
S420N = Material(Material.Type.WeldableFineGrainSteel, 520, 420, 100, 16)
S420NL = Material(Material.Type.WeldableFineGrainSteel, 520, 420, 100, 16)
S460N = Material(Material.Type.WeldableFineGrainSteel, 540, 460, 100, 16)
S460NL = Material(Material.Type.WeldableFineGrainSteel, 540, 460, 100, 16)

# Table A.3 (German: Tabelle A.3)
C10E = Material(Material.Type.OtherCaseHardeningSteel, 500, 310, 16, 16)
_17Cr3 = Material(Material.Type.OtherCaseHardeningSteel, 800, 545, 16, 16)
_18CrMoS4 = Material(Material.Type.OtherCaseHardeningSteel, 1100, 775, 16, 16)
_18CrNiMo7_6 = Material(Material.Type.CrNiMoCaseHardeningSteel, 1200, 850, 16, 16)
_16MnCr5 = Material(Material.Type.OtherCaseHardeningSteel, 1000, 695, 16, 16)
_20MnCr5 = Material(Material.Type.OtherCaseHardeningSteel, 1200, 850, 16, 16)

# Table A.4 (German: Tabelle A.4)
C25 = Material(Material.Type.QuenchedAndTemperedSteel, 550, 370, 16, 16)
C30 = Material(Material.Type.QuenchedAndTemperedSteel, 600, 400, 16, 16)
C35 = Material(Material.Type.QuenchedAndTemperedSteel, 630, 430, 16, 16)
C40 = Material(Material.Type.QuenchedAndTemperedSteel, 650, 460, 16, 16)
C45 = Material(Material.Type.QuenchedAndTemperedSteel, 700, 490, 16, 16)
C50 = Material(Material.Type.QuenchedAndTemperedSteel, 750, 520, 16, 16)
C55 = Material(Material.Type.QuenchedAndTemperedSteel, 800, 550, 16, 16)
C60 = Material(Material.Type.QuenchedAndTemperedSteel, 850, 580, 16, 16)
_41Cr4 = Material(Material.Type.QuenchedAndTemperedSteel, 1000, 800, 16, 16)
_34CrMo4 = Material(Material.Type.QuenchedAndTemperedSteel, 1000, 800, 16, 16)
_42CrMo4 = Material(Material.Type.QuenchedAndTemperedSteel, 1100, 900, 16, 16)
_50CrMo4 = Material(Material.Type.QuenchedAndTemperedSteel, 1100, 900, 16, 16)
_36CrNiMo4 = Material(Material.Type.QuenchedAndTemperedSteel, 1100, 900, 16, 16)
_30CrNiMo8 = Material(Material.Type.QuenchedAndTemperedSteel, 1030, 850, 16, 16)
_34CrNiMo6 = Material(Material.Type.QuenchedAndTemperedSteel, 1200, 1000, 16, 16)

# Table A.5 (German: Tabelle A.5)
_32CrAlMo7_10 = Material(Material.Type.NitridingSteel, 800, 600, 100, 100)
_34CrAlMo5_10 = Material(Material.Type.NitridingSteel, 800, 700, 100, 100)
_41CrAlMo7_10 = Material(Material.Type.NitridingSteel, 850, 650, 100, 100)
_34CrAlNi7_10 = Material(Material.Type.NitridingSteel, 900, 800, 100, 100)
_8CrMo16_5 = Material(Material.Type.NitridingSteel, 900, 720, 100, 100)
_24CrMo13_6 = Material(Material.Type.NitridingSteel, 900, 720, 100, 100)
_31CrMo12 = Material(Material.Type.NitridingSteel, 980, 785, 100, 100)
_20CrMoV5_7 = Material(Material.Type.NitridingSteel, 900, 800, 100, 100)
_31CrMoV9 = Material(Material.Type.NitridingSteel, 1000, 800, 100, 100)
_33CrMoV12_9 = Material(Material.Type.NitridingSteel, 1050, 850, 100, 100)
_40CrMoV13_9 = Material(Material.Type.NitridingSteel, 900, 720, 100, 100)