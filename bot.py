import os
import datetime
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")


ALLOWED_ROLE_IDS = [
    1581243837916127344,  
    1391473381840257136,  
    1521611077484281907,  
    1520882445619036221,  
]


ALLOWED_USER_IDS = []


APP_CHANNELS = [
    1581241774003716146,  
    1581242401278922812, 
]


APPEAL_AND_COMPLAINT_CHANNELS = [
    1581241864873447444,  
    1581242467200794734, 
]


CALL_ADMIN_CHANNELS = [
    1581242063620538520,  
    1581242611639783435,  
]


TEST_ALL_LOGS_CHANNEL = 1581242658154750003


MAIN_USER_LOGS = 1484785904253145149        # Входы/выходы участников, смена ников/аватарок
MAIN_VOICE_LOGS = 1484786004912111776       # Входы/выходы/перемещения в войсе
MAIN_TEXT_LOGS = 1484786125020336230        # Изменение/удаление сообщений
MAIN_MOD_LOGS = 1484786243899359364         # Изменение ролей, прав, наказания
MAIN_MANAGER_LOGS = 1484786331837136996     # Изменения каналов, ролей, вебхуков


PING_CLASSIC_ROLE_ID = 1521606733150031933


STAFF_ROLE_IDS = [
    1391473381840257136,
    1521611077484281907,
    1520882445619036221,
    1581243837916127344,
]


GAME_SERVERS = [
    discord.SelectOption(label="BiTNeS Classic ", value="BiTNeS Classic ", emoji="🎮"),
    
]


CALL_REASONS = [
    discord.SelectOption(label="Нарушение правил сервера", value="Нарушение правил сервера", emoji="🚨"),
    discord.SelectOption(label="Подозрение на читы / стороннее ПО", value="Подозрение на читы / стороннее ПО", emoji="🛡️"),
    discord.SelectOption(label="Массовый тимкилл / саботаж", value="Массовый тимкилл / саботаж", emoji="💥"),
    discord.SelectOption(label="Помощь с багом / застреванием", value="Помощь с багом / застреванием", emoji="🔧"),
]


class BiTNeSBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        
        self.add_view(ApplicationLaunchView())
        self.add_view(ApplicationDecisionView())
        self.add_view(SupportSelectView())
        self.add_view(ComplaintSelectView())
        self.add_view(AppealSelectView())
        self.add_view(AppealDecisionView())
        self.add_view(CallAdminView())
        self.add_view(CallAcceptView())
        self.add_view(TicketCloseView())
        await self.tree.sync()

bot = BiTNeSBot()

def has_bot_access():
    """Проверка доступа к слэш-командам по ID пользователя или ID роли."""
    async def predicate(interaction: discord.Interaction) -> bool:
        if interaction.user.id in ALLOWED_USER_IDS:
            return True
        if isinstance(interaction.user, discord.Member):
            user_roles = {role.id for role in interaction.user.roles}
            if user_roles.intersection(ALLOWED_ROLE_IDS):
                return True
        await interaction.response.send_message(
            "⛔ У вас нет доступа к использованию команд управления **BiTNeS**.",
            ephemeral=True
        )
        return False
    return app_commands.check(predicate)

async def broadcast_embed(channel_ids: list[int], embed: discord.Embed, content: str = None, view: discord.ui.View = None):
    """."""
    for cid in channel_ids:
        channel = bot.get_channel(cid)
        if channel is None:
            try:
                channel = await bot.fetch_channel(cid)
            except Exception:
                continue
        if isinstance(channel, discord.TextChannel):
            try:
                await channel.send(content=content, embed=embed, view=view)
            except Exception:
                pass

async def send_discord_log(guild: discord.Guild, main_channel_id: int, embed: discord.Embed):

 

class StaffApplicationModal(discord.ui.Modal, title="Анкета кандидата | BiTNeS SCP:SL"):
    steam_id = discord.ui.TextInput(
        label="Ваш SteamID64",
        placeholder="7656119...",
        min_length=17,
        max_length=20,
        required=True
    )
    age = discord.ui.TextInput(
        label="Ваш возраст",
        placeholder="Например: 16",
        min_length=1,
        max_length=3,
        required=True
    )
    experience = discord.ui.TextInput(
        label="Опыт в SCP:SL и администрировании",
        style=discord.TextStyle.paragraph,
        placeholder="Укажите количество часов, прошлые проекты и знание правил",
        min_length=10,
        max_length=1000,
        required=True
    )
    about = discord.ui.TextInput(
        label="О себе, часовой пояс и суточный онлайн",
        style=discord.TextStyle.paragraph,
        placeholder="Расскажите немного о себе, укажите часовой пояс (МСК)",
        min_length=10,
        max_length=1000,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📥 Новая анкета в состав | 🎮 BiTNeS SCP:SL",
            color=discord.Color.blurple(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        embed.set_author(
            name=f"{interaction.user.name} (ID: {interaction.user.id})",
            icon_url=interaction.user.display_avatar.url
        )
        embed.add_field(name="SteamID64", value=f"`{self.steam_id.value}`", inline=True)
        embed.add_field(name="Возраст", value=self.age.value, inline=True)
        embed.add_field(name="Опыт", value=self.experience.value, inline=False)
        embed.add_field(name="О себе", value=self.about.value, inline=False)
        embed.add_field(name="Статус рассмотрения:", value="🟡 Ожидает проверки руководством", inline=False)
        embed.set_footer(text="BiTNeS  • Система набора персонала")

        await broadcast_embed(APP_CHANNELS, embed=embed, view=ApplicationDecisionView())
        await interaction.response.send_message(
            "✅ Ваша заявка успешно отправлена на рассмотрение!",
            ephemeral=True
        )

class ApplicationLaunchView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Подать заявку в состав",
        style=discord.ButtonStyle.primary,
        emoji="📝",
        custom_id="bitnes:apply_open"
    )
    async def open_modal(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(StaffApplicationModal())

class ApplicationDecisionView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Принять",
        style=discord.ButtonStyle.success,
        emoji="✅",
        custom_id="bitnes:apply_accept"
    )
    async def accept_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.set_field_at(
            len(embed.fields) - 1,
            name="Решение:",
            value=f"✅ **Одобрено** представителем {interaction.user.mention}",
            inline=False
        )
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(
        label="Отклонить",
        style=discord.ButtonStyle.danger,
        emoji="❌",
        custom_id="bitnes:apply_reject"
    )
    async def reject_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.red()
        embed.set_field_at(
            len(embed.fields) - 1,
            name="Решение:",
            value=f"❌ **Отклонено** представителем {interaction.user.mention}",
            inline=False
        )
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)



class TicketCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Закрыть обращение",
        style=discord.ButtonStyle.danger,
        emoji="🔒",
        custom_id="bitnes:ticket_close"
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Канал будет удалён через 5 секунд")
        await discord.utils.sleep_until(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=5))
        if isinstance(interaction.channel, discord.TextChannel):
            await interaction.channel.delete(reason=f"Тикет закрыт пользователем {interaction.user}")

class SupportSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Вопросы по донату и привилегиям",
                description="Проблемы с пополнением, выдачей услуг или чеками",
                value="Донат и привилегии",
                emoji="💳"
            ),
            discord.SelectOption(
                label="Ошибка или баг на сервере",
                description="Сообщить о технической неисправности в игре",
                value="Баг на сервере",
                emoji="🐛"
            ),
            discord.SelectOption(
                label="Проблема с ботом или Discord",
                description="Не работают роли, интерфейс или каналы",
                value="Бот и Discord",
                emoji="🤖"
            ),
            discord.SelectOption(
                label="Общий вопрос / Помощь",
                description="Прочие вопросы по работе проекта",
                value="Общий вопрос",
                emoji="❓"
            ),
        ]
        super().__init__(
            placeholder="Выберите тему обращения",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="bitnes:support_select"
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        category = interaction.channel.category if isinstance(interaction.channel, discord.TextChannel) else None

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True),
        }
        for role_id in STAFF_ROLE_IDS:
            role = guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)

        ticket_channel = await guild.create_text_channel(
            name=f"support-{interaction.user.name[:15]}",
            category=category,
            overwrites=overwrites,
            reason=f"Тикет поддержки от {interaction.user}"
        )

        embed = discord.Embed(
            title="🌐 Обращение в поддержку BiTNeS ",
            description=(
                f"Здравствуйте, {interaction.user.mention}!\n"
                f"**Выбранная категория:** `{self.values[0]}`\n\n"
                "Подробно опишите вашу проблему, приложите скриншоты или чеки при необходимости. "
                "Сотрудник поддержки ответит вам в ближайшее время."
            ),
            color=discord.Color.blue(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        embed.set_footer(text="BiTNeS • Техническая помощь")

        await ticket_channel.send(content=interaction.user.mention, embed=embed, view=TicketCloseView())
        await interaction.response.send_message(
            f"✅ Приватный канал для вашего обращения создан: {ticket_channel.mention}",
            ephemeral=True
        )

class SupportSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SupportSelect())



class ComplaintModal(discord.ui.Modal):
    def __init__(self, category_name: str):
        super().__init__(title=f"Жалоба | {category_name[:30]}")
        self.category_name = category_name

    target = discord.ui.TextInput(
        label="Никнейм / SteamID / Discord нарушителя",
        placeholder="Укажите данные игрока, администратора или пользователя",
        required=True
    )
    details = discord.ui.TextInput(
        label="Суть нарушения",
        style=discord.TextStyle.paragraph,
        placeholder="Опишите ситуацию, дату и время произошедшего",
        required=True
    )
    proofs = discord.ui.TextInput(
        label="Доказательства (ссылки на скриншоты/видео)",
        style=discord.TextStyle.paragraph,
        placeholder="Вставьте ссылки на YouTube, Imgur, Google Drive и т.д.",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"⚖️ Новая жалоба | {self.category_name}",
            color=discord.Color.dark_red(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        embed.set_author(
            name=f"Заявитель: {interaction.user.name} (ID: {interaction.user.id})",
            icon_url=interaction.user.display_avatar.url
        )
        embed.add_field(name="Нарушитель:", value=self.target.value, inline=False)
        embed.add_field(name="Описание ситуации:", value=self.details.value, inline=False)
        embed.add_field(name="Доказательства:", value=self.proofs.value, inline=False)
        embed.set_footer(text="BiTNeS • Контроль порядка")

        await broadcast_embed(APPEAL_AND_COMPLAINT_CHANNELS, embed=embed)
        await interaction.response.send_message(
            "✅ Ваша жалоба передана руководству **BiTNeS** в закрытый канал.",
            ephemeral=True
        )

class ComplaintSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Жалоба на игрока",
                description="Нарушение правил, тимкилл, читы, оскорбления",
                value="Жалоба на игрока",
                emoji="👤"
            ),
            discord.SelectOption(
                label="Жалоба на администрацию",
                description="Превышение полномочий, некорректное наказание",
                value="Жалоба на администрацию",
                emoji="⚖️"
            ),
            discord.SelectOption(
                label="Жалоба на пользователя Discord",
                description="Нарушение правил в текстовых или голосовых каналах",
                value="Жалоба на пользователя Discord",
                emoji="💬"
            ),
            discord.SelectOption(
                label="Обращение к руководству",
                description="Прямой вопрос или предложение высшему руководству",
                value="Обращение к руководству",
                emoji="👑"
            ),
        ]
        super().__init__(
            placeholder="Выберите категорию жалобы...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="bitnes:complaint_select"
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(ComplaintModal(self.values[0]))

class ComplaintSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ComplaintSelect())



class AppealModal(discord.ui.Modal):
    def __init__(self, ban_place: str):
        super().__init__(title="Подача апелляции | BiTNeS")
        self.ban_place = ban_place

    user_info = discord.ui.TextInput(
        label="Ваш никнейм и SteamID64",
        placeholder="Например: Player (7656119...)",
        required=True
    )
    admin_name = discord.ui.TextInput(
        label="Ник администратора, выдавшего наказание",
        placeholder="Если не знаете — укажите «Неизвестно»",
        required=True
    )
    ban_reason = discord.ui.TextInput(
        label="Причина блокировки",
        placeholder="Укажите причину из окна бана",
        required=True
    )
    arguments = discord.ui.TextInput(
        label="Ваши аргументы / оправдание",
        style=discord.TextStyle.paragraph,
        placeholder="Объясните, почему наказание выдано ошибочно",
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"⚖️ АПЕЛЛЯЦИЯ НАКАЗАНИЯ | {self.ban_place.upper()}",
            color=discord.Color.purple(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        embed.set_author(
            name=f"Заявитель: {interaction.user.name} (ID: {interaction.user.id})",
            icon_url=interaction.user.display_avatar.url
        )
        embed.add_field(name="1. Информация о пользователе:", value=self.user_info.value, inline=False)
        embed.add_field(name="2. Администратор:", value=self.admin_name.value, inline=True)
        embed.add_field(name="3. Место блокировки:", value=self.ban_place, inline=True)
        embed.add_field(name="4. Причина бана:", value=self.ban_reason.value, inline=False)
        embed.add_field(name="5. Аргументы / Оправдание:", value=self.arguments.value, inline=False)
        embed.add_field(name="Статус:", value="🟡 Ожидает решения Руководства", inline=False)
        embed.set_footer(text="BiTNeS  • Апелляционная комиссия")

        await broadcast_embed(APPEAL_AND_COMPLAINT_CHANNELS, embed=embed, view=AppealDecisionView())
        await interaction.response.send_message(
            "✅ Ваша апелляция отправлена на рассмотрение руководству **BiTNeS**.",
            ephemeral=True
        )

class AppealSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Игровой сервер SCP:SL",
                description="Обжаловать блокировку на игровых серверах",
                value="Игровой сервер SCP:SL",
                emoji="🎮"
            ),
            discord.SelectOption(
                label="Discord сервер BiTNeS",
                description="Обжаловать бан или мут на сервере Discord",
                value="Discord сервер BiTNeS",
                emoji="💬"
            ),
        ]
        super().__init__(
            placeholder="Выберите, где вы получили блокировку",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="bitnes:appeal_select"
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(AppealModal(self.values[0]))

class AppealSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(AppealSelect())

class AppealDecisionView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Одобрить (Амнистия)",
        style=discord.ButtonStyle.success,
        emoji="🔓",
        custom_id="bitnes:appeal_approve"
    )
    async def approve_appeal(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.set_field_at(
            len(embed.fields) - 1,
            name="Вердикт Руководства:",
            value=f"🟢 **Апелляция одобрена.** Блокировка снята ({interaction.user.mention})",
            inline=False
        )
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(
        label="Отклонить (Оставить бан)",
        style=discord.ButtonStyle.danger,
        emoji="🔒",
        custom_id="bitnes:appeal_deny"
    )
    async def deny_appeal(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.red()
        embed.set_field_at(
            len(embed.fields) - 1,
            name="Вердикт Руководства:",
            value=f"🔴 **В апелляции отказано.**  ({interaction.user.mention})",
            inline=False
        )
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)



pending_calls: dict[int, dict[str, str]] = {}

class CallServerSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Выберите сервер...",
            min_values=1,
            max_values=1,
            options=GAME_SERVERS,
            custom_id="bitnes:call_server"
        )

    async def callback(self, interaction: discord.Interaction):
        data = pending_calls.setdefault(interaction.user.id, {})
        data["server"] = self.values[0]
        await try_dispatch_call(interaction)

class CallReasonSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Выберите причину вызова",
            min_values=1,
            max_values=1,
            options=CALL_REASONS,
            custom_id="bitnes:call_reason"
        )

    async def callback(self, interaction: discord.Interaction):
        data = pending_calls.setdefault(interaction.user.id, {})
        data["reason"] = self.values[0]
        await try_dispatch_call(interaction)

async def try_dispatch_call(interaction: discord.Interaction):
    data = pending_calls.get(interaction.user.id, {})
    server = data.get("server")
    reason = data.get("reason")

    if not server or not reason:
        missing = "причину вызова" if server else "сервер"
        await interaction.response.send_message(
            f"⏳ Выбрано: **{server or reason}**. Теперь выберите **{missing}** во втором меню.",
            ephemeral=True
        )
        return

    
    pending_calls.pop(interaction.user.id, None)

    embed = discord.Embed(
        title="🔔 СРОЧНЫЙ ВЫЗОВ АДМИНИСТРАЦИИ",
        color=discord.Color.gold(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    embed.set_author(
        name=f"Игрок: {interaction.user.name} (ID: {interaction.user.id})",
        icon_url=interaction.user.display_avatar.url
    )
    embed.add_field(name="🎮 Игровой сервер:", value=f"**{server}**", inline=True)
    embed.add_field(name="🚨 Причина вызова:", value=reason, inline=True)
    embed.add_field(name="Статус:", value="🟡 Ожидает отклика сотрудников", inline=False)
    embed.set_footer(text="BiTNeS • Система экстренных вызовов")

    ping_text = f"🔔 <@&{PING_CLASSIC_ROLE_ID}> На сервер **{server}** поступил новый вызов!"

    await broadcast_embed(
        CALL_ADMIN_CHANNELS,
        content=ping_text,
        embed=embed,
        view=CallAcceptView()
    )
    await interaction.response.send_message(
        f"✅ Вызов отправлен администрации на сервер **{server}** (Причина: *{reason}*).",
        ephemeral=True
    )

class CallAdminView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CallServerSelect())
        self.add_item(CallReasonSelect())

class CallAcceptView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Принять вызов",
        style=discord.ButtonStyle.success,
        emoji="🚓",
        custom_id="bitnes:call_accept"
    )
    async def accept_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.green()
        embed.set_field_at(
            2,
            name="Статус вызова:",
            value=f"✅ Вызов принял {interaction.user.mention}",
            inline=False
        )
        button.label = "Принято"
        button.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)



async def send_discord_log(guild: discord.Guild, main_channel_id: int, embed: discord.Embed):
   
    targets = [TEST_ALL_LOGS_CHANNEL]
    
    
    main_ch = bot.get_channel(main_channel_id)
    if main_ch is not None and main_ch.guild.id == guild.id:
        targets.append(main_channel_id)

    
    for cid in set(targets):
        ch = bot.get_channel(cid)
        if ch is None:
            try:
                ch = await bot.fetch_channel(cid)
            except Exception:
                continue
        if isinstance(ch, discord.TextChannel):
            try:
                await ch.send(embed=embed)
            except Exception:
                pass




@bot.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    if member.bot:
        return

    now = datetime.datetime.now(datetime.timezone.utc)
    guild = member.guild

    if before.channel is None and after.channel is not None:
        embed = discord.Embed(
            title="🔊 Подключение к голосовому каналу",
            description=f"Пользователь {member.mention} зашёл в {after.channel.mention}",
            color=discord.Color.green(),
            timestamp=now
        )
        await send_discord_log(guild, MAIN_VOICE_LOGS, embed)

    elif before.channel is not None and after.channel is None:
        embed = discord.Embed(
            title="🔇 Выход из голосового канала",
            description=f"Пользователь {member.mention} вышел из {before.channel.mention}",
            color=discord.Color.red(),
            timestamp=now
        )
        await send_discord_log(guild, MAIN_VOICE_LOGS, embed)

    elif before.channel != after.channel:
        embed = discord.Embed(
            title="🔀 Перемещение между каналами",
            description=(
                f"Пользователь {member.mention}\n"
                f"**Из:** {before.channel.mention}\n"
                f"**В:** {after.channel.mention}"
            ),
            color=discord.Color.blue(),
            timestamp=now
        )
        await send_discord_log(guild, MAIN_VOICE_LOGS, embed)



@bot.event
async def on_message_delete(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    content = message.content or "*[Пусто / вложение]*"
    embed = discord.Embed(
        title="🗑️ Удаление сообщения",
        description=(
            f"**Автор:** {message.author.mention} (`{message.author.id}`)\n"
            f"**Канал:** {message.channel.mention}\n"
            f"**Содержимое:**\n{content[:1000]}"
        ),
        color=discord.Color.red(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(message.guild, MAIN_TEXT_LOGS, embed)


@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message):
    if before.author.bot or not before.guild or before.content == after.content:
        return

    embed = discord.Embed(
        title="✏️ Изменение сообщения",
        description=(
            f"**Автор:** {before.author.mention}\n"
            f"**Канал:** {before.channel.mention} ([Перейти]({after.jump_url}))\n\n"
            f"**Было:**\n{before.content[:500] or '*[Пусто]*'}\n\n"
            f"**Стало:**\n{after.content[:500] or '*[Пусто]*'}"
        ),
        color=discord.Color.orange(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(before.guild, MAIN_TEXT_LOGS, embed)



@bot.event
async def on_member_join(member: discord.Member):
    embed = discord.Embed(
        title="📥 Участник присоединился к серверу",
        description=(
            f"**Пользователь:** {member.mention} (`{member.id}`)\n"
            f"**Аккаунт создан:** {discord.utils.format_dt(member.created_at, style='R')}"
        ),
        color=discord.Color.green(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    await send_discord_log(member.guild, MAIN_USER_LOGS, embed)


@bot.event
async def on_member_remove(member: discord.Member):
    embed = discord.Embed(
        title="📤 Участник покинул сервер",
        description=f"**Пользователь:** {member.mention} (`{member.name}` | `{member.id}`)",
        color=discord.Color.red(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    await send_discord_log(member.guild, MAIN_USER_LOGS, embed)



@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    now = datetime.datetime.now(datetime.timezone.utc)
    guild = after.guild

    
    if before.nick != after.nick:
        embed = discord.Embed(
            title="🏷️ Изменение никнейма",
            description=(
                f"**Пользователь:** {after.mention}\n"
                f"**Было:** `{before.nick or before.name}`\n"
                f"**Стало:** `{after.nick or after.name}`"
            ),
            color=discord.Color.blue(),
            timestamp=now
        )
        await send_discord_log(guild, MAIN_USER_LOGS, embed)

    
    if before.roles != after.roles:
        added = [r.mention for r in after.roles if r not in before.roles]
        removed = [r.mention for r in before.roles if r not in after.roles]
        changes = []
        if added:
            changes.append(f"**Выданы роли:** {', '.join(added)}")
        if removed:
            changes.append(f"**Сняты роли:** {', '.join(removed)}")

        embed = discord.Embed(
            title="🛡️ Изменение ролей участника",
            description=f"**Пользователь:** {after.mention}\n" + "\n".join(changes),
            color=discord.Color.blurple(),
            timestamp=now
        )
        await send_discord_log(guild, MAIN_MOD_LOGS, embed)

    
    if before.timed_out_until != after.timed_out_until:
        if after.timed_out_until:
            embed = discord.Embed(
                title="⏳ Выдан тайм-аут участнику",
                description=(
                    f"**Пользователь:** {after.mention}\n"
                    f"**Истекает:** {discord.utils.format_dt(after.timed_out_until, style='R')}"
                ),
                color=discord.Color.dark_orange(),
                timestamp=now
            )
        else:
            embed = discord.Embed(
                title="🔊 Тайм-аут снят",
                description=f"**Пользователь:** {after.mention}",
                color=discord.Color.green(),
                timestamp=now
            )
        await send_discord_log(guild, MAIN_MOD_LOGS, embed)


@bot.event
async def on_member_ban(guild: discord.Guild, user: discord.User):
    embed = discord.Embed(
        title="🔨 Блокировка участника (Бан)",
        description=f"**Пользователь:** {user.mention} (`{user.name}` | `{user.id}`)",
        color=discord.Color.dark_red(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(guild, MAIN_MOD_LOGS, embed)


@bot.event
async def on_member_unban(guild: discord.Guild, user: discord.User):
    embed = discord.Embed(
        title="🔓 Разблокировка участника (Разбан)",
        description=f"**Пользователь:** {user.mention} (`{user.name}` | `{user.id}`)",
        color=discord.Color.green(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(guild, MAIN_MOD_LOGS, embed)



@bot.event
async def on_guild_channel_create(channel: discord.abc.GuildChannel):
    embed = discord.Embed(
        title="📁 Создан канал",
        description=f"**Канал:** {channel.mention} (`{channel.name}` | ID: `{channel.id}`)",
        color=discord.Color.green(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(channel.guild, MAIN_MANAGER_LOGS, embed)


@bot.event
async def on_guild_channel_delete(channel: discord.abc.GuildChannel):
    embed = discord.Embed(
        title="🗑️ Удалён канал",
        description=f"**Название:** `{channel.name}` (ID: `{channel.id}`)",
        color=discord.Color.red(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(channel.guild, MAIN_MANAGER_LOGS, embed)


@bot.event
async def on_guild_channel_update(before: discord.abc.GuildChannel, after: discord.abc.GuildChannel):
    if before.name != after.name:
        embed = discord.Embed(
            title="⚙️ Изменён канал",
            description=f"**Канал:** {after.mention}\n**Старое имя:** `{before.name}`\n**Новое имя:** `{after.name}`",
            color=discord.Color.orange(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        await send_discord_log(after.guild, MAIN_MANAGER_LOGS, embed)


@bot.event
async def on_guild_role_create(role: discord.Role):
    embed = discord.Embed(
        title="🆕 Создана роль",
        description=f"**Роль:** {role.mention} (`{role.name}` | ID: `{role.id}`)",
        color=discord.Color.green(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(role.guild, MAIN_MANAGER_LOGS, embed)


@bot.event
async def on_guild_role_delete(role: discord.Role):
    embed = discord.Embed(
        title="🗑️ Удалена роль",
        description=f"**Роль:** `{role.name}` (ID: `{role.id}`)",
        color=discord.Color.red(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(role.guild, MAIN_MANAGER_LOGS, embed)


@bot.event
async def on_guild_role_update(before: discord.Role, after: discord.Role):
    if before.name != after.name or before.permissions != after.permissions:
        embed = discord.Embed(
            title="🛠️ Изменены настройки или права роли",
            description=f"**Роль:** {after.mention} (`{after.name}`)",
            color=discord.Color.gold(),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )
        await send_discord_log(after.guild, MAIN_MOD_LOGS, embed)


@bot.event
async def on_webhooks_update(channel: discord.abc.GuildChannel):
    embed = discord.Embed(
        title="🔗 Обновление вебхуков",
        description=f"Изменены вебхуки в канале {channel.mention} (`{channel.name}`)",
        color=discord.Color.blurple(),
        timestamp=datetime.datetime.now(datetime.timezone.utc)
    )
    await send_discord_log(channel.guild, MAIN_MANAGER_LOGS, embed)



@bot.tree.command(name="setup_apply", description="Отправить панель подачи заявок в состав BiTNeS")
@has_bot_access()
async def setup_apply(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛡️ Набор в команду администрации BiTNeS ",
        description=(
            "Хотите помогать игрокам, следить за порядком на серверах **SCP:SL** и развивать проект вместе с нами?\n\n"
            "**Минимальные требования к кандидатам:**\n"
            "• Возраст от **14 лет**.\n"
            "• Знание правил проекта **BiTNeS** и базовых механик игры.\n"
            "• Адекватность, стрессоустойчивость и наличие рабочего микрофона.\n\n"
            "👇 *Нажмите на кнопку ниже, чтобы заполнить анкету:*"
        ),
        color=discord.Color.blurple()
    )
    embed.set_footer(text="BiTNeS • Кадровый отдел")
    await interaction.channel.send(embed=embed, view=ApplicationLaunchView())
    await interaction.response.send_message("✅ Панель заявок опубликована.", ephemeral=True)

@bot.tree.command(name="setup_support", description="Отправить панель технической поддержки BiTNeS")
@has_bot_access()
async def setup_support(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🌐 Техническая поддержка BiTNeS ",
        description=(
            "Столкнулись с технической проблемой, вопросом по донату или работой бота?\n\n"
            "Создайте обращение, и специалисты **BiTNeS** помогут разобраться в ситуации.\n\n"
            "👇 *Выберите категорию вашего обращения в меню ниже:*"
        ),
        color=discord.Color.blue()
    )
    embed.set_footer(text="BiTNeS • Техническая помощь")
    await interaction.channel.send(embed=embed, view=SupportSelectView())
    await interaction.response.send_message("✅ Панель техподдержки опубликована.", ephemeral=True)

@bot.tree.command(name="setup_complaints", description="Отправить панель жалоб и обращений BiTNeS")
@has_bot_access()
async def setup_complaints(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⚖️ Центр жалоб и обращений BiTNeS ",
        description=(
            "Заметили нарушение правил проекта, некорректное поведение или превышение полномочий? "
            "Оформите официальное обращение.\n\n"
            "⚠️ **Обратите внимание:**\n"
            "• Обращения без доказательств могут быть отклонены без рассмотрения.\n"
            "• Все заявки поступают напрямую руководству в закрытом режиме.\n\n"
            "👇 *Выберите подходящую категорию в списке ниже:*"
        ),
        color=discord.Color.dark_red()
    )
    embed.set_footer(text="BiTNeS • Контроль порядка")
    await interaction.channel.send(embed=embed, view=ComplaintSelectView())
    await interaction.response.send_message("✅ Панель жалоб опубликована.", ephemeral=True)

@bot.tree.command(name="setup_appeals", description="Отправить панель апелляций наказаний BiTNeS")
@has_bot_access()
async def setup_appeals(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⚖️ Раздел апелляций наказаний BiTNeS",
        description=(
            "Считаете, что блокировка была выдана по ошибке, либо признаёте нарушение и просите пересмотреть срок?\n\n"
            "📌 **Правила подачи апелляции:**\n"
            "• Попытка обмана администрации или подделка доказательств влечёт отказ без права пересмотра.\n"
            "• Повторная подача при отказе возможна спустя **14 дней**.\n"
            "• Вердикт Руководства является окончательным.\n\n"
            "👇 *Укажите платформу, где была получена блокировка:*"
        ),
        color=discord.Color.purple()
    )
    embed.set_footer(text="BiTNeS • Апелляционная комиссия")
    await interaction.channel.send(embed=embed, view=AppealSelectView())
    await interaction.response.send_message("✅ Панель апелляций опубликована.", ephemeral=True)

@bot.tree.command(name="setup_call", description="Отправить панель срочного вызова администрации BiTNeS")
@has_bot_access()
async def setup_call(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔔 Экстренный вызов администрации BiTNeS ",
        description=(
            "Если на игровом сервере прямо сейчас происходит нарушение правил, нужна срочная помощь модератора:\n\n"
            "1. Укажите игровой сервер в первом выпадающем списке.\n"
            "2. Выберите причину вызова во втором выпадающем списке.\n\n"
            "⚠️ *За ложные вызовы предусмотрено наказание!*"
        ),
        color=discord.Color.gold()
    )
    embed.set_footer(text="BiTNeS  • Оперативный отклик")
    await interaction.channel.send(embed=embed, view=CallAdminView())
    await interaction.response.send_message("✅ Панель вызова администрации опубликована.", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Бот {bot.user} (ID: {bot.user.id}) успешно запущен для BiTNeS !")

if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Не задан DISCORD_TOKEN в переменных окружения!")
    bot.run(TOKEN)
