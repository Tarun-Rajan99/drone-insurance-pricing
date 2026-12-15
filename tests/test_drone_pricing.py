"""Check numerical reference cases and business-rule boundaries."""

import math
import unittest

import drone_pricing as model


def price(policy):
    model.validate_model_data(policy)
    model.calculate_drone_hull(policy)
    model.calculate_drone_tpl(policy)
    model.calculate_camera_hull(policy)
    model.calculate_net_premiums(policy)
    model.calculate_gross_premiums(policy)
    return policy


class PricingTests(unittest.TestCase):
    def test_base_reference_totals(self):
        result = model.main()
        self.assertAlmostEqual(result['net_prem']['drones_hull'], 2832.0)
        self.assertAlmostEqual(result['net_prem']['drones_tpl'], 418.1148970985364)
        self.assertAlmostEqual(result['net_prem']['cameras_hull'], 792.0)
        self.assertAlmostEqual(result['net_prem']['total'], 4042.1148970985364)
        self.assertAlmostEqual(result['gross_prem']['total'], 5774.449852997909)

    def test_reference_liability_layer_factors(self):
        result = model.main()
        factors = [drone['tpl_ilf'] for drone in result['drones']]
        for actual, expected in zip(factors, [1.0, 0.5270496569951215, 0.30540993139902417]):
            self.assertAlmostEqual(actual, expected)

    def test_camera_rate_ignores_incompatible_drone(self):
        result = model.main()
        self.assertAlmostEqual(result['drones'][1]['hull_final_rate'], 0.096)
        self.assertTrue(all(math.isclose(c['hull_rate'], 0.072) for c in result['detachable_cameras']))

    def test_fleet_scenario_reference_totals(self):
        result = model.run_all_scenarios()
        for name, expected_net, expected_gross in [
            ('drone_fleet_adjustment', 3392.1148970985364, 4845.878424426481),
            ('camera_fleet_adjustment', 3890.1148970985364, 5557.306995855052),
            ('combined_fleet_adjustments', 3240.1148970985364, 4628.735567283624),
        ]:
            self.assertAlmostEqual(result[name]['total_net'], expected_net)
            self.assertAlmostEqual(result[name]['total_gross'], expected_gross)
        self.assertAlmostEqual(result['net_prem']['total'], 4042.1148970985364)

    def test_drone_ranking_uses_combined_premium(self):
        policy = model.get_example_data()
        policy['drones'] = policy['drones'][:2]
        policy['detachable_cameras'] = []
        policy['max_drones_in_air'] = 1
        for drone in policy['drones']:
            drone['value'] = 10000
            drone['weight'] = '0 - 5kg'
            drone['tpl_excess'] = 0
        policy['drones'][0]['tpl_limit'] = 1000000
        policy['drones'][1]['tpl_limit'] = 10000000
        price(policy)
        model.calculate_drone_fleet_adjustment(policy)
        first, second = policy['drones']
        self.assertEqual(first['adjusted_net_premium'], 150)
        self.assertEqual(second['adjusted_net_premium'], second['combined_net_premium'])

    def test_no_camera_adjustment_when_cameras_do_not_exceed_drones(self):
        policy = model.get_example_data()
        policy['detachable_cameras'] = policy['detachable_cameras'][:3]
        price(policy)
        model.calculate_camera_fleet_adjustment(policy)
        for camera in policy['detachable_cameras']:
            self.assertEqual(camera['adjusted_hull_premium'], camera['hull_premium'])

    def test_no_cameras_supported(self):
        policy = model.get_example_data()
        policy['detachable_cameras'] = []
        for drone in policy['drones']:
            drone['has_detachable_camera'] = False
        price(policy)
        model.calculate_camera_fleet_adjustment(policy)
        self.assertEqual(policy['net_prem']['cameras_hull'], 0)
        self.assertEqual(policy['camera_fleet_adjustment']['cameras_net'], 0)

    def test_invalid_brokerage_rejected(self):
        for value in [-0.1, 1, float('nan'), True]:
            with self.subTest(value=value):
                policy = model.get_example_data()
                policy['brokerage'] = value
                with self.assertRaises(ValueError):
                    model.validate_model_data(policy)

    def test_invalid_airborne_count_rejected(self):
        for value in [0, 4, 1.5, True]:
            with self.subTest(value=value):
                policy = model.main()
                policy['max_drones_in_air'] = value
                with self.assertRaises(ValueError):
                    model.calculate_drone_fleet_adjustment(policy)

    def test_invalid_equipment_inputs_rejected(self):
        for field, value in [('value', 0), ('value', float('inf')), ('weight', 'unknown'), ('tpl_limit', -1)]:
            with self.subTest(field=field, value=value):
                policy = model.get_example_data()
                policy['drones'][0][field] = value
                with self.assertRaises(ValueError):
                    model.validate_model_data(policy)

    def test_cameras_require_compatible_drone(self):
        policy = model.get_example_data()
        for drone in policy['drones']:
            drone['has_detachable_camera'] = False
        with self.assertRaises(ValueError):
            model.validate_model_data(policy)


if __name__ == '__main__':
    unittest.main()
