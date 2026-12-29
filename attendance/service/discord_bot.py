"""Discord attendance/application bot. Writes and live promotions require explicit flags."""
import argparse
from attendance import DATE_HELP, eastern_offset, parse_date
import asyncio
import datetime as dt
import getpass
import io
import os
import re
from pathlib import Path
import sqlite3
import threading

from discord_store import Store, authorize
import loa
import absence
import promotions
import finalization
from discord_transport import Transport
import applications
import application_ui
import ticket_ui
import staff_dashboard
import sheets_sync
import membership
import onboarding
import clan_tracker
import personnel_ui
import clan_training as personnel_policy
import link_queue_ui
import name_review
import rank_review
import personnel_sheets
import sync_feedback


def arrange_commands(app_commands, public, staff):
    """Move existing handlers, preserving their checks, callbacks and parameters."""
    maintenance = type(public)(name="tae-maintenance", description="Recovery and setup tools; each command retains its staff permission checks", guild_only=True)
    links = app_commands.Group(name="links", description="Manual account-link recovery")
    sheets = app_commands.Group(name="sheets", description="Attendance tracker setup, binding and recovery")
    legacy = app_commands.Group(name="training", description="Historical training import and identity mapping")
    setup = app_commands.Group(name="setup-recovery", description="Setup and fallback tools for application review")

    def move(source, target, name, new_name=None):
        command = source.get_command(name)
        if command is None:
            available = ", ".join(item.name for item in source.commands)
            raise ValueError(f"Expected command missing during registration: {name}; available: {available}")
        source.remove_command(name)
        command.parent = None
        if new_name:
            command.name = new_name
        target.add_command(command)

    training = public.get_command("training")
    if training is None:
        available = ", ".join(item.name for item in public.commands)
        raise ValueError("Training command group missing during registration; available: " + available)
    public.remove_command("training")
    training.parent = None
    for name in ("legacy-auto-map", "legacy-map", "legacy-import"):
        move(training, legacy, name)
    for name in ("pending", "approve", "reject"):
        move(staff, links, name)
    for name in ("sheet-bind", "sheet-init", "sheet-sync"):
        move(staff, sheets, name, name.removeprefix("sheet-"))
    for name in ("application-pending", "application-review"):
        move(staff, setup, name)
    for name in ("clan-review", "clan-pending", "roster-sync", "personnel-check"):
        move(public, maintenance, name)
    for command in list(staff.commands):
        if command.name not in {"help", "health", "member", "training", "op-credit"}:
            move(staff, maintenance, command.name)
    staff.add_command(training)
    move(public, staff, "transfer")
    for group in (links, sheets, legacy, setup):
        maintenance.add_command(group)
    return maintenance


def command_help(public, staff, administrator=False, roles=(), maintenance=None):
    """Show only registered shortcuts and dashboards available to this member."""
    roles = set(roles)
    trainer = personnel_policy.trainer_allowed(administrator, roles)
    lines = ["TAE command guide", "Only you can see this guide."]

    def add(group, visible):
        for command in group.commands:
            if administrator or command.name in visible:
                for child in getattr(command,"commands",None) or [command]:
                    prefix = group.name if child is command else group.name + " " + command.name
                    lines.append(f"`/{prefix} {child.name}` - {child.description}")

    add(public,{c.name for c in public.commands})
    if trainer:
        lines.append("Staff commands")
        add(staff,{"dashboard","training"})
    if maintenance is not None:
        visible = {"roster-sync"} if trainer else set()
        if personnel_policy.LEADER in roles or staff_dashboard.RECRUITER in roles:
            visible.add("dashboard")
        if administrator or visible:
            lines.append("Setup & Recovery: routine approvals use buttons.")
            add(maintenance,visible)
    page = ""
    pages = []
    for line in lines:
        if len(page) + len(line) + 1 > 1900:
            pages.append(page)
            page = ""
        page += line + "\n"
    if page:
        pages.append(page)
    return pages


def validate_token(value):
    # Reject paste artifacts instead of silently modifying a secret credential.
    value = value.strip(" ")
    if not value:
        raise ValueError("A bot token is required.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise ValueError("The token contains whitespace, a control character or another invalid character. Copy only the token again using the Developer Portal Copy button; do not include quotes or a Bot prefix.")
    return value


def pending_entry(row, display_name=None, username=None):
    discord_id, steam_id, submitted = row
    identity = f"{display_name} (@{username})" if display_name and username else "Member lookup unavailable"
    return f"Member: {identity}\nDiscord ID: {discord_id}\nSteamID64: {steam_id}\nSubmitted UTC: {submitted}"


def pending_pages(blocks, limit=1900):
    page = "Pending account-link requests:\n"
    for block in blocks:
        if len(page) + len(block) + 2 > limit:
            yield page
            page = "Pending requests (continued):\n"
        page += "\n" + block + "\n"
    yield page


def scheduled_preview_slot(now):
    eastern = now + dt.timedelta(hours=eastern_offset(now))
    if eastern.weekday() != 5:
        return None
    if eastern.hour == 16:
        return eastern.date(), "planning"
    if eastern.hour == 17:
        return eastern.date(), "recap-preview"
    return None


def build_client(discord, app_commands, store, guild_id, loa_channel_id=None, bot_spam_channel_id=None, allow_absence_posts=False, protected_rank_role_ids=(), enable_live_workflow=False, auto_from=None, sheets_credentials=None, enable_sheet_writes=False, applications_review_channel_id=None, enable_application_roles=False, enable_roster_scan=False, enable_auto_onboarding=False, enable_clan_training=False, enable_link_queue=False, enable_scheduled_recap=False, operation_planning_channel_id=None, enable_reserve=False, personnel_dir=None):
    guild = discord.Object(id=guild_id)

    class Client(discord.Client):
        def __init__(self):
            # Only LOA processing needs message events/content; slash-only mode does not.
            intents = discord.Intents.none()
            intents.guilds = True
            intents.members = enable_roster_scan or bool(personnel_dir)
            intents.guild_messages = loa_channel_id is not None
            intents.message_content = loa_channel_id is not None
            super().__init__(intents=intents, allowed_mentions=discord.AllowedMentions.none())
            self.tree = app_commands.CommandTree(self)
            self.loa_lock = asyncio.Lock()
            self.automatic_task = None
            self.personnel_task = None
            self.preview_task = None
            self.link_task = None
            self.workshop_task = None
            self.status_task = None

        async def setup_hook(self):
            self.add_view(ticket_open_view())
            self.add_view(ticket_close_view())
            if enable_roster_scan and bot_spam_channel_id:
                self.add_dynamic_items(DepartureArchiveButton)
            self.add_view(transport.name_review_factory())
            self.add_view(self.personnel_review_factory())
            if enable_link_queue:
                self.add_view(link_review())
            if applications_review_channel_id:
                self.add_view(application_panel_class())
                self.add_view(self.application_review_view_factory())
            if loa_channel_id:
                channel = await self.fetch_channel(loa_channel_id)
                if not isinstance(channel, discord.TextChannel) or channel.guild.id != guild_id:
                    raise ValueError("LOA channel must be a text channel in the configured server.")
            if bot_spam_channel_id:
                channel = await self.fetch_channel(bot_spam_channel_id)
                if not isinstance(channel, discord.TextChannel) or channel.guild.id != guild_id:
                    raise ValueError("Bot-spam channel must be in the configured server.")
                transport.channels["recap-preview"] = channel
            if operation_planning_channel_id:
                channel = await self.fetch_channel(operation_planning_channel_id)
                if not isinstance(channel, discord.TextChannel) or channel.guild.id != guild_id:
                    raise ValueError("Operation-planning channel must be a text channel in the configured server.")
                transport.channels["planning"] = channel
            await self.tree.sync(guild=guild)
            if enable_live_workflow:
                import workshop_news
                import server_status
                self.status_task = asyncio.create_task(server_status.watch(
                    self, guild_id, promotions.ANNOUNCEMENTS_CHANNEL))
                self.workshop_task = asyncio.create_task(workshop_news.watch(
                    self, store.path, guild_id, promotions.ANNOUNCEMENTS_CHANNEL))
            if personnel_dir:
                self.personnel_task = asyncio.create_task(self.export_personnel())
            print("Attendance commands registered for the configured server. " + ("LIVE workflow enabled." if enable_live_workflow else "PREVIEW mode."), flush=True)
            if enable_live_workflow and auto_from:
                self.automatic_task = asyncio.create_task(self.automatic_operations())
                if enable_scheduled_recap or operation_planning_channel_id:
                    self.preview_task = asyncio.create_task(self.automatic_previews())
            if enable_link_queue:
                self.link_task = asyncio.create_task(link_poll())

        async def export_personnel(self):
            from export_specializations import publish_snapshot, cache_gear_roles, gear_roles
            failed = False
            while True:
                try:
                    await self.wait_until_ready()
                    guild = self.get_guild(guild_id)
                    if guild is None:
                        raise RuntimeError("Personnel guild not available")
                    if not guild.chunked:
                        await guild.chunk(cache=True)
                    roles = {str(m.id):gear_roles({r.id for r in m.roles})
                             for m in guild.members if not m.bot}
                    if not roles:
                        raise RuntimeError("Discord roster unavailable")
                    await asyncio.to_thread(cache_gear_roles,store.path,guild_id,roles)
                    changed = await asyncio.to_thread(publish_snapshot,store.path,guild_id,personnel_dir)
                    if changed or failed:
                        print("TAE personnel snapshot current.", flush=True)
                    failed = False
                except Exception as error:
                    if not failed:
                        print(f"Personnel export failed ({type(error).__name__}); keeping last snapshot. Check mapping, database and output permissions.",flush=True)
                    failed = True
                await asyncio.sleep(30)

        async def on_raw_member_remove(self, payload):
            if not enable_roster_scan or not bot_spam_channel_id or payload.guild_id != guild_id:
                return
            name = await asyncio.to_thread(
                store.run, lambda db: membership.active_departure_name(db, payload.user.id))
            channel = transport.channels.get("recap-preview")
            if channel is None:
                return
            if name is None:
                escaped = discord.utils.escape_markdown(str(payload.user))
                await channel.send(
                    f"**Member left Discord:** {escaped}.",
                    allowed_mentions=discord.AllowedMentions.none())
                return
            view = discord.ui.View(timeout=None)
            view.add_item(DepartureArchiveButton(payload.user.id))
            escaped = discord.utils.escape_markdown(name)
            await channel.send(
                f"**Member left Discord:** {escaped}. Admins can archive their attendance record and mapped Sheet entry below.",
                view=view, allowed_mentions=discord.AllowedMentions.none())

        async def on_ready(self):
            print("Attendance bot connected. " + ("LIVE workflow enabled. " if enable_live_workflow else "Automatic promotions disabled. ")
                  + ("Sheet writes ENABLED." if enable_sheet_writes else "Sheet writes disabled."), flush=True)
            if loa_channel_id:
                print("LOA listening enabled for the configured channel only. Use loa-refresh for older posts; no automatic history scan.", flush=True)

        async def close(self):
            if self.link_task:
                self.link_task.cancel()
                try:
                    await self.link_task
                except asyncio.CancelledError:
                    pass
            for task in (self.automatic_task, self.preview_task, self.personnel_task, self.workshop_task, self.status_task):
                if task:
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
            await super().close()

        async def automatic_previews(self):
            await self.wait_until_ready()
            while not self.is_closed():
                now = dt.datetime.now(dt.timezone.utc)
                slot = scheduled_preview_slot(now)
                if slot:
                    day, kind = slot
                    if day >= auto_from and (operation_planning_channel_id if kind == "planning" else enable_scheduled_recap):
                        try:
                            await workflow.scheduled_preview(kind, day, now)
                        except Exception as error:
                            print(f"Scheduled {kind} failed for {day} ({type(error).__name__}); check channel permissions and workflow-status.", flush=True)
                await asyncio.sleep(60)

        async def automatic_operations(self):
            await self.wait_until_ready()
            reported = set()
            while not self.is_closed():
                try:
                    now = dt.datetime.now(dt.timezone.utc)
                    dates = await asyncio.to_thread(store.run, lambda db: db.execute("SELECT DISTINCT substr(utc,1,10) FROM events").fetchall())
                    candidates = set()
                    for (stamp,) in dates:
                        day = dt.date.fromisoformat(stamp)
                        for local_day in (day, day - dt.timedelta(days=1)):
                            if max(auto_from, now.date() - dt.timedelta(days=7)) <= local_day <= now.date():
                                candidates.add(local_day)
                    for day in sorted(candidates):
                        sessions = await workflow.db(lambda db: finalization.automatic_sessions(db, guild_id, day, now))
                        for key in sessions:
                            try:
                                await workflow.run(day, key.split(":")[1])
                            except finalization.ReviewRequired as error:
                                session_label = "Main operation" if key.endswith(":main") else "Fun operation"
                                await workflow.send_once("recap", f"{key}:held",
                                    f"{key} needs staff review: {error} No attendance credits awarded yet. "
                                    f"Run /tae-admin dashboard > Operations > Recap with day: {day} and session: {session_label}. "
                                    "For pending LOAs, run /tae-admin dashboard > Leave of absence > LOA List.")
                            except Exception:
                                if key not in reported:
                                    print(f"Automatic finalization held for {key}; use workflow-status/preview and resolve evidence, LOAs or permissions.", flush=True)
                                    reported.add(key)
                    if enable_reserve:
                        await automatic_reserve(now, reported)
                except Exception:
                    print("Automatic operation check failed; no blind retry of reserved external actions.", flush=True)
                await asyncio.sleep(300)

        async def process_loa(self, channel_id, message_id, tracked_only=False):
            if not loa_channel_id or channel_id != loa_channel_id:
                return "LOA listener is disabled or this is a different channel."
            # Fetch the latest version rather than trusting an old queued edit payload.
            async with self.loa_lock:
                if tracked_only and not await asyncio.to_thread(store.run, lambda db: db.execute(
                        "SELECT 1 FROM loa_messages WHERE message_id=? AND guild_id=? AND channel_id=?",
                        (str(message_id), str(guild_id), str(channel_id))).fetchone()):
                    return "Untracked older post; use loa-refresh to import it explicitly."
                try:
                    channel = await self.fetch_channel(channel_id)
                    message = await channel.fetch_message(message_id)
                    if not message.guild or message.guild.id != guild_id or message.author.bot:
                        return "Not a member LOA in the configured server."
                    outcome = await asyncio.to_thread(store.run, lambda db: loa.save(
                        db, message.id, guild_id, channel_id, message.author.id, message.content, message.created_at))
                    if not outcome:
                        return "Already current, or no LOA fields found."
                    text = loa.acknowledgement(outcome)
                    try:
                        await channel.send(text, allowed_mentions=discord.AllowedMentions.none())
                    except discord.HTTPException:
                        print("LOA saved but its channel acknowledgement failed; use loa-list to review.", flush=True)
                    return text
                except discord.NotFound:
                    await asyncio.to_thread(store.run, lambda db: loa.cancel(db, message_id))
                    return "Source message no longer exists; any stored LOA was cancelled."

        async def on_message(self, message):
            if not message.author.bot and message.channel.id == loa_channel_id:
                await self.safe_loa(message.channel.id, message.id)

        async def safe_loa(self, channel_id, message_id, tracked_only=False):
            try:
                await self.process_loa(channel_id, message_id, tracked_only)
            except Exception:
                print("LOA processing failed; staff should refresh/review the source post. No exception contents or reasons printed.", flush=True)

        async def on_raw_message_edit(self, payload):
            if payload.guild_id == guild_id and payload.channel_id == loa_channel_id and "content" in payload.data:
                await self.safe_loa(payload.channel_id, payload.message_id, tracked_only=True)

        async def on_raw_message_delete(self, payload):
            if payload.guild_id == guild_id and payload.channel_id == loa_channel_id:
                async with self.loa_lock:
                    await asyncio.to_thread(store.run, lambda db: loa.cancel(db, payload.message_id))

        async def on_raw_bulk_message_delete(self, payload):
            if payload.guild_id == guild_id and payload.channel_id == loa_channel_id:
                async with self.loa_lock:
                    for message_id in payload.message_ids:
                        await asyncio.to_thread(store.run, lambda db: loa.cancel(db, message_id))

    client = Client()
    transport = Transport(discord, client, guild_id, bot_spam_channel_id, protected_rank_role_ids)
    workflow = finalization.Workflow(store, transport, guild_id, enable_live_workflow, protected_rank_role_ids)
    transport.name_review_factory = name_review.panel_factory(discord, workflow)
    workflow.automatic_absence_alerts = allow_absence_posts
    sheet_lock = threading.Lock()

    def sheet_action(callback, writable=False):
        if not sheets_credentials:
            raise ValueError("Google integration is disabled; supply --sheets-credentials on startup.")
        if writable and not enable_sheet_writes:
            raise ValueError("Sheet writes disabled. Use sheets sync without confirmation; do not change Viewer access yet.")
        with sheet_lock, sheets_sync.Google(sheets_credentials, writable=writable) as google:
            return store.run(lambda db: callback(db, google))

    if enable_sheet_writes:
        async def export_after_operation():
            return await sync_feedback.run_step('Discord name lookup', export_with_names)

        async def export_with_names():
            people = await workflow.db(lambda db: db.execute('SELECT discord_id FROM members WHERE active=1').fetchall())
            names = {}
            for (who,) in people:
                names[who] = (await transport.member(who))['nickname']
            step = sync_feedback.run_step
            await step('Sheet names', lambda: asyncio.to_thread(sheet_action, lambda db, google: sheets_sync.refresh_names(db, google, names), True))
            result = await step('Attendance export', lambda: asyncio.to_thread(sheet_action, lambda db, google: sheets_sync.export(db, google, guild_id, enabled=True), True))
            if enable_roster_scan:
                await step('Clan grouping', refresh_clans)
                if enable_clan_training:
                    await step('Unit Roster', refresh_unit_roster)
                    result += ' Unit Roster refreshed.'
            return result
        workflow.sheet_export = export_after_operation

    async def refresh_unit_roster(*, specializations=False):
        server = client.get_guild(guild_id)
        if server is None:
            raise ValueError('Discord server unavailable; no roster cells overwritten.')
        roster = [{'id': str(member.id), 'name': member.display_name,
                   'roles': {role.id for role in member.roles}, 'bot': member.bot}
                  async for member in server.fetch_members(limit=None)]
        if not roster:
            raise ValueError('Empty Discord roster; no roster cells overwritten.')

        def refresh_roster(db, google):
            plans = personnel_sheets.prepare(db, google, guild_id, roster)
            kinds = {'training', 'training-archive'} if specializations else {'roster'}
            roster_plans = [plan for plan in plans if plan['kind'] in kinds]
            if not roster_plans:
                return "Unit Roster left untouched pending clan layout mapping."
            return personnel_sheets.apply(db, google, roster_plans)

        return await asyncio.to_thread(sheet_action, refresh_roster, True)

    async def refresh_clans():
        server = client.get_guild(guild_id)
        if not enable_roster_scan or server is None:
            raise ValueError("Clan refresh requires --enable-roster-scan and Server Members Intent.")
        members = {}
        async for member in server.fetch_members(limit=None):
            if not member.bot:
                members[str(member.id)] = [role.id for role in member.roles]
        if not members:
            raise ValueError("Empty Discord roster; clan mappings were not replaced.")
        return await asyncio.to_thread(sheet_action,lambda db,google: clan_tracker.sync(db,google,members),True)

    class AttendanceGroup(app_commands.Group):
        async def interaction_check(self, interaction):
            try:
                authorize(interaction.guild_id, guild_id)
            except PermissionError:
                raise app_commands.CheckFailure("Wrong Discord server or private message.")
            return True

    public = AttendanceGroup(name="tae", description="Submit an account link or view your attendance preview", guild_only=True)
    # Trainers need this root without Administrator; individual handlers enforce authorization.
    staff = AttendanceGroup(name="tae-admin", description="Staff help, health, member attendance and authorized training tools", guild_only=True)
    if enable_reserve:
        from reserve_preview import RESERVE_ROLE, preview as reserve_preview
        assignment_ids = {personnel_policy.FREELANCER, personnel_policy.LEADER, personnel_policy.SECOND,
                          *(clan["role"] for clan in personnel_policy.CLANS.values())}


        async def reserve_notice(member, message):
            name = discord.utils.escape_markdown(member.display_name)
            try:
                await transport.channels["planning"].send(
                    f"**Reserve:** {name} {message}", allowed_mentions=discord.AllowedMentions.none())
            except (discord.HTTPException, KeyError):
                return " Leadership notice failed; notify staff manually."
            return ""

        async def reserve_transfer(member, entering):
            async with workflow.lock:
                member = await member.guild.fetch_member(member.id)
                roles = {role.id: role for role in member.roles}
                rank_ids = {rank["role"] for rank in promotions.RANKS}
                ranks = rank_ids & roles.keys()
                record = await asyncio.to_thread(store.run, lambda db: membership.reserve_record(db, member.id))
                if entering:
                    if record or len(ranks) != 1 or promotions.is_protected(
                            member.id, member.display_name, roles, protected_role_ids=protected_rank_role_ids):
                        raise ValueError("An active member with one eligible rank role is required.")
                    active = await asyncio.to_thread(store.run, lambda db: membership.active_departure_name(db, member.id))
                    if active is None:
                        raise ValueError("An active linked attendance record is required.")
                    rank = next(iter(ranks))
                    remove = assignment_ids | rank_ids
                    add = {RESERVE_ROLE}
                else:
                    if record is None:
                        raise ValueError("No Reserve record found.")
                    rank = record[0]
                    remove = assignment_ids | rank_ids | {RESERVE_ROLE}
                    add = {personnel_policy.FREELANCER, rank}
                original = [role for role in member.roles if not role.is_default()]
                wanted = {role.id: role for role in original if role.id not in remove}
                for role_id in add:
                    role = member.guild.get_role(role_id)
                    if role is None:
                        raise ValueError("A required Discord role is missing.")
                    wanted[role_id] = role
                await member.edit(roles=list(wanted.values()), reason="TAE Reserve transfer")
                try:
                    now = dt.datetime.now(dt.timezone.utc)
                    eastern_day = (now + dt.timedelta(hours=eastern_offset(now))).date()
                    resume = None if entering else (eastern_day + dt.timedelta(days=1)).isoformat()
                    await asyncio.to_thread(store.run, lambda db: membership.set_reserve(db, member.id, rank, resume))
                except Exception:
                    await member.edit(roles=original, reason="Restore roles after failed Reserve transfer")
                    raise
            suffix = await reserve_notice(member, "moved to Reserve." if entering else "returned as a Freelancer.")
            try:
                await refresh_unit_roster(specializations=True)
            except Exception:
                suffix += " Specialization Sheet refresh was not confirmed; check the sheet sync before retrying."
            return ("Moved to Reserve." if entering else "Returned as a Freelancer.") + suffix

        async def reserve_reply(interaction, member, entering):
            await interaction.response.defer(ephemeral=True)
            try:
                result = await reserve_transfer(member, entering)
            except ValueError as error:
                result = str(error)
            except discord.HTTPException:
                result = "Discord could not confirm the role change. Staff should check the roles before retrying."
            await interaction.followup.send(result, ephemeral=True)

        async def automatic_reserve(now, reported):
            def latest_operation(db):
                return db.execute(
                    "SELECT max(operation) FROM finalized_operations WHERE guild_id=? AND operation LIKE '%:main'",
                    (str(guild_id),)).fetchone()[0]

            server = client.get_guild(guild_id)
            if server is None:
                return
            members = {str(member.id): member async for member in server.fetch_members(limit=None) if not member.bot}
            for member in members.values():
                roles = {role.id for role in member.roles}
                if RESERVE_ROLE not in roles or not roles & assignment_ids:
                    continue
                try:
                    async with workflow.lock:
                        current = await server.fetch_member(member.id)
                        if any(role.id == RESERVE_ROLE for role in current.roles):
                            remove = [role for role in current.roles if role.id in assignment_ids]
                            if remove:
                                await current.remove_roles(*remove, reason="Reserve excludes active clan and Freelancer roles")
                except discord.HTTPException as error:
                    print(f"Reserve role cleanup held for {member.id}: {type(error).__name__}; check Discord permissions.", flush=True)

            operation = await asyncio.to_thread(store.run, latest_operation)
            if not operation or operation[:10] < auto_from.isoformat():
                return

            def eligible(db):
                active = {uid for (uid,) in db.execute(
                    "SELECT m.discord_id FROM members m WHERE m.active=1 AND m.discord_id IS NOT NULL "
                    "AND (SELECT count(*) FROM operation_credits c WHERE c.guild_id=? AND c.steam_id=m.steam_id "
                    "AND c.operation LIKE '%:main' AND substr(c.operation,1,10)>=m.tracking_since "
                    "AND c.status='missed')>=4", (str(guild_id),))}
                snapshot = [(uid, member.display_name, [role.id for role in member.roles])
                            for uid, member in members.items() if uid in active]
                return reserve_preview(db, guild_id, snapshot)

            for uid, _, _ in await asyncio.to_thread(store.run, eligible):
                attempt = ("reserve", operation, uid)
                if attempt in reported:
                    continue
                reported.add(attempt)
                try:
                    result = await reserve_transfer(members[uid], True)
                    print(f"Automatic Reserve for {uid}: {result}", flush=True)
                except Exception as error:
                    print(f"Automatic Reserve held for {uid}: {type(error).__name__}; check roles and attendance.", flush=True)

        @public.command(name="reserve", description="Move to Reserve immediately or request a return as Freelancer")
        @app_commands.choices(action=[app_commands.Choice(name="Enter Reserve immediately",value="enter"),
                                    app_commands.Choice(name="Request return to Freelancer",value="return")])
        async def reserve_action(interaction: discord.Interaction, action: str):
            if action == "enter":
                return await reserve_reply(interaction, interaction.user, True)
            if action != "return":
                return await interaction.response.send_message("Invalid Reserve action.",ephemeral=True)
            await interaction.response.defer(ephemeral=True)
            member = interaction.user
            requested = await asyncio.to_thread(store.run, lambda db: membership.request_reserve_return(db, member.id))
            if requested:
                suffix = await reserve_notice(member, f"requested a return (ID {member.id}). Use /tae-admin dashboard > Personnel > Reserve transfer or return > Approve return to Freelancer.")
                result = "Return requested. You will stay in Reserve until staff approve." + suffix
            else:
                result = "No new request filed: you are not in Reserve or already have a pending request."
            await interaction.followup.send(result, ephemeral=True)

        @app_commands.command(name="tae-reserve-admin", description="Move a member into Reserve or approve their return")
        @app_commands.checks.has_permissions(administrator=True)
        async def reserve_admin(interaction: discord.Interaction, member: discord.Member, enter: bool):
            if interaction.guild_id != guild_id:
                return
            await reserve_reply(interaction, member, enter)

    async def onboard_application(application_id, discord_id, answers):
        member = await client.get_guild(guild_id).fetch_member(int(discord_id))
        result = await asyncio.to_thread(sheet_action, lambda db, google: onboarding.enroll(
            db, google, application_id, discord_id, member.display_name, answers), True)
        if enable_roster_scan:
            try:
                await refresh_clans()
            except Exception:
                result += " Clan display refresh pending; run /tae-maintenance sheets sync confirm:True after checking Discord access."
            if enable_clan_training:
                try:
                    await sync_feedback.run_step('Unit Roster', refresh_unit_roster)
                    result += ' Unit Roster refreshed.'
                except Exception:
                    result += ' Unit Roster refresh pending. Run /tae-maintenance roster-sync to preview; do not repeat acceptance.'
        return result

    ticket_open_view, ticket_close_view, ticket_panel = ticket_ui.configure(discord, app_commands, client, guild_id)
    application_panel_class = application_ui.configure(discord, app_commands, client, store, guild_id, staff, applications_review_channel_id, enable_application_roles,
        onboard_application if enable_auto_onboarding else None)
    personnel_ui.configure(discord,app_commands,client,store,guild_id,public,sheet_action,enable_clan_training,refresh_clans,enable_reserve,protected_rank_role_ids)
    if enable_link_queue:
        link_review,link_poll = link_queue_ui.configure(discord,client,store,guild_id,
            applications_review_channel_id,sheet_action,refresh_clans)

    async def execute(interaction, callback, *args):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            text = await asyncio.to_thread(callback, *args)
        except ValueError as error:
            text = str(error)
        except sqlite3.IntegrityError:
            text = "Account-link conflict. Nothing was overwritten. Check the existing roster link."
        except Exception:
            # Never send traceback/database paths or secrets to a Discord channel.
            print("Attendance command failed; inspect local configuration/database availability.", flush=True)
            text = "Command failed. Ask staff to check the bot and database. No external updates were made."
        text = discord.utils.escape_mentions(discord.utils.escape_markdown(str(text)))
        await interaction.followup.send(text[:1950], ephemeral=True,
                                        allowed_mentions=discord.AllowedMentions.none())

    @public.command(name="help", description="Privately show member commands and the staff tools available to your roles")
    @app_commands.checks.cooldown(1, 10, key=lambda interaction: interaction.user.id)
    async def help_command(interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        member = await interaction.guild.fetch_member(interaction.user.id)
        pages = command_help(public, staff, member.guild_permissions.administrator,
                             {role.id for role in member.roles}, maintenance)
        for page in pages:
            await interaction.followup.send(page, ephemeral=True,
                                            allowed_mentions=discord.AllowedMentions.none())


    @public.command(name="register", description="Submit your SteamID64/profile link for staff approval")
    @app_commands.checks.cooldown(1, 60, key=lambda interaction: interaction.user.id)
    async def register(interaction: discord.Interaction, steam: str):
        await execute(interaction, store.request, str(interaction.user.id), steam)

    @public.command(name="status", description="Privately check attendance, rank and certifications")
    @app_commands.checks.cooldown(1, 10, key=lambda interaction: interaction.user.id)
    async def status(interaction: discord.Interaction):
        await show_member(interaction, interaction.user)

    @staff.command(name="pending", description="Show up to 20 pending account links for staff verification")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.checks.cooldown(1, 15, key=lambda interaction: interaction.user.id)
    async def pending(interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            rows = await asyncio.to_thread(store.pending)
        except sqlite3.Error:
            await interaction.followup.send("Unable to read pending requests; check the local database.", ephemeral=True)
            return
        if not rows:
            await interaction.followup.send("No pending requests.", ephemeral=True)
            return
        blocks = []
        for row in rows:
            try:
                # REST lookup works without enabling the privileged Server Members intent.
                member = await interaction.guild.fetch_member(int(row[0]))
                block = pending_entry(row, member.display_name, member.name)
            except discord.HTTPException:
                block = pending_entry(row)
            blocks.append(discord.utils.escape_mentions(discord.utils.escape_markdown(block)))
        for page in pending_pages(blocks):
            await interaction.followup.send(page, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="approve", description="Approve a verified pending link with starting ops and counting date")
    @app_commands.checks.has_permissions(administrator=True)
    async def approve(interaction: discord.Interaction, member: discord.Member, name: str,
                      since: str, baseline: app_commands.Range[int, 0], joined: str = None):
        if member.bot:
            await interaction.response.send_message("Bot accounts cannot receive attendance.", ephemeral=True)
            return
        await execute(interaction, store.approve, str(interaction.user.id), str(member.id), name, since, baseline, joined)

    @staff.command(name="reject", description="Reject a pending link without changing existing member links")
    @app_commands.checks.has_permissions(administrator=True)
    async def reject(interaction: discord.Interaction, member: discord.Member):
        await execute(interaction, store.reject, str(interaction.user.id), str(member.id))

    @staff.command(name="member", description="Privately inspect one member's attendance preview")
    @app_commands.checks.has_permissions(administrator=True)
    async def member_status(interaction: discord.Interaction, member: discord.Member):
        await show_member(interaction, member)

    @staff.command(name="health", description="Show collector evidence counts and pending link count")
    @app_commands.checks.has_permissions(administrator=True)
    async def health(interaction: discord.Interaction):
        await execute(interaction, store.health)

    @staff.command(name="loa-refresh", description="Read or refresh one existing LOA post by its message ID")
    @app_commands.checks.has_permissions(administrator=True)
    async def loa_refresh(interaction: discord.Interaction, message_id: str):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            if not re.fullmatch(r"[0-9]{17,20}", message_id):
                raise ValueError("Use Copy Message ID on the LOA source post.")
            text = await client.process_loa(loa_channel_id, int(message_id))
        except (ValueError, discord.HTTPException, sqlite3.Error):
            text = "Unable to refresh LOA. Check message ID, channel configuration, Message Content intent and Read Message History permission."
        await interaction.followup.send(text[:1950], ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="loa-list", description="List stored LOAs; filter by pending status or operation date")
    @app_commands.checks.has_permissions(administrator=True)
    async def loa_list(interaction: discord.Interaction, pending_only: bool = False, day: str = None, page: int = 1):
        def display():
            if not 1 <= page <= 100000:
                raise ValueError("Page must be between 1 and 100000.")
            date = parse_date(day) if day is not None else None
            rows = store.run(lambda db: loa.list_entries(db, guild_id, pending_only, date, 11, (page - 1) * 10))
            if not rows:
                return "No matching LOAs on this page."
            lines = [f"LOAs (page {page}): message ID | member ID | start | end | status"]
            lines.extend(" | ".join(str(field or "?") for field in row) for row in rows[:10])
            if len(rows) > 10:
                filters = f" day:{date.isoformat()}" if date else " pending_only:True" if pending_only else ""
                lines.append(f"Next page: /tae-admin dashboard > Leave of absence > LOA List{filters} page:{page + 1}")
            return "\n".join(lines)
        await execute(interaction, display)

    @staff.command(name="loa-review", description="Accept or reject a pending, completely parsed LOA")
    @app_commands.checks.has_permissions(administrator=True)
    async def loa_review(interaction: discord.Interaction, message_id: str, accept: bool):
        def review():
            if not re.fullmatch(r"[0-9]{17,20}", message_id):
                raise ValueError("Use the source post's numeric message ID.")
            return store.run(lambda db: loa.review(db, interaction.user.id, message_id, accept))
        await execute(interaction, review)

    @staff.command(name="missed", description="Privately preview consecutive unexcused misses; never posts an alert")
    @app_commands.checks.has_permissions(administrator=True)
    async def missed(interaction: discord.Interaction, member: discord.Member = None):
        def display():
            data = store.run(absence.preview)
            if member:
                data["members"] = [row for row in data["members"] if row["discord_id"] == str(member.id)]
            return absence.format_preview(data)
        await execute(interaction, display)

    @staff.command(name="absence-post", description="Staff-confirmed alert after reviewing LOA history; disabled by default")
    @app_commands.checks.has_permissions(administrator=True)
    async def absence_post(interaction: discord.Interaction, member: discord.Member, reviewed_loa_history: bool):
        await interaction.response.defer(ephemeral=True, thinking=True)
        if not allow_absence_posts or not bot_spam_channel_id or not loa_channel_id:
            await interaction.followup.send("Posting disabled. Use /tae-admin dashboard > Operations > Missed operations for previews.", ephemeral=True)
            return
        if not reviewed_loa_history:
            await interaction.followup.send("Review relevant LOA posts, refresh missed edits/deletions and resolve pending entries first.", ephemeral=True)
            return
        current = None
        try:
            channel = await client.fetch_channel(bot_spam_channel_id)
            current = await asyncio.to_thread(store.run, lambda db: absence.reserve(db, guild_id, member.id))
            name = discord.utils.escape_mentions(discord.utils.escape_markdown(current["name"]))
            sent = await channel.send(f"Attendance check: {name} has missed {current['consecutive_misses']} consecutive operations without a recorded LOA. Staff follow-up requested.",
                                      allowed_mentions=discord.AllowedMentions.none())
            await asyncio.to_thread(store.run, lambda db: absence.finish(db, guild_id, member.id, current["episode"], sent.id))
            text = "Alert posted once in the configured bot-spam channel. No rank or Sheet changes."
        except ValueError as error:
            text = str(error)
        except Exception:
            if current:
                try:
                    await asyncio.to_thread(store.run, lambda db: absence.finish(db, guild_id, member.id, current["episode"]))
                except Exception:
                    pass
            text = "Posting failed or its result is uncertain. Check bot-spam and local receipts before retrying; reserved alerts are not automatically resent."
        await interaction.followup.send(text[:1950], ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="recap", description="Privately preview everyone recorded attending one scheduled operation")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.choices(session=[app_commands.Choice(name="Main operation", value="main"),
                                  app_commands.Choice(name="Fun operation", value="fun")])
    async def recap(interaction: discord.Interaction, day: str, session: str = "main"):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            date = parse_date(day)
            display_names = {}
            people = await workflow.db(lambda db: db.execute('SELECT discord_id FROM members WHERE active=1').fetchall())
            for (who,) in people:
                try:
                    display_names[who] = (await transport.member(who))['nickname']
                except Exception:
                    pass
            text = await asyncio.to_thread(store.run, lambda db: absence.recap_preview(db, date, session, display_names=display_names))
        except ValueError:
            await interaction.followup.send("Choose a scheduled date and matching operation. " + DATE_HELP, ephemeral=True)
            return
        except Exception:
            await interaction.followup.send("Unable to build recap; ask staff to check the local database.", ephemeral=True)
            return
        # A file preserves the entire roster instead of truncating larger groups.
        safe = discord.utils.escape_mentions(discord.utils.escape_markdown(text))
        if len(safe) <= 1900:
            await interaction.followup.send(safe, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
        else:
            await interaction.followup.send("Private recap preview attached; no public post or rank changes made.",
                file=discord.File(io.BytesIO(text.encode("utf-8")), filename=f"attendance-{date}-{session}.txt"), ephemeral=True,
                allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="promotion-preview", description="Inspect a proposed rank/nickname change without applying or announcing it")
    @app_commands.checks.has_permissions(administrator=True)
    async def promotion_preview(interaction: discord.Interaction, member: discord.Member):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            # Read current roles/nickname from Discord, not a potentially stale member cache.
            current = await interaction.guild.fetch_member(member.id)
            if current.bot or current.id == interaction.guild.owner_id:
                text = "Protected: bot accounts and the server owner are never automatically modified."
            else:
                result = await asyncio.to_thread(store.run, lambda db: promotions.plan(
                    db, current.id, current.display_name, [role.id for role in current.roles],
                    [role.name for role in current.roles], protected_rank_role_ids))
                text = promotions.format_plan(result)
        except Exception:
            text = "Unable to build promotion preview. Check roster link, current roles and evidence; no changes made."
        await interaction.followup.send(discord.utils.escape_mentions(discord.utils.escape_markdown(text))[:1950],
                                        ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    async def holiday(interaction, day, enabled):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            date = parse_date(day)
            changed = await workflow.db(lambda db: finalization.set_holiday(db, date, interaction.user.id, enabled))
            text = (f"{date} (Eastern) is marked as a holiday. Attendance earns credit, but nobody gets a miss."
                    if enabled else f"Holiday cleared for {date} (Eastern). Normal attendance processing can resume.")
            if enabled and changed:
                if not loa_channel_id:
                    text += " No LOA channel is configured; notify players manually."
                else:
                    try:
                        channel = await client.fetch_channel(loa_channel_id)
                        await channel.send(
                            f"Attendance holiday: {date} (Eastern). Attending counts for credit, but missing an operation won't count against you. "
                            "You do not need to submit an LOA for this date.",
                            allowed_mentions=discord.AllowedMentions.none())
                        text += f" Notice posted in <#{loa_channel_id}>."
                    except discord.HTTPException:
                        text += " The LOA notice could not be confirmed. Check the channel and notify players if needed."
        except ValueError as error:
            text = str(error)
        await interaction.followup.send(text, ephemeral=True)

    async def double_credit(interaction, day, session, enabled):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            date = parse_date(day)
            await workflow.db(lambda db: finalization.set_double_credit(db, date, session, interaction.user.id, enabled))
            text = f"{date} {session} (Eastern): qualifying attendees will earn {2 if enabled else 1} attendance credit(s)."
        except ValueError as error:
            text = str(error)
        await interaction.followup.send(text, ephemeral=True)

    @staff.command(name="op-credit", description="Schedule a one-time fun op or manage holidays and double credit")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.choices(
        action=[app_commands.Choice(name=label,value=key) for label,key in (
            ("Mark holiday","mark-holiday"), ("Clear holiday","clear-holiday"),
            ("Schedule fun op (7-10 PM Eastern)", "schedule-fun"), ("Cancel fun op", "cancel-fun"),
            ("Set double credit","set-double"), ("Clear double credit","clear-double"))],
        session=[app_commands.Choice(name="Main operation",value="main"), app_commands.Choice(name="Fun operation",value="fun")])
    async def op_credit(interaction: discord.Interaction, day: str, action: str, session: str = None):
        authorize(interaction.guild_id,guild_id)
        if action in {"schedule-fun","cancel-fun"} and session in {None, "fun"}:
            await interaction.response.defer(ephemeral=True, thinking=True)
            try:
                date = parse_date(day)
                enabled = action == "schedule-fun"
                await workflow.db(lambda db: finalization.set_fun_schedule(db, date, interaction.user.id, enabled))
                text = (f"Fun op scheduled for {date} only, 7-10 PM Eastern. Enable manual server logging for off-day ops."
                        if enabled else f"Canceled the {date} fun op and cleared its double credit.")
            except ValueError as error:
                text = str(error)
            await interaction.followup.send(text, ephemeral=True)
        elif action in {"mark-holiday","clear-holiday"} and session is None:
            await holiday(interaction,day,action == "mark-holiday")
        elif action in {"set-double","clear-double"} and session in {None,"main","fun"}:
            await double_credit(interaction,day,session or "main",action == "set-double")
        else:
            await interaction.response.send_message("Choose a matching action and session, or leave session blank.",ephemeral=True)

    @staff.command(name="finalize", description="LIVE opt-in: finalize a completed op, process promotions and post its recap")
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.choices(session=[app_commands.Choice(name="Main operation", value="main"), app_commands.Choice(name="Fun operation", value="fun")])
    async def finalize_op(interaction: discord.Interaction, day: str, session: str = "main", reviewed_evidence: bool = False):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            text = await workflow.run(parse_date(day), session, reviewed_evidence)
        except ValueError as error:
            text = str(error)
        except Exception:
            text = "Workflow stopped. Check workflow-status and Discord before retrying; uncertain changes/posts are never blindly repeated."
        await interaction.followup.send(text[:1950], ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="workflow-status", description="Inspect finalized ledger counts and uncertain external actions")
    @app_commands.checks.has_permissions(administrator=True)
    async def workflow_status(interaction: discord.Interaction):
        def display():
            def query(db):
                ops = db.execute("SELECT count(*) FROM finalized_operations WHERE guild_id=?", (str(guild_id),)).fetchone()[0]
                jobs = db.execute("SELECT discord_id,state FROM promotion_jobs WHERE guild_id=? AND state!='applied' LIMIT 10", (str(guild_id),)).fetchall()
                posts = db.execute("SELECT kind,post_key,state FROM workflow_posts WHERE guild_id=? AND state!='sent' LIMIT 10", (str(guild_id),)).fetchall()
                totals = finalization.ledger_totals(db, guild_id)
                return ops, jobs, posts, totals
            ops, jobs, posts, totals = store.run(query)
            lines = ["Live workflow: " + ("enabled" if enable_live_workflow else "disabled"), f"Finalized operations: {ops}",
                     "Uncertain/in-flight promotions: " + str(jobs), "Uncertain/in-flight posts: " + str(posts), "Ledger totals (first 8):"]
            lines += [f"{name}: {baseline} starting + {new} finalized = {baseline + new}" for _, name, baseline, new in totals[:8]]
            return "\n".join(lines)
        await execute(interaction, display)

    @staff.command(name="live-check", description="Read-only check of permissions, role hierarchy and announcement destinations")
    @app_commands.checks.has_permissions(administrator=True)
    async def live_check(interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            await transport.preflight()
            text = "Permission/hierarchy/channel checks passed. No roles, nicknames, attendance totals or public messages changed. Live mode still requires its explicit startup flag."
        except ValueError as error:
            text = str(error)
        except Exception:
            text = "Unable to read live configuration. Check bot permissions, role hierarchy and channel access. No changes made."
        await interaction.followup.send(text[:1950], ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="sheet-bind", description="Explicitly map a linked member to an existing tracker row; never writes the sheet")
    @app_commands.checks.has_permissions(administrator=True)
    async def sheet_bind(interaction: discord.Interaction, member: discord.Member, row: app_commands.Range[int, 2, 1000], exact_sheet_name: str):
        await execute(interaction, sheet_action, lambda db, google: sheets_sync.bind(db, google, member.id, row, exact_sheet_name, guild_id))

    async def sheet_preview(interaction):
        def display(db, google):
            plan = sheets_sync.prepare(db, google, guild_id)
            uncertain = db.execute("SELECT count(*) FROM sheet_exports WHERE state IN ('sending','uncertain')").fetchone()[0]
            return "SHEET PREVIEW - NO WRITES\n" + "\n".join(plan["description"][:12]) + f"\nHistory tab ready: {plan['history_ready']}. Unmapped linked members: {plan['unmapped']}. Proposed changed ranges: {len(plan['changes'])}. Export receipts needing review: {uncertain}."
        await execute(interaction, sheet_action, display)

    @staff.command(name="sheet-init", description="Explicit write opt-in: create only the separate Attendance last four tab")
    @app_commands.checks.has_permissions(administrator=True)
    async def sheet_init(interaction: discord.Interaction, confirm: bool):
        if not confirm:
            await interaction.response.send_message("No changes made.", ephemeral=True)
            return
        await execute(interaction, sheet_action, lambda db, google: google.create_history(), True)

    @staff.command(name="sheet-sync", description="Preview attendance changes by default; set confirm to True to export")
    @app_commands.checks.has_permissions(administrator=True)
    async def sheet_sync(interaction: discord.Interaction, confirm: bool = False):
        if not confirm:
            await sheet_preview(interaction)
            return
        await interaction.response.defer(ephemeral=True,thinking=True)
        try:
            if workflow.sheet_export is None:
                raise ValueError('Sheet writes disabled.')
            result = await workflow.sheet_export()
        except Exception as error:
            result = sync_feedback.instructions(error)
        await interaction.followup.send(result,ephemeral=True,allowed_mentions=discord.AllowedMentions.none())

    @staff.command(name="roster-check", description="Compare House Karr members and linked attendance without changing anything")
    @app_commands.checks.has_permissions(administrator=True)
    async def roster_check(interaction: discord.Interaction):
        authorize(interaction.guild_id, guild_id, interaction.user.guild_permissions.administrator, staff=True)
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            if not enable_roster_scan:
                raise ValueError("Enable Server Members Intent in the Developer Portal, then restart with --enable-roster-scan.")
            server = client.get_guild(guild_id)
            if server is None:
                raise ValueError("Configured server unavailable. No comparison performed.")
            roles = await server.fetch_roles()
            if not any(role.id == membership.HOUSE_KARR_ROLE for role in roles):
                raise ValueError("House Karr role was not found. No comparison performed.")
            snapshot = []
            async for member in server.fetch_members(limit=None):
                if not member.bot:
                    snapshot.append((member.id, f"{member.display_name} (@{member.name})", [role.id for role in member.roles]))
            if not snapshot:
                raise ValueError("Empty member list; refusing to label anyone as departed.")
            result = await asyncio.to_thread(store.run, lambda db: membership.roster_report(db, snapshot))
            await interaction.followup.send("Roster check complete. Full private report attached. No changes made.",
                file=discord.File(io.BytesIO(result.encode("utf-8")), filename="tae-roster-check.txt"), ephemeral=True)
            return
        except ValueError as error:
            message = str(error)
        except Exception:
            message = "Could not fetch the complete roster. Check Server Members Intent and bot access. No comparison or changes made."
        await interaction.followup.send(message, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    class DepartureArchiveButton(discord.ui.DynamicItem[discord.ui.Button],
                                 template=r"tae:departure:archive:(?P<member>[0-9]{17,20})"):
        def __init__(self, member):
            self.member = int(member)
            super().__init__(discord.ui.Button(label="Archive member", style=discord.ButtonStyle.secondary,
                                               custom_id=f"tae:departure:archive:{self.member}"))

        @classmethod
        async def from_custom_id(cls, interaction, item, match):
            return cls(match["member"])

        async def callback(self, interaction):
            if (interaction.guild_id != guild_id or interaction.channel_id != bot_spam_channel_id or
                    not interaction.permissions.administrator):
                await interaction.response.send_message("Only server admins can archive a member.", ephemeral=True)
                return
            await interaction.response.defer(ephemeral=True, thinking=True)
            try:
                await interaction.guild.fetch_member(self.member)
            except discord.NotFound:
                text = await archive_member_result(str(self.member), interaction.user.id, True)
            except discord.HTTPException:
                text = "Discord membership could not be verified. Nothing was archived."
            else:
                text = "This member is back in Discord. Nothing was archived."
            await interaction.followup.send(discord.utils.escape_markdown(text)[:1950], ephemeral=True,
                                            allowed_mentions=discord.AllowedMentions.none())

    async def archive_member_result(target, actor, update_sheet):
        async with workflow.lock:
            try:
                payload = await asyncio.to_thread(store.run, lambda db: membership.archive(db, guild_id, target, actor))
                text = f"{payload['name']} archived locally. Future attendance, promotions, exports and absence checks disabled; history and Discord roles preserved."
                if update_sheet:
                    try:
                        result = await asyncio.to_thread(sheet_action, lambda db, google: membership.export_archive(db, google, guild_id, target), True)
                        text += " " + result
                    except Exception:
                        text += " Sheet archive was not confirmed. Local deactivation is complete; inspect configuration/row binding and archive receipt before retrying. ORBAT remains manual."
                return text
            except ValueError as error:
                return str(error)
            except Exception:
                return "Archive failed; inspect local records. No Discord roles were changed."

    @staff.command(name="archive-member", description="Deactivate attendance and preserve history; optionally move the mapped tracker entry")
    @app_commands.checks.has_permissions(administrator=True)
    async def archive_member(interaction: discord.Interaction, confirm: bool, member: discord.Member = None, discord_id: str = None, update_sheet: bool = True):
        if not confirm:
            await interaction.response.send_message("No changes made.",ephemeral=True)
            return
        if (member is None) == (discord_id is None):
            await interaction.response.send_message("Choose either a member OR their Discord ID (for someone who already left).",ephemeral=True)
            return
        target = str(member.id) if member else discord_id
        if not re.fullmatch(r"[0-9]{17,20}",target):
            await interaction.response.send_message("Use the numeric Discord user ID, not a username.",ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True,thinking=True)
        text = await archive_member_result(target, interaction.user.id, update_sheet)
        await interaction.followup.send(discord.utils.escape_mentions(discord.utils.escape_markdown(text))[:1950],ephemeral=True,allowed_mentions=discord.AllowedMentions.none())

    @client.tree.error
    async def command_error(interaction, error):
        text = "You do not have permission to use this command. Training allows authorized trainers; clan reviews allow the destination clan's leader; application reviews allow Recruitment Officers. Other recovery tools require Administrator."
        if isinstance(error, app_commands.CommandOnCooldown):
            text = "Please wait briefly before repeating that command."
        if interaction.response.is_done():
            await interaction.followup.send(text, ephemeral=True)
        else:
            await interaction.response.send_message(text, ephemeral=True)

    faction_heading = "**Faction Relations**"
    faction_standings = (
        "Faction standings with House Karr apply across all worlds. Civilian attitudes are listed separately by location.\n\n"
        "### Faction Standings\n"
        "- **Friendly:** Black Spire Cartel\n"
        "- **Neutral:** Imperial Remnant, New Republic, Bounty Guild, Hutt Cartel, Senator Bonteri\n"
        "- **Strained:** Mining Guild\n"
        "- **Hostile:** Jinata Security\n"
        "- **Defeated:** Nihil, effectively destroyed and no longer operating on Lok\n\n"
        "### Local Conditions\n"
        "- **Sullust:** House Karr's home. Local civilians are **friendly**.\n"
        "- **Tatooine:** Local civilians are **tolerant**.\n"
        "- **Onderon:** Civilian standing is unknown.\n"
        "- **Setron:** New Republic territory. House Karr previously fought Republic forces here; current relations are neutral.\n"
        "- **Lok:** Current authority is unconfirmed. Thrawn's forces helped recover the *Kandosii*, but that cooperation was limited to the operation.\n"
        "- **Kholo:** Controlled by the Mining Guild. Civilian standing is unknown.\n"
        "- **Endor's Forest Moon:** Independent Ewok communities have had no formal contact with House Karr. During *Second Echo*, "
        "House Karr dismantled a camp run by slavers posing as Mandalorians. Their employer remains unknown."
    )

    about_us_sections = {
        "The Ashen Enclave | House Karr": "1582584598192197824",
        faction_heading[2:-2]: "1582584599496761417",
        "Custom Gear": "1582584600893325404",
        "Clans & Freelancers": "1582584603024298005",
        "Training & Specializations": "1582584603963686925",
    }
    clans_about_text = (
        "Clans are small teams within House Karr. Joining one is optional: Freelancers are welcome to play with the unit.\n\n"
        "To start a clan, bring **six players**, a Star Wars-friendly name, and a logo or crest to an Enclave Elder. "
        "Once formed, a clan must maintain **at least four active players**. Standard clans cap at **eight members**; "
        "Shyyyo Flight caps at **four**.\n\n"
        "**Clan base sets**\n"
        "Clans can request a shared color palette and choose from these models for their base set:\n"
        "- **Armor:** TGF Traditional, Medium, Battle, Recon, or LS Traditional\n"
        "- **Helmet:** TGF Traditional or LS Traditional"
    )

    class AboutUsEditor(discord.ui.Modal, title="Edit About Us Post"):
        def __init__(self, message, heading, body, separator):
            super().__init__(timeout=300, title=f"Edit {heading}")
            self.message = message
            self.heading, self.separator = heading, separator
            self.body = discord.ui.TextInput(
                label="Post text", style=discord.TextStyle.paragraph, default=body,
                max_length=2000-len("## ")-len(heading)-len(separator))
            self.add_item(self.body)

        async def on_submit(self, interaction):
            if interaction.guild_id != guild_id or not interaction.permissions.administrator:
                await interaction.response.send_message("Administrator permission required.",ephemeral=True)
                return
            await interaction.response.defer(ephemeral=True,thinking=True)
            text = str(self.body).strip()
            if not text:
                await interaction.followup.send("The post text cannot be blank.",ephemeral=True)
                return
            try:
                current = await self.message.channel.fetch_message(self.message.id)
                if current.content != self.message.content:
                    await interaction.followup.send("The post changed while you were editing. Reopen the editor.",ephemeral=True)
                    return
                await current.edit(content=f"## {self.heading}{self.separator}{text}",allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException:
                await interaction.followup.send("Could not confirm the edit. Check the post before retrying.",ephemeral=True)
                return
            await interaction.followup.send(f"Updated [{self.heading}]({current.jump_url}).",ephemeral=True)

    @app_commands.command(name="tae-post-about-us", description="Publish the House Karr About Us posts or edit one in place")
    @app_commands.default_permissions(administrator=True)
    @app_commands.checks.has_permissions(administrator=True)
    @app_commands.choices(section=[app_commands.Choice(name=name,value=name) for name in about_us_sections])
    async def post_about_us(interaction: discord.Interaction, channel: discord.TextChannel, confirm: bool = False,
                            message_id: str = None, section: str = None):
        if interaction.guild_id != guild_id or channel.guild.id != guild_id:
            await interaction.response.send_message("Choose a channel in the configured server.",ephemeral=True)
            return
        if section is not None:
            if message_id is not None or section not in about_us_sections:
                await interaction.response.send_message("Choose a section or enter a message ID, not both.",ephemeral=True)
                return
            message_id = about_us_sections[section]
        if message_id is not None:
            if not re.fullmatch(r"[0-9]{17,20}",message_id):
                await interaction.response.send_message("Paste the numeric message ID from the About Us post.",ephemeral=True)
                return
            try:
                message = await channel.fetch_message(int(message_id))
            except discord.HTTPException:
                await interaction.response.send_message("Could not find or read that message in the selected channel.",ephemeral=True)
                return
            heading, newline, body = message.content.partition("\n")
            if heading.startswith("## "):
                heading = heading[3:]
            elif heading.startswith("**") and heading.endswith("**"):
                heading = heading[2:-2]
            if (message.author.id != client.user.id or not newline or heading not in about_us_sections
                    or (section is not None and heading != section)):
                await interaction.response.send_message("Select an About Us post published by this bot.",ephemeral=True)
                return
            separator = "\n\n" if body.startswith("\n") else "\n"
            # A modal submission cannot directly open another Discord modal.
            view = discord.ui.View(timeout=300)
            button = discord.ui.Button(label="Open editor",style=discord.ButtonStyle.primary)

            async def open_editor(click, draft=body.lstrip("\n")):
                if click.guild_id != guild_id or click.user.id != interaction.user.id or not click.permissions.administrator:
                    return await click.response.send_message("Administrator permission required.",ephemeral=True)
                await click.response.send_modal(AboutUsEditor(message,heading,draft,separator))

            button.callback = open_editor
            view.add_item(button)
            templates = {
                "Training & Specializations": ("Preview current point system", personnel_ui.training_about_text()),
                "Clans & Freelancers": ("Preview clan base sets", clans_about_text),
            }
            if heading in templates:
                label, draft = templates[heading]
                async def preview_template(click):
                    await open_editor(click, draft)

                preview = discord.ui.Button(label=label)
                preview.callback = preview_template
                view.add_item(preview)
            await interaction.response.send_message(f"Edit **{heading}** in {channel.mention}.",view=view,ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True,thinking=True)
        posts = (
            "**The Ashen Enclave | House Karr**\n"
            "We're a Mandalorian Arma 3 unit set in the Star Wars galaxy, three years after the destruction of the second Death Star.\n\n"
            "House Karr brings together Mandalorians and their clans around the ideals of Jaster Mereel's True Mandalorians. "
            "Our enclave is based on Sullust, once a center of Imperial walker production. "
            "With Imperial remnants still active and the New Republic maintaining a military presence, House Karr must find its footing on Sullust.",
            f"{faction_heading}\n\n{faction_standings}",
            "**Custom Gear**\n"
            "Rank up to unlock the option to request custom gear:\n"
            "- **Mandalorian Apprentice:** Custom helmet\n"
            "- **Mandalorian:** Custom armor\n"
            "- **Mandalorian Veteran:** Custom backpack\n\n"
            f"See <#1477486340625924212> for rank requirements and <#{promotions.CUSTOM_ASSETS_CHANNEL}> to submit a request.",
            "**Clans & Freelancers**\n" + clans_about_text,
            "**Training & Specializations**\n" + personnel_ui.training_about_text(),
        )
        if not confirm:
            return await preview_about_updates(interaction, channel, posts)
        sent = 0
        try:
            for post in posts:
                heading, newline, body = post.partition("\n")
                await channel.send(f"## {heading[2:-2]}{newline}{body}",allowed_mentions=discord.AllowedMentions.none())
                sent += 1
        except discord.HTTPException:
            await interaction.followup.send(
                f"Confirmed {sent} of {len(posts)} posts in {channel.mention}. Check the channel before retrying to avoid duplicates.",
                ephemeral=True)
            return
        await interaction.followup.send(f"Posted all {len(posts)} About Us messages in {channel.mention}.",ephemeral=True)

    async def preview_about_updates(interaction, channel, posts):
        drafts = {}
        for post in posts:
            heading, _, body = post.partition("\n")
            drafts[heading[2:-2]] = f"## {heading[2:-2]}\n{body}"
        if drafts.keys() != about_us_sections.keys() or any(len(v) > 2000 for v in drafts.values()):
            return await interaction.followup.send("Invalid About Us templates. Nothing changed.", ephemeral=True)

        async def read_posts():
            messages = {}
            for title, mid in about_us_sections.items():
                try:
                    msg = await channel.fetch_message(int(mid))
                except discord.HTTPException as exc:
                    raise ValueError(f"Cannot read **{title}** in {channel.mention}. Check the channel and permissions.") from exc
                if msg.author.id != client.user.id or msg.content.partition("\n")[0] not in (f"## {title}", f"**{title}**"):
                    raise ValueError(f"Unexpected author or heading for **{title}**.")
                messages[title] = msg
            return messages

        try:
            original = await read_posts()
        except ValueError as error:
            return await interaction.followup.send(f"{error} Nothing changed.", ephemeral=True)
        changed = [t for t in drafts if original[t].content != drafts[t]]
        if not changed:
            return await interaction.followup.send("All five About Us posts are current. Nothing changed.", ephemeral=True)
        previews = [discord.Embed(title=f"{title} | {'Replace' if title in changed else 'Unchanged'}",
                                  url=original[title].jump_url, description=text.partition("\n")[2])
                    for title, text in drafts.items()]
        view = discord.ui.View(timeout=300)
        apply = discord.ui.Button(label="Confirm Update", style=discord.ButtonStyle.danger)
        cancel = discord.ui.Button(label="Cancel")

        async def finish(click):
            if click.guild_id != guild_id or click.user.id != interaction.user.id or not click.permissions.administrator:
                return await click.response.send_message("Only the initiating administrator can confirm.", ephemeral=True)
            if view.is_finished():
                return await click.response.send_message("Preview closed. Open a new preview.", ephemeral=True)
            view.stop()
            if click.data["custom_id"] == cancel.custom_id:
                return await click.response.edit_message(content="Cancelled. Nothing changed.", embeds=[], view=None)
            await click.response.edit_message(content="Rechecking all five posts...", embeds=[], view=None)
            try:
                current = await read_posts()
            except ValueError as error:
                return await click.edit_original_response(content=f"{error} Nothing changed.")
            if any(current[t].content != original[t].content for t in drafts):
                return await click.edit_original_response(content="A post changed after preview. Nothing updated. Preview again.")
            done = 0
            for title in changed:
                try:
                    await current[title].edit(content=drafts[title], allowed_mentions=discord.AllowedMentions.none())
                except discord.HTTPException:
                    return await click.edit_original_response(
                        content=f"Confirmed {done} updates. Could not confirm **{title}**. Preview again before retrying.")
                done += 1
            await click.edit_original_response(content=f"Updated {done} posts in {channel.mention}. {len(drafts)-done} unchanged.")

        apply.callback = cancel.callback = finish
        view.add_item(apply)
        view.add_item(cancel)
        await interaction.followup.send(
            f"**About Us preview** in {channel.mention}: replace {len(changed)} of 5 posts in place. "
            "Manual edits in those posts will be overwritten. Click a title to compare. Expires in 5 minutes.",
            embeds=previews, view=view, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    maintenance = arrange_commands(app_commands, public, staff)

    async def show_member(interaction, member):
        await execute(interaction, store.status, str(member.id))
        record = await asyncio.to_thread(store.run, lambda db: personnel_policy.training_record(db, guild_id, member.id))
        roles = {role.id for role in member.roles}
        ranks = [r["name"] for r in promotions.RANKS if r["role"] in roles]
        rank = ", ".join(ranks) or "No standard rank"
        summary = personnel_ui.member_training_summary(record)
        if member.id != interaction.user.id:
            summary = summary.replace("Your training record","Training record").replace("for you yet","for this member")
        await interaction.followup.send(f"**{discord.utils.escape_markdown(member.display_name)} | {rank}**\n{summary}",
                                        ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    @app_commands.command(name='review', description='Audit Discord rank roles and nickname prefixes; optionally review one member')
    @app_commands.checks.has_permissions(administrator=True)
    async def review_ranks(interaction: discord.Interaction, member: discord.Member = None):
        await interaction.response.defer(ephemeral=True)
        rows = await workflow.db(lambda db: finalization.ledger_totals(db, guild_id))
        if member is not None:
            rows = [row for row in rows if row[0] == str(member.id)]
        if not rows:
            await interaction.followup.send('No active linked members found for this review.', ephemeral=True)
            return
        lines = ['Discord rank/name review - no automatic changes',
                 'Uses starting totals plus finalized attendance. Select a member to approve their eligible rank and nickname; never automatically demotes.',
                 'Character names cannot be verified automatically. Choose a member to approve or correct their nickname.']
        view = None
        for who, saved, baseline, credited in rows:
            try:
                current = await transport.member(who)
                lines.append(f"{current['nickname']} ({who}): {rank_review.inspect(current, baseline, credited)}")
                if member is not None and workflow.enabled:
                    try:
                        correction = rank_review.correction(current, baseline, credited)
                        proposed = correction['nickname']
                        view = transport.name_review_factory.decision('manual-name-review', who, current, proposed, interaction.user.id, correction)
                        lines.append('Proposed rank: ' + correction['target'] + '. Suggested nickname: ' + proposed +
                            '. Approve correction updates BOTH rank role and nickname. Attendance totals and unrelated roles remain unchanged. No historical promotion announcement is sent.')
                    except ValueError as error:
                        lines.append(str(error))
            except Exception:
                lines.append(f'{saved} ({who}): Discord lookup failed; no changes made.')
        text = '\n'.join(lines)
        options = {'view': view} if view is not None else {}
        if len(text) <= 1900:
            await interaction.followup.send(discord.utils.escape_markdown(text), ephemeral=True,
                allowed_mentions=discord.AllowedMentions.none(), **options)
        else:
            await interaction.followup.send('Rank/name review attached. No roles or nicknames changed.', ephemeral=True,
                file=discord.File(io.BytesIO(text.encode('utf-8')), filename='rank-name-review.txt'),
                allowed_mentions=discord.AllowedMentions.none(), **options)
    staff.add_command(review_ranks)
    extras = {"ticket-panel":ticket_panel, "about-us":post_about_us}
    if enable_reserve:
        extras["reserve"] = reserve_admin
    staff_dashboard.configure(discord,app_commands,guild_id,staff,maintenance,extras)
    client.tree.add_command(public, guild=guild)
    client.tree.add_command(staff, guild=guild)
    client.tree.add_command(maintenance, guild=guild)
    return client


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("D:/TAEAttendance/data/attendance.sqlite3"))
    parser.add_argument("--guild-id", type=int, required=True, help="Discord server ID, not a channel ID")
    parser.add_argument("--loa-channel-id", type=int, help="Enable existing-format LOA listening in this text channel")
    parser.add_argument("--bot-spam-channel-id", type=int, help="Destination for optional staff-confirmed absence alerts")
    parser.add_argument("--allow-absence-posts", action="store_true", help="Enable absence posts; in live workflow, automatically alert bot-spam after four finalized unexcused misses")
    parser.add_argument("--protected-rank-role-id", action="append", type=int, default=[], help="Appointed rank role to protect; repeat for each role")
    parser.add_argument("--enable-live-workflow", action="store_true", help="Explicitly enable real role/nickname changes, announcements and recaps")
    parser.add_argument("--auto-from", type=dt.date.fromisoformat, help="Opt-in automatic finalization from this Eastern date; requires live workflow")
    parser.add_argument("--enable-scheduled-recap", action="store_true", help="Post a Saturday 5 PM Eastern Main operation preview to bot-spam; requires --auto-from")
    parser.add_argument("--operation-planning-channel-id", type=int, help="Post confirmed promotion and Reserve notices in this channel; requires --auto-from")
    parser.add_argument("--enable-reserve", action="store_true", help="Enable player and staff Reserve commands")
    parser.add_argument("--personnel-dir", type=Path, help="Write live personnel.txt to the server userconfig/TAE folder")
    parser.add_argument("--sheets-credentials", type=Path, help="Path to private Google service-account key; read-only unless separately enabled")
    parser.add_argument("--enable-sheet-writes", action="store_true", help="Explicitly enable finalized exports to Google; requires Editor sharing")
    parser.add_argument("--applications-review-channel-id", type=int, help="Enable the Apply panel workflow; destination must be staff-only")
    parser.add_argument("--enable-application-roles",action="store_true",help="Explicitly allow verified role assignment when staff accepts an application")
    parser.add_argument("--enable-roster-scan",action="store_true",help="Enable Server Members Intent for read-only roster checks")
    parser.add_argument("--enable-auto-onboarding",action="store_true",help="Automatically link accepted active members and create zero-total tracker entries")
    parser.add_argument("--enable-clan-training",action="store_true",help="Enable clan applications, training roles and explicit managed personnel Sheet synchronization")
    parser.add_argument("--enable-link-queue",action="store_true",help="Post detected Steam identities and registration requests to the staff application channel for button approval")
    parser.add_argument("--check", action="store_true", help="Validate local setup/command construction without connecting")
    args = parser.parse_args()
    if args.enable_link_queue and not (args.guild_id == promotions.GUILD_ID and args.enable_roster_scan and args.enable_sheet_writes and args.sheets_credentials and args.applications_review_channel_id):
        parser.error("Automatic link queue requires the TAE guild, roster scan, Sheet writes, credentials and a staff application review channel.")
    if args.enable_auto_onboarding and not (args.enable_application_roles and args.enable_sheet_writes and args.sheets_credentials and args.applications_review_channel_id):
        parser.error("Automatic onboarding requires application roles, Sheet writes, credentials and an application review channel.")
    if args.enable_clan_training and not (args.guild_id == promotions.GUILD_ID and args.enable_roster_scan and args.enable_sheet_writes and args.sheets_credentials):
        parser.error("Clan/training writes require the TAE guild, --enable-roster-scan, Sheet writes and credentials.")
    if not 10**16 <= args.guild_id < 10**20:
        parser.error("Invalid Discord server ID")
    if args.loa_channel_id is not None and not 10**16 <= args.loa_channel_id < 10**20:
        parser.error("Invalid LOA channel ID")
    if args.bot_spam_channel_id is not None and not 10**16 <= args.bot_spam_channel_id < 10**20:
        parser.error("Invalid bot-spam channel ID")
    if args.allow_absence_posts and (not args.loa_channel_id or not args.bot_spam_channel_id):
        parser.error("Absence posting requires both LOA and bot-spam channel IDs")
    if any(not 10**16 <= role < 10**20 for role in args.protected_rank_role_id):
        parser.error("Invalid protected rank role ID")
    if args.enable_live_workflow and (args.guild_id != promotions.GUILD_ID or not args.bot_spam_channel_id or not args.loa_channel_id):
        parser.error("Live workflow requires the configured TAE guild, LOA channel and bot-spam channel")
    if args.auto_from and not args.enable_live_workflow:
        parser.error("--auto-from requires --enable-live-workflow")
    if args.personnel_dir and (not args.personnel_dir.is_absolute() or args.guild_id != promotions.GUILD_ID):
        parser.error("Personnel export requires the TAE guild and an absolute directory.")
    if args.enable_reserve and not (args.enable_live_workflow and args.enable_roster_scan and args.operation_planning_channel_id):
        parser.error("Reserve commands require live workflow, roster scan and an operation-planning channel.")
    if (args.enable_scheduled_recap or args.operation_planning_channel_id is not None) and not args.auto_from:
        parser.error("Scheduled operation previews require --auto-from")
    if args.operation_planning_channel_id is not None and (
            not 10**16 <= args.operation_planning_channel_id < 10**20 or
            args.operation_planning_channel_id in {args.bot_spam_channel_id, args.loa_channel_id, promotions.ANNOUNCEMENTS_CHANNEL}):
        parser.error("Use a valid, separate operation-planning channel ID.")
    if args.enable_sheet_writes and not args.sheets_credentials:
        parser.error("--enable-sheet-writes requires --sheets-credentials")
    if args.sheets_credentials and not args.sheets_credentials.is_file():
        parser.error("Google credential file not found; do not paste its contents")
    if args.applications_review_channel_id is not None and not 10**16 <= args.applications_review_channel_id < 10**20:
        parser.error("Invalid staff application review channel ID")
    if args.enable_application_roles and not args.applications_review_channel_id:
        parser.error("--enable-application-roles requires --applications-review-channel-id")
    try:
        import discord
        from discord import app_commands
    except ImportError:
        parser.exit(1, "discord.py is not installed. Obtain approval before installing requirements-discord.txt.\n")
    try:
        store = Store(args.db)
    except (ValueError, sqlite3.Error):
        parser.exit(1, "Unable to open the existing attendance database or initialize bot tables. Check --db and file permissions.\n")
    try:
        client = build_client(discord, app_commands, store, args.guild_id, args.loa_channel_id,
                              args.bot_spam_channel_id, args.allow_absence_posts, args.protected_rank_role_id,
                              args.enable_live_workflow, args.auto_from, args.sheets_credentials,
                              args.enable_sheet_writes, args.applications_review_channel_id,args.enable_application_roles,args.enable_roster_scan,args.enable_auto_onboarding,args.enable_clan_training,args.enable_link_queue,
                              args.enable_scheduled_recap, args.operation_planning_channel_id, args.enable_reserve, args.personnel_dir)
    except ValueError as error:
        detail = str(error).replace(os.environ.get("TAE_DISCORD_TOKEN") or "\x00", "[REDACTED]")
        parser.exit(1, "Discord command construction failed: " + detail[:500] + "\nNo Discord connection made; do not reset the database or credentials.\n")
    if args.check:
        print("Local bot setup valid. Commands constructed; no Discord connection made.")
        return
    try:
        token = validate_token(os.environ.get("TAE_DISCORD_TOKEN") or getpass.getpass("Discord bot token (hidden; never paste into chat): "))
    except ValueError as error:
        parser.exit(1, str(error) + " Token contents were not printed.\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "Token entry cancelled.\n")
    try:
        # Disable SDK default logging to avoid verbose HTTP/authentication output.
        client.run(token, log_handler=None)
    except discord.LoginFailure:
        parser.exit(1, "Discord rejected the token. Reset it in the Developer Portal if needed; do not share it.\n")
    except discord.PrivilegedIntentsRequired:
        parser.exit(1, "Enable Message Content Intent on the app's Bot page before using --loa-channel-id.\n")
    except ValueError:
        parser.exit(1, "Bot configuration invalid. Check the LOA channel belongs to the configured Discord server.\n")
    except (discord.HTTPException, OSError):
        parser.exit(1, "Discord connection/command registration failed. Check internet access, the bot invitation and server ID.\n")


if __name__ == "__main__":
    main()
