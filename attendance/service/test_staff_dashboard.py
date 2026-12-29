"""Exercise actual Discord components locally, without connecting to Discord."""
import tempfile
import unittest
from types import SimpleNamespace as Obj
from unittest.mock import AsyncMock, Mock

import collector
import discord_bot
import discord_store
import staff_dashboard

try:
    import discord
except ImportError:
    discord = None


@unittest.skipUnless(discord, "Install requirements-discord.txt for Discord component tests")
class DashboardTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = tmp.name + "/db"
        collector.connect(path).close()
        client = discord_bot.build_client(discord, discord.app_commands, discord_store.Store(path),
                                          1, enable_reserve=True)
        self.tree = client.tree
        self.client = client
        self.guild = discord.Object(id=1)
        self.click = Obj(user=Obj(id=3,roles=[]), guild_id=1,permissions=discord.Permissions.all(),
                         response=Obj(send_message=AsyncMock(),send_modal=AsyncMock(),is_done=lambda:False))


    async def sections(self, group):
        cmd = self.tree.get_command(group,guild=self.guild).get_command("dashboard")
        await cmd.callback(self.click)
        response = self.click.response.send_message.call_args.kwargs
        self.assertTrue(response["ephemeral"])
        return response["view"].children

    async def form(self, section, key):
        self.click.response.send_modal.reset_mock()
        section._values = [key]
        await section.callback(self.click)
        self.click.response.send_modal.assert_awaited_once()
        return self.click.response.send_modal.call_args.args[0]

    async def test_visible_commands_and_form_limits(self):
        commands = [c for c in self.tree.walk_commands(guild=self.guild)
                    if isinstance(c,discord.app_commands.Command)]
        self.assertEqual(len(commands),13)
        no_form = {"health","links pending","clan-pending","application-role-check","workflow-status",
                   "live-check","roster-check","personnel-check","ticket-panel"}
        for group in ("tae-admin","tae-maintenance"):
            for section in await self.sections(group):
                if isinstance(section, discord.ui.Button):
                    self.assertEqual(section.label, "Update All About Us Posts")
                    continue
                for option in section.options:
                    if option.value not in no_form:
                        form = await self.form(section,option.value)
                        self.assertLessEqual(len(form.to_dict()["components"]),5)

    async def test_clan_base_set_preview_keeps_live_editor_separate(self):
        self.client._connection.user = Obj(id=7)
        channel = Mock(spec=discord.TextChannel, id=42, guild=self.guild, mention="#about")
        self.click.guild = Obj(get_channel=lambda _: channel)
        message = Obj(content="## Clans & Freelancers\nExisting text", author=Obj(id=7), edit=AsyncMock())
        channel.fetch_message = AsyncMock(return_value=message)
        sections = await self.sections("tae-maintenance")
        posts = next(s for s in sections if getattr(s, "placeholder", None) == "Panels and posts")
        form = await self.form(posts, "about-us")
        fields = {p.name: field for p, field in form.fields}
        fields["channel"]._values = [channel]
        fields["section"]._values = ["Clans & Freelancers"]
        await form.on_submit(self.click)
        channel.fetch_message.assert_awaited_once_with(1582584603024298005)
        editor, preview = self.click.response.send_message.call_args.kwargs["view"].children
        await editor.callback(self.click)
        self.assertEqual(self.click.response.send_modal.call_args.args[0].body.default, "Existing text")
        self.assertEqual(preview.label, "Preview clan base sets")
        await preview.callback(self.click)
        draft = self.click.response.send_modal.call_args.args[0].body.default
        self.assertIn("**Armor:** TGF Traditional, Medium, Battle, Recon, or LS Traditional", draft)
        self.assertIn("**Helmet:** TGF Traditional or LS Traditional", draft)
        message.edit.assert_not_awaited()

    async def test_about_bulk(self):
        self.client._connection.user = Obj(id=7)
        click = self.click
        channel = Mock(spec=discord.TextChannel, id=42, guild=self.guild, mention="#about")
        click.guild = Obj(get_channel=lambda _: channel)
        click.response.defer = AsyncMock()
        click.followup = Obj(send=AsyncMock())
        click.response.edit_message = AsyncMock()
        click.edit_original_response = AsyncMock()
        titles = ["The Ashen Enclave | House Karr", "Faction Relations", "Custom Gear",
                  "Clans & Freelancers", "Training & Specializations"]
        for action in ("cancel", "stale", "confirm"):
            messages = [Obj(content=f"## {t}\nOld", author=Obj(id=7), edit=AsyncMock(),
                            jump_url="https://discord.com/channels/1/42/1") for t in titles]
            current = list(messages)
            if action == "stale":
                current[-1] = Obj(content=f"## {titles[-1]}\nChanged", author=Obj(id=7))
            channel.fetch_message = AsyncMock(side_effect=messages + current)
            button = (await self.sections("tae-maintenance"))[-1]
            await button.callback(click)
            form = click.response.send_modal.call_args.args[0]
            self.assertEqual(len(form.fields), 1)
            form.fields[0][1]._values = [channel]
            await form.on_submit(click)
            preview = click.followup.send.call_args.kwargs
            self.assertEqual(len(preview["embeds"]), 5)
            self.assertLess(sum(map(len, preview["embeds"])), 6000)
            self.assertIn("**Clan base sets**", preview["embeds"][3].description)
            self.assertFalse(any(m.edit.called for m in messages))
            choice = preview["view"].children[int(action == "cancel")]
            click.data = {"custom_id": choice.custom_id}
            await choice.callback(click)
            self.assertEqual(sum(m.edit.await_count for m in messages), 5 if action == "confirm" else 0)

    async def test_sync_preview_and_revoked_permission(self):
        section = (await self.sections("tae-admin"))[-1]
        cmd = self.tree.get_command("tae-maintenance",guild=self.guild).get_command("sheets").get_command("sync")
        cmd._callback = AsyncMock()
        form = await self.form(section,"sheets sync")
        await form.on_submit(self.click)
        cmd._callback.assert_awaited_once_with(self.click)
        form = await self.form(section,"sheets sync")
        self.click.permissions = discord.Permissions.none()
        await form.on_submit(self.click)
        self.assertEqual(cmd._callback.await_count,1)
        self.assertIn("no longer available",self.click.response.send_message.call_args.args[0])

    async def test_recruiter_only_sees_review_tools(self):
        self.click.permissions = discord.Permissions.none()
        self.click.user.roles = [Obj(id=staff_dashboard.RECRUITER)]
        sections = await self.sections("tae-maintenance")
        self.assertEqual([o.value for s in sections for o in s.options],
                         ["application-review","application-role-check"])

    async def test_operation_choices_and_existing_checks(self):
        section = (await self.sections("tae-admin"))[1]
        cmd = self.tree.get_command("tae-admin",guild=self.guild).get_command("op-credit")
        cmd._callback = AsyncMock()
        form = await self.form(section,"op-credit")
        fields = {p.name:f for p,f in form.fields}
        fields["day"]._value = "2026-12-19"
        self.assertTrue({"schedule-fun", "cancel-fun"} <= {o.value for o in fields["action"].options})
        fields["action"]._values = ["set-double"]
        fields["session"]._values = ["main"]
        await form.on_submit(self.click)
        cmd._callback.assert_awaited_once_with(self.click, day="2026-12-19",action="set-double",session="main")
        cmd.add_check(lambda interaction: False)
        await form.on_submit(self.click)
        self.assertEqual(cmd._callback.await_count,1)
        self.assertIn("permission",self.click.response.send_message.call_args.args[0])
