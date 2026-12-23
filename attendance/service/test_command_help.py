import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

import clan_training as policy
from discord_bot import arrange_commands, command_help
import staff_dashboard


class Group:
    def __init__(self, name, description="Description", **kwargs):
        self.name, self.description, self.commands = name, description, []
        self.parent = None

    def add_command(self, command):
        if command.parent is not None:
            raise ValueError("Detach command from its old parent before moving it")
        if len(self.commands) >= 25 or any(c.name == command.name for c in self.commands):
            raise ValueError("Duplicate command or Discord group limit exceeded")
        self.commands.append(command)
        command.parent = self

    def remove_command(self, name):
        command = next((c for c in self.commands if c.name == name), None)
        if command:
            self.commands.remove(command)
        # Exercise in-place removal without depending on its return value.
        return None

    def get_command(self, name):
        return next((c for c in self.commands if c.name == name), None)


def registered_commands():
    """Model actual decorator registrations, including the pre-move 25-child limit."""
    groups = {key: Group(key) for key in ("public", "staff", "training")}
    groups["after_arrange"] = Group("after_arrange")
    root = Path(__file__).parent
    for file in ("discord_bot.py", "application_ui.py", "personnel_ui.py"):
        tree = ast.parse((root/file).read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr != "command" or not isinstance(node.func.value, ast.Name):
                continue
            group = groups.get(node.func.value.id)
            if group is None:
                continue
            name = next(k.value.value for k in node.keywords if k.arg == "name")
            if node.func.value.id == "public" and name == "training":
                group = groups["after_arrange"]
            group.add_command(Group(name))
    groups["public"].add_command(groups["training"])
    return groups


class HelpTests(unittest.TestCase):
    def setUp(self):
        groups = registered_commands()
        self.public, self.staff = groups["public"], groups["staff"]
        self.public.name, self.staff.name = "tae", "tae-admin"
        self.maintenance = arrange_commands(SimpleNamespace(Group=Group), self.public, self.staff)
        self.staff.add_command(Group("review"))
        self.handlers = staff_dashboard.collect(self.staff,self.maintenance,
            {key:Group(key) for key in ("reserve","ticket-panel","about-us")})
        for group in self.staff,self.maintenance:
            group.add_command(Group("dashboard"))

    def text(self, **kwargs):
        return "\n".join(command_help(self.public, self.staff, maintenance=self.maintenance, **kwargs))

    def test_registered_shortcuts(self):
        self.assertEqual({c.name for c in self.public.commands}, {"help","status","register","clan-apply","reserve"})
        self.assertEqual({c.name for c in self.staff.commands}, {"dashboard","training","transfer","review","op-credit"})
        self.assertEqual({c.name for c in self.maintenance.commands}, {"dashboard","roster-sync","sheets"})
        self.assertEqual([c.name for c in self.staff.get_command("training").commands],["edit"])
        self.assertEqual([c.name for c in self.maintenance.get_command("sheets").commands],["sync"])
        self.assertNotIn("training legacy-import",self.handlers)

    def test_guide_permissions(self):
        self.assertNotIn("/tae-admin",self.text())
        self.assertNotIn("/tae-maintenance",self.text())
        self.assertIn("/tae status",self.text())
        leader = self.text(roles={policy.LEADER})
        self.assertIn("/tae-admin training edit",leader)
        self.assertIn("/tae-maintenance dashboard",leader)
        self.assertNotIn("/tae-admin transfer",leader)
        recruiter = self.text(roles={staff_dashboard.RECRUITER})
        self.assertIn("/tae-maintenance dashboard",recruiter)
        self.assertNotIn("/tae-admin dashboard",recruiter)
        pages = command_help(self.public,self.staff,administrator=True,maintenance=self.maintenance)
        self.assertTrue(all(len(page)<=1900 for page in pages))
        self.assertIn("/tae-maintenance sheets sync","\n".join(pages))

    def test_action_visibility(self):
        for key in self.handlers:
            self.assertFalse(staff_dashboard.allowed(key,False,set()))
            self.assertTrue(staff_dashboard.allowed(key,True,set()))
        self.assertTrue(staff_dashboard.allowed("training edit",False,{policy.SECOND}))
        self.assertFalse(staff_dashboard.allowed("clan-review",False,{policy.SECOND}))
        self.assertTrue(staff_dashboard.allowed("clan-review",False,{policy.LEADER}))
        self.assertFalse(staff_dashboard.allowed("reserve",False,{policy.LEADER}))

    def test_moves_retain_same_command_objects(self):
        groups = registered_commands()
        approve = next(c for c in groups["staff"].commands if c.name == "approve")
        maintenance = arrange_commands(SimpleNamespace(Group=Group), groups["public"], groups["staff"])
        links = next(c for c in maintenance.commands if c.name == "links")
        self.assertIs(next(c for c in links.commands if c.name == "approve"), approve)
