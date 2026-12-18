"""Private Discord tickets with a transcript-first close workflow."""
import asyncio
import io
import json
import re
import traceback
import zipfile

OPEN_CATEGORY = 1477486342169432122
LEGACY_CATEGORY = 1477486342471680235
ARCHIVES = {"complaint": 1477486342471680239, "suggestion": 1477486342471680238}
TOPIC = re.compile(r"TAE ticket v1 (complaint|suggestion) ([0-9]+)(?: \| (.{1,80}))?")


def ticket_slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60].rstrip("-") or "ticket"


async def ensure_current(channel, last_id):
    # Administrators can bypass channel-level denies.
    latest = await anext(channel.history(limit=1), None)
    if latest is None or latest.id != last_id:
        raise ValueError("Ticket history changed. Close again to capture the latest messages.")


async def transcript(channel, limit, *, with_cursor=False):
    last_id = None
    stream = io.BytesIO()
    lines = []
    readable = []
    size = 0
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        async for message in channel.history(limit=None, oldest_first=True):
            last_id = message.id
            data = {
                "id": str(message.id), "time": message.created_at.isoformat(),
                "author": str(message.author), "author_id": str(message.author.id),
                "content": message.content, "type": message.type.name,
                "embeds": [embed.to_dict() for embed in message.embeds],
                "attachments": [],
            }
            for attachment in message.attachments:
                if size + attachment.size > limit:
                    raise ValueError("Transcript exceeds the archive size limit.")
                name = re.sub(r"[^A-Za-z0-9._-]", "_", attachment.filename)
                path = f"attachments/{message.id}-{attachment.id}-{name}"
                content = await attachment.read()
                size += len(content)
                archive.writestr(path, content)
                data["attachments"].append(path)
            line = json.dumps(data, ensure_ascii=False).encode("utf-8") + b"\n"
            text = f"[{data['time']}] {data['author']} (ID {data['author_id']}):\n{data['content']}"
            for path in data["attachments"]:
                text += f"\nAttachment: {path}"
            for embed in data["embeds"]:
                text += f"\nEmbed: {json.dumps(embed, ensure_ascii=False)}"
            entry = (text + "\n\n").encode("utf-8")
            size += len(line) + len(entry)
            if size > limit:
                raise ValueError("Transcript exceeds the archive size limit.")
            lines.append(line)
            readable.append(entry)
        archive.writestr("conversation.jsonl", b"".join(lines))
        archive.writestr("conversation.txt", b"".join(readable))
    if stream.tell() > limit:
        raise ValueError("Transcript exceeds the archive size limit.")
    stream.seek(0)
    return (stream, last_id) if with_cursor else stream


def configure(discord, app_commands, client, guild_id):
    guild_ref = discord.Object(id=guild_id)
    lock = asyncio.Lock()
    no_mentions = discord.AllowedMentions.none()

    async def open_ticket(interaction, kind, title):
        if interaction.guild_id != guild_id:
            return
        if not client.intents.message_content:
            await interaction.response.send_message("Ticket transcripts are not enabled.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        guild = interaction.guild
        async with lock:
            channel = None
            stage = "fetch Open/Pending Tickets category"
            try:
                category = await client.fetch_channel(OPEN_CATEGORY)
                if not isinstance(category, discord.CategoryChannel) or category.guild.id != guild_id:
                    raise ValueError("Open/Pending Tickets ID must point to a category in this server.")
                bot = guild.me or await guild.fetch_member(client.user.id)
                if not category.permissions_for(bot).manage_channels:
                    raise ValueError("The bot needs Manage Channels in Open/Pending Tickets.")
                stage = "check for an existing ticket"
                topic = f"TAE ticket v1 {kind} {interaction.user.id} | {title}"
                existing = next((ch for ch in guild.text_channels
                                 if ch.category_id in (OPEN_CATEGORY, LEGACY_CATEGORY)
                                 and (m := TOPIC.fullmatch(ch.topic or ""))
                                 and (m[1], m[2]) == (kind, str(interaction.user.id))), None)
                if existing:
                    await interaction.edit_original_response(content=f"Your open ticket: {existing.mention}")
                    return
                stage = "create the private channel and its permission overrides"
                channel = await guild.create_text_channel(
                    f"{kind}-{ticket_slug(title)}", category=category, topic=topic,
                    overwrites={
                        guild.default_role: discord.PermissionOverwrite(view_channel=False),
                        interaction.user: discord.PermissionOverwrite(
                            view_channel=True, send_messages=True, read_message_history=True, attach_files=True,
                            create_public_threads=False, create_private_threads=False),
                        bot: discord.PermissionOverwrite(
                            view_channel=True, send_messages=True, read_message_history=True,
                            manage_channels=True),
                    }, reason="Private TAE ticket")
                stage = "post the Close Ticket button"
                message = await channel.send(
                    f"**{discord.utils.escape_markdown(title)}**\n"
                    f"Describe your {kind} here. Closing saves the conversation to the configured archive channel.",
                    view=CloseView(), allowed_mentions=no_mentions)
                stage = "pin the Close Ticket button"
                await message.pin(reason="Keep the ticket close button easy to find")
            except (discord.HTTPException, ValueError) as error:
                detail = str(error) if isinstance(error, ValueError) else f"Discord HTTP {error.status}, code {error.code}"
                print(f"TAE tickets: failed to {stage}: {detail}", flush=True)
                result = f"Could not {stage}: {detail}."
                if channel:
                    result += f" Your private ticket exists at {channel.mention}."
            except Exception:
                print(f"TAE tickets: unexpected error while trying to {stage}", flush=True)
                traceback.print_exc()
                result = f"Could not {stage}. Ask an admin to check the bot log."
                if channel:
                    result += f" Your private ticket exists at {channel.mention}."
            else:
                result = f"Your private ticket: {channel.mention}"
            await interaction.edit_original_response(content=result)

    class TicketTitle(discord.ui.Modal):
        def __init__(self, kind):
            super().__init__(title=f"Open {kind.title()}")
            self.kind = kind
            self.subject = discord.ui.TextInput(label="Ticket title", max_length=80, required=True)
            self.add_item(self.subject)

        async def on_submit(self, interaction):
            title = " ".join(self.subject.value.split())
            if not title:
                await interaction.response.send_message("Enter a title before opening a ticket.", ephemeral=True)
                return
            await open_ticket(interaction, self.kind, title)

    class OpenView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.button(label="Open Complaint", custom_id="tae:ticket:complaint")
        async def complaint(self, interaction, button):
            await interaction.response.send_modal(TicketTitle("complaint"))

        @discord.ui.button(label="Open Suggestion", custom_id="tae:ticket:suggestion")
        async def suggestion(self, interaction, button):
            await interaction.response.send_modal(TicketTitle("suggestion"))

    class CloseView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        @discord.ui.button(label="Close Ticket", custom_id="tae:ticket:close", style=discord.ButtonStyle.danger)
        async def close_ticket(self, interaction, button):
            channel = interaction.channel
            if (interaction.guild_id != guild_id or not isinstance(channel, discord.TextChannel)
                    or channel.category_id not in (OPEN_CATEGORY, LEGACY_CATEGORY)):
                return
            match = TOPIC.fullmatch(channel.topic or "")
            if not match or (str(interaction.user.id) != match[2] and not interaction.permissions.administrator):
                await interaction.response.send_message("Only the ticket opener or an admin can close it.", ephemeral=True)
                return
            if not client.intents.message_content:
                await interaction.response.send_message("Ticket transcripts are not enabled. Ticket left open.", ephemeral=True)
                return
            await interaction.response.defer(ephemeral=True)
            async with lock:
                stage = "fetch the archive channel"
                locked = False
                deleted = False
                uploaded = False
                try:
                    target = await client.fetch_channel(ARCHIVES[match[1]])
                    if not isinstance(target, discord.TextChannel) or target.guild.id != guild_id:
                        raise ValueError("The archive ID must point to a text channel in this server.")
                    bot = interaction.guild.me or await interaction.guild.fetch_member(client.user.id)
                    perms = target.permissions_for(bot)
                    missing = [label for key, label in (
                        ("view_channel", "View Channel"), ("send_messages", "Send Messages"),
                        ("attach_files", "Attach Files")) if not getattr(perms, key)]
                    if missing:
                        raise ValueError("HV-OC is missing archive permissions: " + ", ".join(missing))
                    stage = "read the ticket history and attachments"
                    if not channel.permissions_for(bot).read_message_history:
                        raise ValueError("HV-OC needs Read Message History in the open ticket.")
                    stage = "lock the ticket (HV-OC needs Manage Roles)"
                    channel = await client.fetch_channel(channel.id)
                    if channel.topic != match[0] or channel.category_id not in (OPEN_CATEGORY, LEGACY_CATEGORY):
                        raise ValueError("The ticket was moved or renamed.")
                    try:
                        opener = await interaction.guild.fetch_member(int(match[2]))
                    except discord.NotFound as error:
                        if error.code != 10007:
                            raise
                        opener = None  # A departed opener cannot post.
                    if opener is not None:
                        original = channel.overwrites_for(opener)
                        if original.is_empty():
                            original = None
                        frozen = channel.overwrites_for(opener)
                        frozen.send_messages = False
                        await channel.set_permissions(opener, overwrite=frozen, reason="Saving ticket transcript")
                        locked = True
                    stage = "read the ticket history and attachments"
                    data, last_id = await transcript(channel, interaction.guild.filesize_limit, with_cursor=True)
                    await ensure_current(channel, last_id)
                    stage = "upload the transcript ZIP"
                    title = match[3] or f"Untitled {match[1]}"
                    await target.send(
                        f"Closed {match[1]}: **{discord.utils.escape_markdown(title)}**\n"
                        f"Opener ID {match[2]} | ticket ID {channel.id}",
                        file=discord.File(data, filename=f"{match[1]}-{ticket_slug(title)}-{channel.id}.zip"),
                        allowed_mentions=no_mentions)
                    uploaded = True
                    stage = "verify the final ticket message"
                    await ensure_current(channel, last_id)
                    stage = "delete the archived ticket"
                    await channel.delete(reason="TAE ticket transcript archived")
                    deleted = True
                except Exception as error:
                    detail = (str(error) if isinstance(error, ValueError) else
                              f"Discord HTTP {error.status}, code {error.code}" if isinstance(error, discord.HTTPException)
                              else type(error).__name__)
                    print(f"TAE tickets: failed to {stage}: {detail}", flush=True)
                    note = " A transcript was uploaded; retrying may duplicate it." if uploaded else ""
                    await interaction.followup.send(f"Could not {stage}: {detail}. Ticket deletion not confirmed.{note}", ephemeral=True)
                else:
                    await interaction.followup.send("Ticket closed and transcript saved.", ephemeral=True)
                finally:
                    if locked and not deleted:
                        try:
                            await channel.set_permissions(opener, overwrite=original, reason="Ticket close incomplete")
                        except discord.HTTPException:
                            await interaction.followup.send("Could not restore ticket permissions. Ask an admin to check the channel.", ephemeral=True)

    @app_commands.command(name="tae-ticket-panel", description="Post the private complaints and suggestions panel")
    @app_commands.checks.has_permissions(administrator=True)
    async def panel(interaction: discord.Interaction):
        if interaction.guild_id != guild_id:
            return
        if not client.intents.message_content:
            await interaction.response.send_message("Message Content Intent is required to save transcripts.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True)
        await interaction.channel.send("Open a private complaint or suggestion.", view=OpenView(), allowed_mentions=no_mentions)
        await interaction.followup.send("Ticket panel posted.", ephemeral=True)

    client.tree.add_command(panel, guild=guild_ref)
    return OpenView, CloseView
