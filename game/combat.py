from . import config
from .models import Fleet, StarSystem


def resolve_combat(
    attacking_ships: float,
    defending_ships: float,
) -> tuple[float, float]:
    attacker_losses = (
        defending_ships
        * config.DEFENDER_FIREPOWER
    )

    defender_losses = (
        attacking_ships
        * config.ATTACKER_FIREPOWER
    )

    return (
        max(0.0, attacking_ships - attacker_losses),
        max(0.0, defending_ships - defender_losses),
    )


def resolve_fleet_arrival(
    fleet: Fleet,
    target: StarSystem,
) -> None:
    if target.owner_id == fleet.owner_id:
        target.ships += fleet.ships
        return

    attacking_remaining, defending_remaining = resolve_combat(
        fleet.ships,
        target.ships,
    )

    if (
        defending_remaining <= 0.01
        and attacking_remaining > 0.01
    ):
        target.owner_id = fleet.owner_id
        target.ships = attacking_remaining
        return

    target.ships = defending_remaining
