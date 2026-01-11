import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = "8253229926:AAFcJiGh2pA4SRp2ke-w_qAw6KW4S-fb_w4"

# ---------- START COMMAND ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to SSC Scorecard Bot\n\n"
        "📌 Send your SSC Answer Key URL\n"
        "📊 Exams supported: CGL / CHSL / MTS\n\n"
        "⚠️ Unofficial scorecard – for reference only"
    )

# ---------- SCORE LOGIC ----------
def calculate_score(correct, wrong, skipped):
    score = correct * 2 - wrong * 0.5
    return score

# ---------- IMAGE SCORECARD ----------
def create_image(score, correct, wrong, skipped):
    img = Image.new("RGB", (800, 500), "white")
    draw = ImageDraw.Draw(img)

    try:
        font_big = ImageFont.truetype("arial.ttf", 40)
        font = ImageFont.truetype("arial.ttf", 28)
    except:
        font_big = font = ImageFont.load_default()

    draw.text((250, 30), "SSC SCORECARD", fill="black", font=font_big)

    draw.text((100, 120), f"Score     : {score}", fill="black", font=font)
    draw.text((100, 170), f"Correct   : {correct}", fill="green", font=font)
    draw.text((100, 220), f"Wrong     : {wrong}", fill="red", font=font)
    draw.text((100, 270), f"Skipped   : {skipped}", fill="gray", font=font)

    try:
        logo = Image.open("logo.png")
        logo = logo.resize((120, 120))
        img.paste(logo, (600, 50))
    except:
        pass

    path = "scorecard.png"
    img.save(path)
    return path

# ---------- ANSWER KEY HANDLER ----------
async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    await update.message.reply_text("⏳ Processing your scorecard...")

    try:
        r = requests.get(url, timeout=15)
        soup = BeautifulSoup(r.text, "html.parser")

        # ⚠️ THIS PART DEPENDS ON SSC HTML STRUCTURE
        # SAMPLE LOGIC (will need updates if SSC changes site)
        correct = wrong = skipped = 0

        questions = soup.find_all("div", class_="question-pnl")

        for q in questions:
            correct_ans = q.find("td", class_="rightAns")
            student_ans = q.find("td", class_="candidateAns")

            if not student_ans or student_ans.text.strip() == "--":
                skipped += 1
            elif correct_ans.text.strip() == student_ans.text.strip():
                correct += 1
            else:
                wrong += 1

        score = calculate_score(correct, wrong, skipped)

        # TEXT SCORECARD
        text = (
            "📊 *SSC SCORECARD*\n\n"
            f"Score     : {score}\n"
            f"Correct   : {correct}\n"
            f"Wrong     : {wrong}\n"
            f"Skipped   : {skipped}\n\n"
            "⚠️ Unofficial result"
        )

        await update.message.reply_text(text, parse_mode="Markdown")

        # IMAGE SCORECARD
        image_path = create_image(score, correct, wrong, skipped)
        await update.message.reply_photo(photo=open(image_path, "rb"))

    except Exception as e:
        await update.message.reply_text(
            "❌ Failed to process answer key.\n"
            "Possible reasons:\n"
            "- Invalid URL\n"
            "- SSC site structure changed\n"
            "- Server timeout"
        )

# ---------- MAIN ----------
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_url))

app.run_polling()