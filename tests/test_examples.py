"""Each number is checked against a reference the example code does not use."""
import math
import unittest

import hohmann_transfer
import projectile_drag
import rocket_staging
import rocket_steps
import standard_atmosphere

G = 9.80665


class ProjectileDrag(unittest.TestCase):
    def test_no_drag_matches_vacuum_formulas(self):
        v, angle = 40.0, math.radians(45)
        distance, apex, time = projectile_drag.fly(v, 45, k=0.0)
        self.assertAlmostEqual(distance, v**2 * math.sin(2 * angle) / G, places=3)
        self.assertAlmostEqual(apex, (v * math.sin(angle)) ** 2 / (2 * G), places=3)
        self.assertAlmostEqual(time, 2 * v * math.sin(angle) / G, places=3)

    def test_vertical_shot_with_drag_matches_closed_form(self):
        v, k = 40.0, 0.005
        apex_exact = math.log(1 + k * v**2 / G) / (2 * k)
        up = math.atan(v * math.sqrt(k / G)) / math.sqrt(G * k)
        down = math.acosh(math.exp(k * apex_exact)) / math.sqrt(G * k)
        _, apex, time = projectile_drag.fly(v, 90, k)
        self.assertAlmostEqual(apex, apex_exact, places=3)
        self.assertAlmostEqual(time, up + down, places=3)

    def test_drag_force_matches_lesson(self):
        airspeed = math.hypot(30, 40)
        self.assertAlmostEqual(airspeed, 50.0)
        self.assertAlmostEqual(projectile_drag.drag_force(1.0, airspeed, 0.40, 4.0), 2000.0)


class RocketSteps(unittest.TestCase):
    def test_sled_matches_lesson(self):
        self.assertAlmostEqual(rocket_steps.euler_sled(1.0), 6.0)
        self.assertAlmostEqual(rocket_steps.euler_sled(0.5), 7.0)

    def test_rocket_converges_to_closed_form(self):
        # Constant exhaust speed u and mass flow, constant gravity, no air.
        u, m0, m1, flow = 2000.0, 50.0, 30.0, 2.0
        t = (m0 - m1) / flow
        speed = u * math.log(m0 / m1) - G * t
        height = u * (t - m1 / flow * math.log(m0 / m1)) - G * t**2 / 2
        h, v = rocket_steps.euler_climb(0.001)
        self.assertAlmostEqual(v, speed, delta=0.1)
        self.assertAlmostEqual(h, height, delta=1.0)

    def test_halving_the_step_halves_the_error(self):
        speed = 2000.0 * math.log(50.0 / 30.0) - G * 10
        coarse = speed - rocket_steps.euler_climb(0.5)[1]
        fine = speed - rocket_steps.euler_climb(0.25)[1]
        self.assertAlmostEqual(coarse / fine, 2.0, delta=0.05)


class StandardAtmosphere(unittest.TestCase):
    def test_matches_published_1976_table(self):
        # Geometric altitude (m), K, Pa, kg/m^3: https://www.pdas.com/atmosTable1SI.html and atmosTable2SI.html
        table = [
            (0, 288.1, 101325, 1.225),
            (5000, 255.7, 54048, 0.736),
            (10000, 223.3, 26500, 0.4135),
            (15000, 216.6, 12111, 0.195),
            (20000, 216.6, 5529, 0.08891),
        ]
        for z, temperature, pressure, density in table:
            with self.subTest(z=z):
                t, p, rho = standard_atmosphere.atmosphere(z)
                self.assertAlmostEqual(t, temperature, delta=0.1)
                self.assertAlmostEqual(p / pressure, 1.0, delta=0.0005)
                self.assertAlmostEqual(rho / density, 1.0, delta=0.002)

    def test_matches_layer_base_pressures(self):
        # Geopotential altitude: https://en.wikipedia.org/wiki/Barometric_formula
        self.assertAlmostEqual(standard_atmosphere.layer(11000)[1], 22632.1, delta=0.5)
        self.assertAlmostEqual(standard_atmosphere.layer(20000)[1], 5474.89, delta=0.1)

    def test_rejects_altitudes_outside_0_to_20_km(self):
        for function in (standard_atmosphere.atmosphere, standard_atmosphere.layer):
            for altitude in (-1, 20001, 47000):
                with self.subTest(function=function.__name__, altitude=altitude):
                    with self.assertRaises(ValueError):
                        function(altitude)
            function(0)
            function(20000)

    def test_dynamic_pressure_matches_lesson(self):
        for density, airspeed, q in [(1.0, 100, 5000), (0.5, 200, 10000), (0.1, 300, 4500)]:
            self.assertAlmostEqual(standard_atmosphere.dynamic_pressure(density, airspeed), q)


class HohmannTransfer(unittest.TestCase):
    def test_leo_to_geo_matches_published_values(self):
        # https://en.wikipedia.org/wiki/Hohmann_transfer_orbit (speeds there are rounded to 0.01 km/s)
        dv1, dv2 = hohmann_transfer.hohmann(6678, 42164)
        self.assertAlmostEqual(dv1, 2.42, delta=0.01)
        self.assertAlmostEqual(dv2, 1.46, delta=0.01)
        self.assertAlmostEqual(dv1 + dv2, 3.88, delta=0.015)

    def test_transfer_conserves_momentum_and_energy(self):
        mu, r1, r2 = 398600.4418, 7000.0, 13000.0
        dv1, dv2 = hohmann_transfer.hohmann(r1, r2)
        near = math.sqrt(mu / r1) + dv1
        far = math.sqrt(mu / r2) - dv2
        self.assertAlmostEqual(near * r1, far * r2, places=6)
        self.assertAlmostEqual(near**2 / 2 - mu / r1, far**2 / 2 - mu / r2, places=8)

    def test_transfer_time_follows_keplers_third_law(self):
        # A geostationary orbit (42164 km) takes one sidereal day, 86164.1 s.
        expected = 86164.1 / 2 * ((6678 + 42164) / 2 / 42164) ** 1.5
        self.assertAlmostEqual(hohmann_transfer.transfer_time(6678, 42164), expected, delta=5)


class RocketStaging(unittest.TestCase):
    # Stages bottom first: (propellant t, hardware and cargo t, exhaust speed km/s).
    LESSON = [(12, 4, 2.0), (4, 4, 3.0)]

    def test_matches_lesson(self):
        dropped = rocket_staging.burns(self.LESSON)
        kept = rocket_staging.burns(self.LESSON, drop=False)
        self.assertAlmostEqual(dropped[0], 1.386, places=3)
        self.assertAlmostEqual(dropped[1], 2.079, places=3)
        self.assertAlmostEqual(sum(dropped), 3.466, places=3)
        self.assertAlmostEqual(kept[1], 1.216, places=3)
        self.assertAlmostEqual(dropped[1] - kept[1], 0.863, places=3)
        self.assertAlmostEqual(sum(rocket_staging.burns([(15, 6, 2.0), (6, 3, 2.0)])), 3.584, places=3)

    def test_one_stage_against_two(self):
        self.assertAlmostEqual(sum(rocket_staging.burns([(16, 8, 3.0)])), 3 * math.log(3))
        self.assertAlmostEqual(sum(rocket_staging.burns([(12, 4, 3.0), (4, 4, 3.0)])), 3 * math.log(4))


if __name__ == "__main__":
    unittest.main()
