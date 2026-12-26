"""The rocket equation for one stage and for two, with the empty stage dropped or kept."""
import math


def burns(stages, drop=True):
    """Delta-v of each burn (km/s).

    stages: bottom first, as (propellant, hardware and cargo, exhaust speed km/s), masses in tonnes.
    drop: whether each empty stage is released before the next burn.
    """
    mass = sum(propellant + hardware for propellant, hardware, _ in stages)
    gains = []
    for propellant, hardware, exhaust in stages:
        gains.append(exhaust * math.log(mass / (mass - propellant)))
        mass -= propellant
        if drop:
            mass -= hardware
    return gains


def main():
    two_stage = [(12, 4, 2.0), (4, 4, 3.0)]
    cases = (
        ("booster dropped", burns(two_stage)),
        ("booster kept", burns(two_stage, drop=False)),
        ("one stage, 3 km/s", burns([(16, 8, 3.0)])),
        ("two stages, 3 km/s", burns([(12, 4, 3.0), (4, 4, 3.0)])),
    )
    for name, gains in cases:
        parts = " + ".join(f"{g:.3f}" for g in gains)
        print(f"{name:18s} {parts} = {sum(gains):.3f} km/s")


if __name__ == "__main__":
    main()
