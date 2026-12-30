import unittest
from core.signals import CYCLE, phase_at, permissions
from core.world import World, Entity

class CoreTests(unittest.TestCase):
    def test_no_conflicting_permissions(self):
        for tick in range(int(CYCLE) * 20):
            self.assertFalse(all(permissions(phase_at(tick / 20))))

    def test_occupancy_blocks_conflicting_entry(self):
        world = World()
        world.entities = [Entity(1, "pedestrian", 2, 30)]
        self.assertEqual(world.safe_phase("vehicle_green"), "all_red_occupancy")
        world.entities = [Entity(2, "vehicle", 0, 30)]
        self.assertEqual(world.safe_phase("walk"), "all_red_occupancy")

    def test_crossing_occupancy(self):
        for seed in range(5):
            world = World(seed)
            for _ in range(8000):
                world.step()
                groups = {e.lane == 2 for e in world.entities
                          if world.STOP < e.position < world.EXIT}
                self.assertLessEqual(len(groups), 1)

    def test_stop_line_holds_until_permission(self):
        for lane in range(4):
            world = World()
            g = world.geometry
            ped = lane >= 2
            length = g.ped_length if ped else g.vehicle_length
            limit = (g.ped_stop_progress if ped else g.vehicle_stop_progress) - length / 2
            x, y, heading = g.pose_for(lane, limit)
            entity = Entity(1, "pedestrian" if ped else "vehicle", lane, limit,
                            x, y, heading, length, g.ped_width if ped else g.vehicle_width)
            world.entities = [entity]
            world.tick = 1
            world.controller.startup_active = False
            world.set_external_phase("all_red_occupancy", float("inf"))
            for _ in range(10):
                world.step()
                self.assertEqual(entity.position, limit)
            world.set_external_phase("walk" if ped else "vehicle_green", float("inf"))
            world.step()
            self.assertGreater(entity.position, limit)

    def test_reproducible(self):
        a, b = World(7), World(7)
        for _ in range(2400):
            a.step()
            b.step()
        self.assertEqual(a.snapshot(), b.snapshot())

    def test_bounded_and_monotonic(self):
        world = World()
        previous = {}
        for _ in range(5000):
            world.step()
            self.assertLessEqual(len(world.entities), 60)
            for e in world.entities:
                self.assertGreaterEqual(e.position, previous.get(e.id, 0))
            previous = {e.id: e.position for e in world.entities}

if __name__ == "__main__":
    unittest.main()
