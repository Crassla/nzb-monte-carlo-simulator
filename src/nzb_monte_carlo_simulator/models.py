from dataclasses import dataclass
from enum import Enum


class DrawType(str, Enum):
    RANDOM = "Random"
    ACC_SWISS = "Acc. Swiss"
    MCMAHON = "McMannus"
    SEEDED = "Seeded"
    SUPER_SEED = "Super Seed"


@dataclass(frozen=True)
class SimulationParams:
    draw_type: DrawType
    imps_min: int
    imps_max: int
    num_teams: int
    num_rounds: int
    boards_per_round: int
    vp_scale_path: str  # "" means fall back to the bundled default "wbf" scale
    num_simulations_thousands: int
    db_filename: str  # "" means optional/unset

    @property
    def num_simulations(self) -> int:
        return self.num_simulations_thousands * 1000
