"""Private staff menus built from the same handlers as the slash shortcuts."""
import traceback

import clan_training as policy

ADMIN = {
    "Personnel": ("member", "training edit", "training status", "transfer", "reserve", "archive-member"),
    "Operations": ("recap", "op-credit", "missed", "absence-post", "finalize"),
    "Leave of absence": ("loa-list", "loa-refresh", "loa-review"),
    "Sync and review": ("roster-sync", "sheets sync", "review", "promotion-preview", "health"),
}
RECOVERY = {
    "Applications and clans": ("application-pending", "application-review", "application-role-check",
                                "clan-pending", "clan-review"),
    "Account links and Sheets": ("links pending", "links approve", "links reject", "sheets bind", "sheets init"),
    "Diagnostics": ("workflow-status", "live-check", "roster-check", "personnel-check"),
    "Panels and posts": ("application-panel", "ticket-panel", "about-us"),
}
SHORTCUTS = {"training edit", "transfer", "review", "op-credit", "roster-sync", "sheets sync"}
LABELS = {"member":"Member lookup", "reserve":"Reserve transfer or return", "review":"Rank and name review",
          "roster-sync":"Roster and training sync", "sheets sync":"Attendance sync", "op-credit":"Operation credit",
          "missed":"Missed operations", "finalize":"Finalize operation (live)", "ticket-panel":"Post tickets here",
          "about-us":"Update About Us", "archive-member":"Archive member", "training status":"Training history"}
RECRUITER = 1477486340101902517


def allowed(key, admin, roles):
    if admin:
        return True
    if key in {"training edit", "training status", "roster-sync"}:
        return policy.trainer_allowed(False, roles)
    if key in {"clan-review", "clan-pending"}:
        return policy.LEADER in roles
    return key in {"application-review", "application-role-check"} and RECRUITER in roles


def label(key):
    return LABELS.get(key, key.replace("-", " ").title().replace("Loa ", "LOA "))


def collect(staff, maintenance, extras):
    """Keep callbacks alive without advertising every recovery tool as a slash command."""
    handlers = dict(extras)
    for root in (staff, maintenance):
        for group in list(root.commands):
            children = getattr(group, "commands", None)
            if not children:
                handlers[group.name] = group
                if group.name not in SHORTCUTS:
                    root.remove_command(group.name)
                continue
            for child in list(children):
                key = child.name if group.name == "setup-recovery" else f"{group.name} {child.name}"
                if not child.name.startswith("legacy-"):
                    handlers[key] = child
                if key not in SHORTCUTS:
                    group.remove_command(child.name)
            if not group.commands:
                root.remove_command(group.name)
    expected = {key for menu in (ADMIN, RECOVERY) for keys in menu.values() for key in keys}
    if "reserve" not in extras:
        expected.remove("reserve")
    if set(handlers) != expected:
        raise ValueError(f"Dashboard registration mismatch: {set(handlers) ^ expected}")
    return handlers


def configure(discord, app_commands, guild_id, staff, maintenance, extras):
    handlers = collect(staff, maintenance, extras)
    ui = discord.ui

    def access(interaction, owner, key):
        if interaction.guild_id != guild_id or interaction.user.id != owner:
            return False
        return allowed(key, interaction.permissions.administrator, {r.id for r in interaction.user.roles})

    async def notify(interaction, text):
        send = interaction.followup.send if interaction.response.is_done() else interaction.response.send_message
        await send(text, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())

    async def invoke(interaction, owner, key, kwargs):
        if not access(interaction, owner, key):
            return await notify(interaction, "This action is no longer available to you.")
        command = handlers[key]
        try:
            # Direct callback invocation does not run app-command decorators automatically.
            for check in command.checks:
                if not await discord.utils.maybe_coroutine(check, interaction):
                    raise app_commands.CheckFailure()
            await command.callback(interaction, **kwargs)
        except app_commands.CommandOnCooldown as error:
            await notify(interaction, f"Try again in {error.retry_after:.0f} seconds.")
        except app_commands.CheckFailure:
            await notify(interaction, "You do not have permission for this action.")
        except Exception:
            traceback.print_exc()
            await notify(interaction, "Action not confirmed. Check the bot log before retrying.")

    class Form(ui.Modal):
        def __init__(self, owner, key, *, bulk_about=False):
            super().__init__(title="Update All About Us Posts" if bulk_about else label(key), timeout=300)
            self.owner, self.key = owner, key
            self.fields = []
            for p in handlers[key].parameters:
                if bulk_about and p.name != "channel":
                    continue
                title = label(p.name.replace("_", " "))
                options = dict(required=p.required, min_values=int(p.required), max_values=1)
                if p.type.name == "user":
                    field = ui.UserSelect(**options)
                elif p.type.name == "channel":
                    field = ui.ChannelSelect(channel_types=[discord.ChannelType.text], **options)
                elif p.type.name == "boolean" or p.choices:
                    choices = [(c.name, str(c.value)) for c in p.choices]
                    if not choices:
                        choices = [("Yes","yes"),("No","no")]
                        if p.name == "enter":
                            title = "Reserve action"
                            choices = [("Move to Reserve","yes"),("Approve return to Freelancer","no")]
                        elif p.name == "accept":
                            choices = [("Accept","yes"),("Deny","no")]
                        elif p.name == "confirm":
                            choices = [("Preview only","no"),("Confirm changes","yes")]
                        if not p.required:
                            title += " (default: " + ("yes" if p.default else "no") + ")"
                    field = ui.Select(options=[discord.SelectOption(label=n,value=v) for n,v in choices], **options)
                else:
                    hints = {"day":"YYYY-MM-DD", "since":"YYYY-MM-DD", "joined":"YYYY-MM-DD",
                             "reason":"Required for denials and transfers", "session":"main or fun"}
                    field = ui.TextInput(required=p.required, placeholder=hints.get(p.name), max_length=1000)
                self.fields.append((p,field))
                self.add_item(ui.Label(text=title, component=field))

        async def on_submit(self, interaction):
            kwargs = {}
            for p,field in self.fields:
                values = [field.value.strip()] if isinstance(field,ui.TextInput) else field.values
                if not values or values[0] == "":
                    if p.required:
                        return await notify(interaction, "Missing field: " + p.name)
                    continue
                value = values[0]
                if p.type.name == "integer":
                    if not value.isdecimal() or len(value)>18:
                        return await notify(interaction, "Enter a whole number for " + p.name)
                    value = int(value)
                    if (p.min_value is not None and value < p.min_value) or (p.max_value is not None and value > p.max_value):
                        return await notify(interaction, "Out of range: " + p.name)
                elif p.type.name == "boolean":
                    if value not in ("yes","no"):
                        return await notify(interaction,"Invalid choice.")
                    value = value == "yes"
                elif p.type.name == "user":
                    if not isinstance(value, discord.Member) or value.guild.id != guild_id:
                        return await notify(interaction, "Select a member of this server.")
                elif p.type.name == "channel":
                    value = interaction.guild.get_channel(value.id)
                    if not isinstance(value,discord.TextChannel):
                        return await notify(interaction,"Select a text channel on this server.")
                if p.choices and value not in [c.value for c in p.choices]:
                    return await notify(interaction,"Invalid choice.")
                kwargs[p.name] = value
            if kwargs.get("accept") is False and not kwargs.get("reason"):
                return await notify(interaction, "A denial requires a reason. Reopen the form and include one.")
            await invoke(interaction,self.owner,self.key,kwargs)

    class Section(ui.Select):
        def __init__(self, owner, title, keys):
            self.owner = owner
            super().__init__(placeholder=title,options=[
                discord.SelectOption(label=label(k),value=k,description=handlers[k].description[:100]) for k in keys])

        async def callback(self, interaction):
            key = self.values[0]
            if key not in {o.value for o in self.options} or not access(interaction,self.owner,key):
                return await notify(interaction,"You cannot use this action.")
            if handlers[key].parameters:
                return await interaction.response.send_modal(Form(self.owner,key))
            if key == "ticket-panel":
                view = ui.View(timeout=60)
                post = ui.Button(label="Post ticket panel here",style=discord.ButtonStyle.primary)
                async def confirm(click):
                    post.disabled = True
                    view.stop()
                    await invoke(click,self.owner,key,{})
                post.callback = confirm
                view.add_item(post)
                return await interaction.response.send_message(
                    f"Post a public ticket panel in {interaction.channel.mention}?",view=view,ephemeral=True)
            await invoke(interaction,self.owner,key,{})

    async def show(interaction, menu):
        owner = interaction.user.id
        view = ui.View(timeout=300)
        for title,keys in menu.items():
            visible = [k for k in keys if k in handlers and access(interaction,owner,k)]
            if visible:
                view.add_item(Section(owner,title,visible))
        if menu is RECOVERY and access(interaction, owner, "about-us"):
            bulk = ui.Button(label="Update All About Us Posts", style=discord.ButtonStyle.primary)

            async def choose_channel(click):
                if not access(click, owner, "about-us"):
                    return await notify(click, "Administrator permission required.")
                await click.response.send_modal(Form(owner, "about-us", bulk_about=True))

            bulk.callback = choose_channel
            view.add_item(bulk)
        if not view.children:
            return await notify(interaction,"No actions are available for your roles here.")
        heading = "Administration" if menu is ADMIN else "Setup & Recovery"
        await interaction.response.send_message(f"## House Karr | {heading}",view=view,ephemeral=True)

    @staff.command(name="dashboard",description="Private personnel, operations, LOA and sync tools")
    async def administration(interaction: discord.Interaction):
        await show(interaction,ADMIN)

    @maintenance.command(name="dashboard",description="Private setup, panels, applications and diagnostics")
    async def recovery(interaction: discord.Interaction):
        await show(interaction,RECOVERY)
