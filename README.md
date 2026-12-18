# Discord Full AFK Bot (Python)

## Ciri
- Slash commands: `/join`, `/leave`, `/afk`, `/status`
- Auto-reply apabila bot di-mention
- AFK presence (Idle) dan aktiviti ringkas
- Cubaan reconnect voice setiap 30 saat selepas terputus

## Persediaan Discord
1. Buka https://discord.com/developers/applications dan cipta Application.
2. Dalam tab **Bot**, tambah bot dan salin token. Jangan kongsi token dengan sesiapa.
3. Aktifkan **Message Content Intent** di Bot > Privileged Gateway Intents.
4. Dalam OAuth2 > URL Generator, pilih scopes `bot` dan `applications.commands`.
5. Beri permissions minimum: View Channels, Send Messages, Read Message History, Connect. Jemput bot ke server sendiri.
6. Jika mahu guna `/join`, beri permission Connect pada voice channel yang dituju.

## Jalankan
Pasang Python 3.10+ kemudian:
```bash
pip install -r requirements.txt
```
Tetapkan environment variables:
- `DISCORD_TOKEN` = token bot
- `GUILD_ID` = (pilihan) ID server Discord untuk sync command lebih cepat
- `AUTO_REPLY` = (pilihan) mesej balasan AFK

Kemudian:
```bash
python bot.py
```

Jangan letak token terus dalam kod atau upload ke GitHub. Simpan sebagai Secret/Environment Variable pada platform hosting.

## Hosting percuma
Deploy folder ini ke platform Python hosting yang menyokong proses worker/background dan outbound Discord Gateway + voice UDP. Pelan percuma boleh tidur, tamat kuota atau hentikan worker; 24/7 tidak dijamin. Jangan gunakan laman "Discord bot hosting" yang meminta token akaun pengguna (self-bot); hanya gunakan token bot rasmi daripada Developer Portal.

## Nota
- `/afk` memerlukan permission **Manage Server**.
- Auto-reconnect hanya boleh berfungsi selagi proses hosting masih berjalan dan platform membenarkan sambungan voice.
- Bot ini tidak memainkan audio; ia hanya kekal di voice channel.
