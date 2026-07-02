from dataclasses import dataclass, field


@dataclass
class ValidationResult:
    is_valid: bool
    errors: list = field(default_factory=list)


def validate_inputs(
    *,
    imps_min: int,
    imps_max: int,
    num_teams: int,
    num_rounds: int,
    boards_per_round: int,
    num_simulations_thousands: int,
) -> ValidationResult:
    errors = []
    if imps_min > imps_max:
        errors.append("Imps per board: min must be less than or equal to max.")
    if num_teams < 2:
        errors.append("Number of teams must be at least 2.")
    if num_rounds < 1:
        errors.append("Number of rounds must be at least 1.")
    if boards_per_round < 1:
        errors.append("Boards per round must be at least 1.")
    if num_simulations_thousands < 1:
        errors.append("Number of simulations must be at least 1 (thousand).")
    return ValidationResult(is_valid=(len(errors) == 0), errors=errors)
