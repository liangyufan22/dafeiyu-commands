import unittest
import dafeiyu_commands as mod


class CommandsTest(unittest.TestCase):
    def setUp(self):
        self.reg = mod.build_default_registry()
        self.owner = mod.Context("1", True, "")
        self.friend = mod.Context("2", False, "")

    def test_alias_and_permission(self):
        self.assertEqual(self.reg.dispatch("/whoami", self.owner), "你是主人")
        self.assertEqual(self.reg.dispatch("/mute", self.friend), "permission denied")
        self.assertEqual(self.reg.dispatch("/?", self.owner), self.reg.dispatch("/help", self.owner))

    def test_unknown_and_args(self):
        self.assertEqual(self.reg.dispatch("/echo 你好 世界", self.owner), "你好 世界")
        self.assertIn("unknown command", self.reg.dispatch("/nope", self.owner))
        self.assertEqual(self.reg.dispatch("hello", self.owner), "not a command")


if __name__ == "__main__":
    unittest.main()
