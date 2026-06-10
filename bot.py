import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = "8530091555:AAGFjwU7iYaVLBnqd6ay6XfQY_1LFqeWapw"

logging.basicConfig(level=logging.INFO)

# Data tanaman per user
user_plants = {}

TANAMAN_DIKENAL = ["bayam", "pakcoy", "selada", "tomat", "kangkung", "sawi"]
PPM_RULES = {
    "bayam": (600, 800),
    "pakcoy": (700, 900),
    "selada": (500, 700),
    "tomat": (1200, 1600),
    "kangkung": (500, 700),
    "sawi": (600, 800)
}
UMUR_PANEN = {
    "bayam": 30,
    "pakcoy": 35,
    "selada": 40,
    "tomat": 75,
    "kangkung": 25,
    "sawi": 35
}

def recommend_ppm(plant_name, current_ppm=None):
    plant_name = plant_name.lower()
    if plant_name not in PPM_RULES:
        return f"❌ Tanaman '{plant_name}' tidak dikenal. Gunakan: {', '.join(TANAMAN_DIKENAL)}"
    low, high = PPM_RULES[plant_name]
    if current_ppm is None:
        return f"🌱 Rekomendasi PPM untuk {plant_name}: {low} - {high}"
    if current_ppm < low:
        return f"⚠️ PPM terlalu rendah ({current_ppm}). Tambah nutrisi hingga {low}-{high}."
    elif current_ppm > high:
        return f"⚠️ PPM terlalu tinggi ({current_ppm}). Tambah air hingga {low}-{high}."
    else:
        return f"✅ PPM ideal ({current_ppm}) dalam rentang {low}-{high}."

def estimate_harvest(plant_name, age_days):
    plant_name = plant_name.lower()
    total = UMUR_PANEN.get(plant_name, 45)
    remaining = total - age_days
    if remaining <= 0:
        return f"🎉 Tanaman siap panen! (umur {age_days} hari)"
    else:
        return f"📆 Estimasi panen dalam {remaining} hari lagi. Total umur panen: {total} hari."

def detect_damage(plant_name, age_days, ppm):
    plant_name = plant_name.lower()
    issues = []
    if plant_name in PPM_RULES:
        low, high = PPM_RULES[plant_name]
        if ppm < low * 0.7:
            issues.append("🔴 Nutrisi sangat kurang -> daun kuning, pertumbuhan lambat")
        elif ppm > high * 1.3:
            issues.append("🔴 Overdosis nutrisi -> akar terbakar, ujung daun coklat")
    max_age = UMUR_PANEN.get(plant_name, 45) + 10
    if age_days > max_age:
        issues.append("⚠️ Tanaman sudah melebihi masa panen, mungkin membusuk")
    return "✅ Kondisi tanaman normal." if not issues else "\n".join(issues)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌱 *Selamat datang di Bot Tanaman Hidroponik!*\n\n"
        "Gunakan perintah:\n"
        "/tambah <nama> <umur_hari> <ppm> → contoh: /tambah bayam 10 650\n"
        "/lihat → lihat data tanamanmu\n"
        "/rekomendasi → saran PPM\n"
        "/panen → estimasi sisa waktu panen\n"
        "/cek → deteksi kondisi rusak\n"
        "/bantuan → bantuan\n\n"
        "Pertama, tambah dulu tanaman dengan /tambah",
        parse_mode="Markdown"
    )

async def tambah(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    args = context.args
    if len(args) < 3:
        await update.message.reply_text("Format: /tambah <nama> <umur_hari> <ppm>\nContoh: /tambah bayam 10 650")
        return
    plant_name = args[0].lower()
    try:
        age = int(args[1])
        ppm = int(args[2])
    except ValueError:
        await update.message.reply_text("Umur dan PPM harus angka!")
        return
    if plant_name not in TANAMAN_DIKENAL:
        await update.message.reply_text(f"Tanaman '{plant_name}' tidak dikenal. Pilih: {', '.join(TANAMAN_DIKENAL)}")
        return
    user_plants[user_id] = {"nama": plant_name, "umur": age, "ppm": ppm}
    await update.message.reply_text(f"✅ Tanaman {plant_name} (umur {age} hari, PPM {ppm}) berhasil ditambahkan!")

async def lihat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_plants.get(user_id)
    if not data:
        await update.message.reply_text("Belum ada data. Gunakan /tambah dulu.")
        return
    await update.message.reply_text(
        f"🌿 *Tanaman:* {data['nama']}\n"
        f"📆 *Umur:* {data['umur']} hari\n"
        f"💧 *PPM:* {data['ppm']}\n"
        f"📌 *Status:* {detect_damage(data['nama'], data['umur'], data['ppm'])}",
        parse_mode="Markdown"
    )

async def rekomendasi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_plants.get(user_id)
    if not data:
        await update.message.reply_text("Tambahkan tanaman dulu dengan /tambah")
        return
    msg = recommend_ppm(data['nama'], data['ppm'])
    await update.message.reply_text(msg)

async def panen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_plants.get(user_id)
    if not data:
        await update.message.reply_text("Tambahkan tanaman dulu")
        return
    msg = estimate_harvest(data['nama'], data['umur'])
    await update.message.reply_text(msg)

async def cek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = user_plants.get(user_id)
    if not data:
        await update.message.reply_text("Tambahkan tanaman dulu")
        return
    msg = detect_damage(data['nama'], data['umur'], data['ppm'])
    await update.message.reply_text(msg)

async def bantuan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/tambah <nama> <umur> <ppm> - tambah data tanaman\n"
        "/lihat - lihat data tanaman\n"
        "/rekomendasi - rekomendasi PPM\n"
        "/panen - estimasi panen\n"
        "/cek - deteksi kondisi rusak\n"
        "/bantuan - pesan ini"
    )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tambah", tambah))
    app.add_handler(CommandHandler("lihat", lihat))
    app.add_handler(CommandHandler("rekomendasi", rekomendasi))
    app.add_handler(CommandHandler("panen", panen))
    app.add_handler(CommandHandler("cek", cek))
    app.add_handler(CommandHandler("bantuan", bantuan))
    print("Bot started. Press Ctrl+C to stop.")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()