import unittest
from core.signals import CYCLE, phase_at, permissions
from core.world import World

class CoreTests(unittest.TestCase):
    def test_no_conflicting_permissions(self):
        for tick in range(CYCLE * 20):
            self.assertFalse(all(permissions(phase_at(tick / 20))))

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
