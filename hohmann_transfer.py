"""Two short burns that move a spacecraft between circular orbits (Hohmann transfer)."""
import math

MU = 398600.4418  # Earth's gravitational parameter, km^3/s^2


def speed_at(r, semi_major_axis):
    """Vis-viva: speed (km/s) at radius r (km) on an orbit of the given size."""
    return math.sqrt(MU * (2 / r - 1 / semi_major_axis))


def hohmann(r1, r2):
    """Delta-v (km/s) of both burns going from radius r1 up to radius r2."""
    a = (r1 + r2) / 2
    first = speed_at(r1, a) - speed_at(r1, r1)
    second = speed_at(r2, r2) - speed_at(r2, a)
    return first, second


def transfer_time(r1, r2):
    """Seconds between the burns: half an orbit of the transfer ellipse."""
    return math.pi * math.sqrt(((r1 + r2) / 2) ** 3 / MU)


def main():
    for name, r1, r2 in (("7000 to 13000 km", 7000, 13000), ("low orbit to GEO", 6678, 42164)):
        first, second = hohmann(r1, r2)
        print(
            f"{name}: burn 1 {first:.3f} km/s, burn 2 {second:.3f} km/s, "
            f"total {first + second:.3f} km/s, {transfer_time(r1, r2) / 3600:.2f} h between burns"
        )


if __name__ == "__main__":
    main()
