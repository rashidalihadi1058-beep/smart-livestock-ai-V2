"""Smart Livestock AI — multilingual Streamlit app (Secrets-only API key)."""
from pathlib import Path
import os
import json
import base64
import io
import streamlit as st

try:
    from groq import Groq
except Exception:
    Groq = None

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "logo.png"
VIDEO_DIR = BASE / "assets" / "videos"
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
PROFILES_FILE = BASE / "assets" / "animal_profiles.json"

TEXT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")

T = {
    "English": {
        "title": "Smart Livestock AI",
        "tag": "Smarter care. Healthier livestock. Better farming.",
        "home": "Home",
        "tips": "Tips & Videos",
        "assistant": "AI Assistant",
        "profile": "Animal Profile",
        "quiz": "Quiz",
        "team": "Developers",
        "welcome": "Welcome to Smart Livestock AI",
        "intro": "Your digital companion for livestock care, animal nutrition, health awareness and farm biosecurity.",
        "high_title": "How this app helps",
        "high": [
            "Learn about common livestock health concerns.",
            "Build practical prevention, hygiene and biosecurity habits.",
            "Explore animal-care knowledge through tips and a quiz.",
            "Use text, voice input or a photo for preliminary guidance when available.",
        ],
        "tips_title": "Preventive livestock care",
        "prevent": "Preventive tips",
        "prevent_items": [
            "Keep sheds, feeding areas and equipment clean and dry.",
            "Provide clean drinking water and fresh, properly stored feed.",
            "Keep newly arrived animals separate and observe them before mixing with the herd.",
            "Follow vaccination and parasite-control schedules advised by a veterinarian.",
            "Separate sick animals and contact a veterinarian promptly.",
            "Use gloves and protective clothing around sick animals. Do not handle carcasses; seek veterinary or local-authority advice for safe disposal.",
            "Limit unnecessary visitors, clean shared equipment and control pests.",
        ],
        "human": "Human health precautions",
        "human_items": [
            "Boil or properly pasteurize milk before drinking; avoid raw milk.",
            "Wash hands with soap after touching animals, manure or animal equipment.",
            "Clean and sanitize milk containers and utensils.",
            "Do not slaughter or handle an animal that died unexpectedly or appears seriously ill; contact a veterinarian or local authority.",
            "Keep food and drinking water away from animal waste.",
            "Seek medical advice after concerning exposure or if you become unwell.",
        ],
        "videos": "Videos",
        "ask_title": "Ask Smart Livestock AI",
        "ask_help": "Describe the animal, age, symptoms, how long they have been present, and current feed. Do not delay veterinary care for serious symptoms.",
        "question": "Your question",
        "placeholder": "Example: What should I do if a goat stops eating?",
        "ask": "Get AI Guidance",
        "answer": "AI guidance",
        "api_missing": "AI service is temporarily unavailable. Please configure GROQ_API_KEY in hosting Secrets.",
        "api_error": "The AI service could not complete the request. Try again later or contact a qualified veterinarian.",
        "disclaimer": "Educational guidance only—not a diagnosis or treatment plan. A qualified veterinarian should assess illness and decide treatment.",
        "voice": "Voice input",
        "voice_help": "Record a question with your microphone or upload audio.",
        "audio": "Record or upload audio",
        "transcribe": "Transcribe and answer",
        "voice_status": "Voice guidance",
        "voice_missing": "Voice input is unavailable or could not be processed. You can type your question instead.",
        "photo": "Photo / Camera",
        "photo_help": "Upload an animal photo or use your device camera for preliminary visual observations.",
        "photo_input": "Upload or capture a photo",
        "photo_button": "Review photo",
        "photo_status": "Photo guidance",
        "photo_missing": "Image guidance is unavailable. Describe what you observe in the text assistant and consult a veterinarian.",
        "photo_disclaimer": "Photo observations are preliminary and may be inaccurate. They cannot confirm disease or replace an in-person veterinary examination.",
        "profile_title": "Animal Profile",
        "profile_help": "Add and manage individual livestock profiles for quick reference.",
        "animal_name": "Animal Name / Tag ID",
        "animal_species": "Species",
        "animal_age": "Age",
        "animal_weight": "Weight (kg)",
        "animal_notes": "Health / Vaccination Notes",
        "save_profile": "Save Animal Profile",
        "profile_saved": "Animal profile saved.",
        "profile_missing": "Please enter at least an Animal Name or Tag ID.",
        "saved_profiles": "Saved Profiles",
        "no_profiles": "No animal profiles saved yet.",
        "delete_profile": "Delete",
        "quiz_title": "Livestock health & biosecurity quiz",
        "quiz_help": "Choose one answer for each question, then submit your quiz.",
        "submit": "Submit Quiz",
        "score": "Your score",
        "feedback": [
            "Keep learning—review the tips and try again.",
            "Good effort! Keep building your livestock-care knowledge.",
            "Excellent work! You understand key prevention principles.",
        ],
        "quiz_result": "You answered {correct} out of {total} correctly.",
        "quiz_incomplete": "Please answer every question before submitting.",
        "team_title": "Meet the team",
        "team_note": "Project development team",
        "lead": "Software Developer / Team Lead",
        "member": "Team Member",
        "footer": "Smart Livestock AI • Educational livestock-care support",
        "empty": "Please enter a question first.",
        "no_audio": "Please record or upload an audio file first.",
        "no_photo": "Please upload or capture a photo first.",
    },
    "اردو": {
        "title": "اسمارٹ لائیوسٹاک اے آئی",
        "tag": "بہتر دیکھ بھال، صحت مند مویشی، بہتر فارمنگ",
        "home": "صفحۂ اول",
        "tips": "احتیاطی تدابیر اور ویڈیوز",
        "assistant": "مصنوعی ذہانت معاون",
        "profile": "جانور کی پروفائل",
        "quiz": "سوالات",
        "team": "ترقیاتی ٹیم",
        "welcome": "اسمارٹ لائیوسٹاک اے آئی میں خوش آمدید",
        "intro": "مویشیوں کی دیکھ بھال، خوراک، صحت سے متعلق آگاہی اور فارم کی حفاظت کے لیے آپ کا ڈیجیٹل معاون۔",
        "high_title": "یہ ایپ کس طرح مدد کرتی ہے؟",
        "high": [
            "مویشیوں کی عام صحت کے مسائل کے بارے میں تعلیمی رہنمائی حاصل کریں۔",
            "بیماریوں سے بچاؤ، صفائی اور حفاظتی اصول سیکھیں۔",
            "مختصر ہدایات اور سوالات کے ذریعے جانوروں کی دیکھ بھال کا علم بڑھائیں۔",
            "دستیابی کی صورت میں تحریر، آواز یا تصویر سے ابتدائی رہنمائی حاصل کریں۔",
        ],
        "tips_title": "مویشیوں کی احتیاطی دیکھ بھال",
        "prevent": "احتیاطی تدابیر",
        "prevent_items": [
            "جانوروں کے باڑے، خوراک کی جگہ اور سامان کو صاف اور خشک رکھیں۔",
            "صاف پانی اور تازہ، مناسب طریقے سے محفوظ خوراک فراہم کریں۔",
            "نئے جانوروں کو ریوڑ میں شامل کرنے سے پہلے الگ رکھیں اور نگرانی کریں۔",
            "ویٹرنری ڈاکٹر کے مشورے کے مطابق ویکسین اور پیراسائٹ کنٹرول کا شیڈول اپنائیں۔",
            "بیمار جانور کو الگ رکھیں اور فوری طور پر ویٹرنری ڈاکٹر سے رابطہ کریں۔",
            "بیمار جانور کو سنبھالتے وقت دستانے اور حفاظتی لباس پہنیں۔ مردہ جانور کو نہ چھیڑیں؛ محفوظ تلفی کے لیے متعلقہ ماہر یا ادارے سے رہنمائی لیں۔",
            "غیر ضروری افراد کی آمد محدود کریں، مشترکہ سامان صاف کریں اور کیڑوں پر قابو رکھیں۔",
        ],
        "human": "انسانی صحت کے لیے احتیاط",
        "human_items": [
            "دودھ پینے سے پہلے اسے اچھی طرح ابالیں یا پاسچرائز کریں؛ کچا دودھ استعمال نہ کریں۔",
            "جانور، گوبر یا سامان کو چھونے کے بعد صابن سے ہاتھ دھوئیں۔",
            "دودھ کے برتنوں اور دیگر سامان کو اچھی طرح صاف کریں۔",
            "اچانک مرنے یا شدید بیمار جانور کو ذبح یا نہ سنبھالیں؛ ویٹرنری ڈاکٹر یا متعلقہ ادارے سے رابطہ کریں۔",
            "کھانے پینے کی اشیا اور پانی کو جانوروں کے فضلے سے دور رکھیں۔",
            "تشویش ناک رابطے کے بعد یا طبیعت خراب ہونے پر ڈاکٹر سے مشورہ کریں۔",
        ],
        "videos": "ویڈیوز",
        "ask_title": "اسمارٹ لائیوسٹاک اے آئی سے سوال کریں",
        "ask_help": "جانور کی قسم، عمر، علامات، علامات کی مدت اور موجودہ خوراک بتائیں۔ سنگین علامات کی صورت میں ویٹرنری علاج میں تاخیر نہ کریں۔",
        "question": "اپنا سوال لکھیں",
        "placeholder": "مثال: اگر بکری کھانا چھوڑ دے تو کیا کرنا چاہیے؟",
        "ask": "اے آئی سے رہنمائی حاصل کریں",
        "answer": "اے آئی کی رہنمائی",
        "api_missing": "اے آئی سروس عارضی طور پر دستیاب نہیں۔ براہِ کرم Secrets میں GROQ_API_KEY شامل کریں۔",
        "api_error": "اے آئی سروس اس وقت جواب نہیں دے سکی۔ بعد میں کوشش کریں یا مستند ویٹرنری ڈاکٹر سے رابطہ کریں۔",
        "disclaimer": "یہ صرف تعلیمی رہنمائی ہے، تشخیص یا علاج کا متبادل نہیں۔ بیماری کی جانچ اور علاج کا فیصلہ مستند ویٹرنری ڈاکٹر کرے۔",
        "voice": "آواز کے ذریعے سوال",
        "voice_help": "مائیکروفون سے سوال ریکارڈ کریں یا آڈیو فائل اپ لوڈ کریں۔",
        "audio": "آڈیو ریکارڈ یا اپ لوڈ کریں",
        "transcribe": "آواز سمجھ کر جواب دیں",
        "voice_status": "آواز سے حاصل کردہ رہنمائی",
        "voice_missing": "آواز کی سہولت دستیاب نہیں یا آڈیو پر کارروائی نہیں ہو سکی۔ آپ سوال تحریر میں بھیج سکتے ہیں۔",
        "photo": "تصویر یا کیمرہ",
        "photo_help": "جانور کی تصویر اپ لوڈ کریں یا ابتدائی مشاہدے کے لیے اپنے آلے کا کیمرہ استعمال کریں۔",
        "photo_input": "تصویر اپ لوڈ کریں یا کھینچیں",
        "photo_button": "تصویر کا جائزہ لیں",
        "photo_status": "تصویر سے رہنمائی",
        "photo_missing": "تصویر کا تجزیہ فی الحال دستیاب نہیں۔ اپنی مشاہدہ کردہ علامات تحریری معاون کو بتائیں اور ویٹرنری ڈاکٹر سے رابطہ کریں۔",
        "photo_disclaimer": "تصویر سے حاصل ہونے والا مشاہدہ ابتدائی اور غلطی کا امکان رکھنے والا ہے۔ یہ بیماری کی تصدیق یا بالمشافہ معائنے کا متبادل نہیں۔",
        "profile_title": "جانور کی پروفائل",
        "profile_help": "جانوروں کی تفصیل اور پروفائل محفوظ کریں۔",
        "animal_name": "جانور کا نام یا ٹیگ نمبر",
        "animal_species": "قسم",
        "animal_age": "عمر",
        "animal_weight": "وزن (کلوگرام)",
        "animal_notes": "صحت / ویکسینیشن نوٹس",
        "save_profile": "پروفائل محفوظ کریں",
        "profile_saved": "جانور کی پروفائل محفوظ ہوگئی۔",
        "profile_missing": "براہِ کرم کم از کم جانور کا نام یا ٹیگ نمبر لکھیں۔",
        "saved_profiles": "محفوظ پروفائلز",
        "no_profiles": "ابھی کوئی پروفائل محفوظ نہیں ہے۔",
        "delete_profile": "حذف کریں",
        "quiz_title": "مویشیوں کی صحت اور حفاظتی اصولوں کے سوالات",
        "quiz_help": "ہر سوال کا ایک جواب منتخب کریں، پھر کوئز جمع کروائیں۔",
        "submit": "جوابات جمع کروائیں",
        "score": "آپ کا نتیجہ",
        "feedback": [
            "سیکھنا جاری رکھیں، ہدایات کا دوبارہ مطالعہ کرکے کوشش کریں۔",
            "اچھی کوشش! مویشیوں کی دیکھ بھال کا علم بڑھاتے رہیں۔",
            "بہترین! آپ بیماریوں سے بچاؤ کے اہم اصول سمجھتے ہیں۔",
        ],
        "quiz_result": "آپ نے {total} میں سے {correct} سوالات کے درست جواب دیے۔",
        "quiz_incomplete": "کوئز جمع کروانے سے پہلے تمام سوالات کے جواب دیں۔",
        "team_title": "ہماری ٹیم",
        "team_note": "منصوبے کی ترقیاتی ٹیم",
        "lead": "سافٹ ویئر ڈویلپر / ٹیم لیڈ",
        "member": "ٹیم ممبر",
        "footer": "اسمارٹ لائیوسٹاک اے آئی • مویشیوں کی دیکھ بھال کے لیے تعلیمی معاون",
        "empty": "براہِ کرم پہلے اپنا سوال لکھیں۔",
        "no_audio": "براہِ کرم پہلے آڈیو ریکارڈ یا اپ لوڈ کریں۔",
        "no_photo": "براہِ کرم پہلے تصویر اپ لوڈ کریں یا کھینچیں۔",
    },
    "Roman Urdu": {
        "title": "Smart Livestock AI",
        "tag": "Behtar dekh bhaal, sehatmand maweshī, behtar farming",
        "home": "Home",
        "tips": "Ehtiyati Tadabeer aur Videos",
        "assistant": "AI Madadgar",
        "profile": "Animal Profile",
        "quiz": "Quiz",
        "team": "Developers",
        "welcome": "Smart Livestock AI mein khush aamdeed",
        "intro": "Maweshiyon ki dekh bhaal, ghiza, sehat ki maloomat aur farm ki hifazat ke liye aap ka digital madadgar.",
        "high_title": "Yeh app kis tarah madad karti hai?",
        "high": [
            "Maweshiyon ke aam sehat ke masail par taleemi rehnumai hasil karein.",
            "Bimari se bachao, safai aur biosecurity ke usool seekhein.",
            "Tips aur quiz se janwaron ki dekh bhaal ka ilm barhayein.",
            "Sahulat mojood ho to text, awaaz ya tasveer se ibtidai rehnumai lein.",
        ],
        "tips_title": "Maweshiyon ki ehtiyati dekh bhaal",
        "prevent": "Ehtiyati Tips",
        "prevent_items": [
            "Janwaron ke baare, charay ki jagah aur saman saaf aur khushk rakhein.",
            "Saaf pani aur taza, theek tarah mehfooz ghiza dein.",
            "Naye janwar ko rewar mein milane se pehle alag rakhein aur mushahida karein.",
            "Veterinary doctor ke mashwaray se vaccination aur parasites control ka schedule apnayein.",
            "Beemar janwar ko alag rakhein aur jald veterinary doctor se rabta karein.",
            "Beemar janwar ko sambhalte waqt dastanay aur hifazati libas pehnein. Murda janwar ko na chhuyein; safe disposal ke liye mahir ya idaray se rehnumai lein.",
            "Ghair zaroori logon ki amad kam rakhein, mushtarka saman saaf karein aur keeron par qaboo rakhein.",
        ],
        "human": "Insani Sehat ke Liye Ehtiyat",
        "human_items": [
            "Doodh peenay se pehle achhi tarah ubaalein ya pasteurize karein; kacha doodh na piyein.",
            "Janwar, gobar ya saman ko chhoone ke baad sabun se haath dhoyein.",
            "Doodh ke bartanon aur doosray saman ko achhi tarah saaf karein.",
            "Achanak marne ya shadeed beemar janwar ko zibah ya handle na karein; veterinary doctor ya mutaliqa idaray se rabta karein.",
            "Khanay peenay ki cheezein aur pani janwaron ke waste se door rakhein.",
            "Tashweesh-naak rabtay ke baad ya tabiyat kharab honay par doctor se mashwara karein.",
        ],
        "videos": "Videos",
        "ask_title": "Smart Livestock AI se sawal karein",
        "ask_help": "Janwar ki qisam, umar, alamat, alamat ki muddat aur mojooda ghiza batayein. Sangin alamat hon to veterinary care mein dair na karein.",
        "question": "Apna sawal likhein",
        "placeholder": "Misal: Agar bakri khana chhor de to kya karna chahiye?",
        "ask": "AI se Rehnumai Hasil Karein",
        "answer": "AI ki Rehnumai",
        "api_missing": "AI service filhal dastiyab nahin. Secrets mein GROQ_API_KEY add karein.",
        "api_error": "AI service abhi jawab nahin de saki. Baad mein koshish karein ya qualified veterinary doctor se rabta karein.",
        "disclaimer": "Yeh sirf taleemi rehnumai hai, tashkhees ya ilaaj ka badal nahin. Bimari ki jaanch aur ilaaj ka faisla qualified veterinary doctor kare.",
        "voice": "Awaaz se sawal",
        "voice_help": "Microphone se sawal record karein ya audio file upload karein.",
        "audio": "Audio record ya upload karein",
        "transcribe": "Awaaz samajh kar jawab dein",
        "voice_status": "Awaaz se hasil rehnumai",
        "voice_missing": "Voice input dastiyab nahin ya audio process nahin ho saka. Aap sawal text mein likh sakte hain.",
        "photo": "Tasveer / Camera",
        "photo_help": "Janwar ki tasveer upload karein ya ibtidai mushahiday ke liye device camera istemal karein.",
        "photo_input": "Tasveer upload karein ya khainchein",
        "photo_button": "Tasveer ka jaiza lein",
        "photo_status": "Tasveer se rehnumai",
        "photo_missing": "Tasveer ka tajziya filhal dastiyab nahin. Alamat text assistant ko batayein aur veterinary doctor se rabta karein.",
        "photo_disclaimer": "Tasveer ka mushahida ibtidai hai aur ghalat bhi ho sakta hai. Yeh bimari ki tasdeeq ya veterinary muainay ka badal nahin.",
        "profile_title": "Animal Profile",
        "profile_help": "Janwaron ki profile add aur save karein.",
        "animal_name": "Animal Name / Tag ID",
        "animal_species": "Species",
        "animal_age": "Age",
        "animal_weight": "Weight (kg)",
        "animal_notes": "Health / Vaccination Notes",
        "save_profile": "Save Animal Profile",
        "profile_saved": "Animal profile save ho gayi.",
        "profile_missing": "Kam az kam Animal Name ya Tag ID likhein.",
        "saved_profiles": "Saved Profiles",
        "no_profiles": "Abhi koi profile save nahin hai.",
        "delete_profile": "Delete",
        "quiz_title": "Livestock Sehat aur Biosecurity Quiz",
        "quiz_help": "Har sawal ka aik jawab chunein, phir quiz submit karein.",
        "submit": "Quiz Submit Karein",
        "score": "Aap ka Score",
        "feedback": [
            "Seekhna jari rakhein; tips dobara parh kar koshish karein.",
            "Achhi koshish! Maweshiyon ki dekh bhaal ka ilm barhate rahein.",
            "Shabash! Aap bachao ke aham usool samajhte hain.",
        ],
        "quiz_result": "Aap ne {total} mein se {correct} sawalon ke durust jawab diye.",
        "quiz_incomplete": "Quiz submit karne se pehle tamam sawalon ke jawab dein.",
        "team_title": "Hamari Team",
        "team_note": "Project ki development team",
        "lead": "Software Developer / Team Lead",
        "member": "Team Member",
        "footer": "Smart Livestock AI • Maweshiyon ki dekh bhaal ke liye taleemi madad",
        "empty": "Pehle apna sawal likhein.",
        "no_audio": "Pehle audio record ya upload karein.",
        "no_photo": "Pehle tasveer upload karein ya khainchein.",
    },
}

QUIZ = {
    "English": [
        ("What is the safest first step when a new animal arrives?", ["Mix it with the herd immediately", "Keep it separate and observe it", "Stop giving it water", "Move it between sheds"], 1),
        ("Why should drinking water be clean?", ["To support animal health", "To reduce feeding time", "To replace all feed", "To avoid cleaning sheds"], 0),
        ("What should you do with a sick animal?", ["Hide the symptoms", "Mix it with young animals", "Separate it and contact a veterinarian", "Stop observing it"], 2),
        ("Which practice helps reduce infection spread?", ["Share dirty tools", "Clean shared equipment", "Allow unrestricted visitors", "Store feed beside manure"], 1),
        ("What should be done before drinking milk?", ["Drink it raw", "Leave it uncovered", "Boil or pasteurize it", "Mix it with untreated water"], 2),
    ],
    "اردو": [
        ("نئے جانور کے آنے پر پہلا محفوظ قدم کیا ہے؟", ["اسے فوراً ریوڑ میں شامل کریں", "اسے الگ رکھ کر نگرانی کریں", "اسے پانی دینا بند کریں", "اسے مختلف باڑوں میں منتقل کریں"], 1),
        ("پینے کا پانی صاف کیوں ہونا چاہیے؟", ["جانور کی صحت کے لیے", "خوراک کا وقت کم کرنے کے لیے", "تمام خوراک کی جگہ لینے کے لیے", "باڑے کی صفائی سے بچنے کے لیے"], 0),
        ("بیمار جانور کے ساتھ کیا کرنا چاہیے؟", ["علامات چھپائیں", "اسے چھوٹے جانوروں کے ساتھ رکھیں", "اسے الگ کرکے ویٹرنری ڈاکٹر سے رابطہ کریں", "اس کی نگرانی بند کردیں"], 2),
        ("انفیکشن کا پھیلاؤ کم کرنے کے لیے کیا کریں؟", ["گندے اوزار مشترکہ استعمال کریں", "مشترکہ سامان صاف کریں", "ہر شخص کو آنے دیں", "خوراک گوبر کے پاس رکھیں"], 1),
        ("دودھ پینے سے پہلے کیا کرنا چاہیے؟", ["کچا دودھ پینا", "دودھ کھلا چھوڑنا", "دودھ ابالنا یا پاسچرائز کرنا", "غیر صاف پانی ملانا"], 2),
    ],
    "Roman Urdu": [
        ("Naya janwar aaye to pehla mehfooz qadam kya hai?", ["Foran rewar mein mila dein", "Alag rakh kar mushahida karein", "Pani dena band karein", "Mukhtalif baaron mein le jayein"], 1),
        ("Peenay ka pani saaf kyun hona chahiye?", ["Janwar ki sehat ke liye", "Ghiza ka waqt kam karne ke liye", "Tamam ghiza ki jagah lene ke liye", "Baara saaf karne se bachne ke liye"], 0),
        ("Beemar janwar ke sath kya karna chahiye?", ["Alamat chhupayein", "Chhotay janwaron ke sath rakhein", "Alag kar ke veterinary doctor se rabta karein", "Mushahida band kar dein"], 2),
        ("Infection ka phailao kam karne ke liye kya karein?", ["Ganday auzar share karein", "Mushtarka saman saaf karein", "Har shakhs ko aane dein", "Ghiza gobar ke paas rakhein"], 1),
        ("Doodh peenay se pehle kya karna chahiye?", ["Kacha doodh peena", "Doodh khula chhorna", "Doodh ubaalna ya pasteurize karna", "Ghair saaf pani milana"], 2),
    ],
}

TEAM = [
    ("Rashid Ali", "lead"),
    ("Muhammad Hasnain", "member"),
    ("Abdul Wasay Khan", "member"),
    ("Tahir Shah", "member"),
    ("Hania Saleem", "member"),
    ("Sarba Sonia", "member"),
]

st.set_page_config(page_title="Smart Livestock AI", page_icon="🐄", layout="wide")


def get_groq_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            val = str(st.secrets["GROQ_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass

    try:
        for section in ("groq", "api", "keys", "secrets"):
            if section in st.secrets and isinstance(st.secrets[section], dict):
                val = str(st.secrets[section].get("GROQ_API_KEY", "")).strip()
                if val:
                    return val
    except Exception:
        pass

    return (os.getenv("GROQ_API_KEY") or "").strip()


st.markdown(
    """
<style>
.stApp {
    background: linear-gradient(180deg, #0B1914 0%, #10241D 100%);
    color: #FFFFFF;
}
h1, h2, h3, h4, p, label, span, .stMarkdown, .stCaption {
    color: #FFFFFF !important;
}
div[data-testid="stMetricValue"], div[data-testid="stMetricLabel"] {
    color: #FFFFFF !important;
}

/* Alerts / info / warning / success bars (fixes white bar under Saved Profiles) */
div[data-testid="stAlert"],
div[data-testid="stAlert"] > div,
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stNotification"],
div[data-testid="stNotification"] * {
    background-color: #132C22 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border-color: rgba(74, 222, 128, 0.55) !important;
}

/* All standard, form submit & download buttons */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button,
div[data-testid="stForm"] button {
    background-color: #15803D !important;
    color: #FFFFFF !important;
    border: 1.5px solid #4ADE80 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}
.stButton > button *,
.stDownloadButton > button *,
[data-testid="stFormSubmitButton"] > button *,
div[data-testid="stForm"] button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stForm"] button:hover {
    background-color: #16A34A !important;
    color: #FFFFFF !important;
}

/* File uploader dropzone & Browse files button */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
    background-color: #132C22 !important;
    border: 1.5px dashed #4ADE80 !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
}
[data-testid="stFileUploader"] section *,
[data-testid="stFileUploaderDropzone"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stBaseButton-secondary"] {
    background-color: #166534 !important;
    color: #FFFFFF !important;
    border: 1.5px solid #4ADE80 !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
}
[data-testid="stFileUploader"] button *,
[data-testid="stFileUploaderDropzone"] button *,
[data-testid="stBaseButton-secondary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Inputs, textareas, selectboxes */
[data-testid="stExpander"],
.stTextInput > div > div,
.stTextArea > div > div,
div[data-baseweb="select"] > div {
    background-color: #132C22 !important;
    border-color: rgba(74, 222, 128, 0.45) !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
}
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input,
div[data-baseweb="select"] span {
    background-color: #132C22 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    caret-color: #4ADE80 !important;
}
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stTextInput"] input::placeholder {
    color: #B7C9C0 !important;
    -webkit-text-fill-color: #B7C9C0 !important;
}

.sl-panel {
    border: 1px solid rgba(212, 155, 39, 0.35);
    border-radius: 18px;
    padding: 16px;
    background-color: #132c22;
    margin-bottom: 12px;
}
.sl-footer {
    text-align: center;
    opacity: .85;
    padding: 16px 0 6px 0;
    color: #FFFFFF !important;
}
</style>
""",
    unsafe_allow_html=True,
)


def load_profiles():
    if not PROFILES_FILE.is_file():
        return []
    try:
        data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_profiles(profiles):
    try:
        PROFILES_FILE.write_text(json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def client_or_none():
    key = get_groq_api_key()
    if not key or Groq is None:
        return None
    try:
        return Groq(api_key=key)
    except Exception:
        return None


def save_uploaded_videos(files):
    if not files:
        return 0
    saved = 0
    for item in files:
        name = Path(getattr(item, "name", "video.mp4")).name
        suffix = Path(name).suffix.lower()
        if suffix not in {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}:
            continue
        target = VIDEO_DIR / name
        stem, ext, n = target.stem, target.suffix, 1
        while target.exists():
            target = VIDEO_DIR / f"{stem}_{n}{ext}"
            n += 1
        data = item.getvalue() if hasattr(item, "getvalue") else Path(item).read_bytes()
        target.write_bytes(data)
        saved += 1
    return saved


def video_files():
    return sorted([
        p for p in VIDEO_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}
    ])


def answer_text(question, lang):
    t = T[lang]
    if not question or not question.strip():
        return t["empty"]
    c = client_or_none()
    if c is None:
        return t["api_missing"]
    instruction = {
        "English": "Answer only in English.",
        "اردو": "جواب صرف اردو زبان میں دیں۔",
        "Roman Urdu": "Jawab sirf Roman Urdu mein dein.",
    }[lang]
    system = (
        "You are an educational livestock-care assistant. Give cautious husbandry and prevention guidance. "
        "Do not diagnose definitively, prescribe medicines or drug dosages. For severe or worsening symptoms, "
        "breathing difficulty, inability to stand, suspected poisoning or sudden death, advise prompt veterinary care. "
        + instruction
    )
    system += (
        " Always reply in the exact same language and script as the user's input "
        "(Urdu script for Urdu, Roman Urdu for Roman Urdu, English for English)."
    )
    try:
        r = c.chat.completions.create(
            model=TEXT_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": question.strip()}],
            temperature=0.3,
            max_tokens=850,
        )
        return r.choices[0].message.content or t["api_error"]
    except Exception:
        return t["api_error"]


def voice_answer(audio_file, lang):
    t = T[lang]
    if audio_file is None:
        return t["no_audio"]
    c = client_or_none()
    if c is None:
        return t["api_missing"]
    try:
        filename = getattr(audio_file, "name", "audio.wav")
        audio_bytes = audio_file.getvalue() if hasattr(audio_file, "getvalue") else Path(audio_file).read_bytes()
        transcript = c.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3-turbo",
            response_format="text",
        )
        words = transcript if isinstance(transcript, str) else getattr(transcript, "text", "")
        return answer_text(words, lang) if words else t["voice_missing"]
    except Exception:
        return t["voice_missing"]


def photo_answer(uploaded_file, lang):
    t = T[lang]
    if uploaded_file is None:
        return t["no_photo"]
    c = client_or_none()
    if c is None:
        return t["api_missing"]
    instruction = {
        "English": "Respond only in English.",
        "اردو": "صرف اردو میں جواب دیں۔",
        "Roman Urdu": "Sirf Roman Urdu mein jawab dein.",
    }[lang]
    try:
        from PIL import Image
        img = Image.open(uploaded_file)
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=82)
        encoded = base64.b64encode(buf.getvalue()).decode()
        r = c.chat.completions.create(
            model=VISION_MODEL,
            temperature=0.2,
          max_tokens=650,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Give cautious educational observations from livestock photos only. "
                        "Do not diagnose or prescribe medicine. " + instruction
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Give preliminary observations about this animal photo."},
                        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + encoded}},
                    ],
                },
            ],
                },
            ],
        )
        return (r.choices[0].message.content or t["photo_missing"]) + "\n\n" + t["photo_disclaimer"]
    except Exception:
        return t["photo_missing"]


def score_quiz(answers, lang):
    t = T[lang]
    qs = QUIZ[lang]
    if any(a is None for a in answers):
        return t["quiz_incomplete"]
    score = sum(int(a) == q[2] for a, q in zip(answers, qs))
    feedback = t["feedback"][0 if score <= 2 else 1 if score <= 4 else 2]
    lines = [t["quiz_result"].format(correct=score, total=len(qs)), feedback, ""]
    letters = "ABCD"
    for i, (answer, q) in enumerate(zip(answers, qs)):
        idx = int(answer)
        is_right = idx == q[2]
        if lang == "اردو":
            status = "درست" if is_right else "غلط"
        elif lang == "Roman Urdu":
            status = "Durust" if is_right else "Ghalat"
        else:
            status = "Correct" if is_right else "Incorrect"
        lines.append(f"{i+1}. **{status}** — {letters[q[2]]}. {q[1][q[2]]}")
    return "\n".join(lines)


lang = st.radio("🌐", options=list(T.keys()), horizontal=True, index=0)
t = T.get(lang, T["English"])

col_logo, col_title = st.columns([1, 6], vertical_alignment="center")
with col_logo:
    if LOGO.is_file():
        st.image(str(LOGO), width=96)
with col_title:
    st.markdown(f"<div class='sl-hero'><h1>{t['title']}</h1><p>{t['tag']}</p></div>", unsafe_allow_html=True)

tab_home, tab_tips, tab_assistant, tab_profile, tab_quiz, tab_team = st.tabs(
    [t["home"], t["tips"], t["assistant"], t["profile"], t["quiz"], t["team"]]
)

with tab_home:
    st.markdown(f"## {t['welcome']}\n\n{t['intro']}")
    st.markdown(f"<div class='sl-panel'><h3>{t['high_title']}</h3>", unsafe_allow_html=True)
    for item in t["high"]:
        st.markdown(f"- {item}")
    st.markdown("</div>", unsafe_allow_html=True)

with tab_tips:
    st.markdown(f"## {t['tips_title']}")
    st.markdown(f"<div class='sl-panel'><h3>{t['prevent']}</h3>", unsafe_allow_html=True)
    for item in t["prevent_items"]:
        st.markdown(f"- {item}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(f"<div class='sl-panel'><h3>{t['human']}</h3>", unsafe_allow_html=True)
    for item in t["human_items"]:
        st.markdown(f"- {item}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(f"### {t['videos']}")
    video_files_uploaded = st.file_uploader(
        {"English": "Choose video files", "اردو": "ویڈیو فائلیں منتخب کریں", "Roman Urdu": "Video files select karein"}[lang],
        type=["mp4", "webm", "mov", "mkv", "avi", "m4v"],
        accept_multiple_files=True,
        key="video_uploader",
    )
    if st.button({"English": "Save videos to project", "اردو": "ویڈیوز پراجیکٹ میں محفوظ کریں", "Roman Urdu": "Videos project mein save karein"}[lang]):
        count = save_uploaded_videos(video_files_uploaded)
        st.success({"English": f"Saved {count} video file(s).", "اردو": f"{count} ویڈیو فائل(یں) محفوظ ہوگئیں۔", "Roman Urdu": f"{count} video file(s) save ho gayin."}[lang])

    saved = video_files()
    if saved:
        cols = st.columns(3)
        for idx, vpath in enumerate(saved):
            with cols[idx % 3]:
                st.video(str(vpath))

with tab_assistant:
    st.markdown(f"## {t['ask_title']}\n\n{t['ask_help']}")

    question = st.text_area(t["question"], placeholder=t["placeholder"], height=120, key="question_input")
    if st.button(t["ask"], type="primary", key="ask_button"):
        st.markdown(f"### {t['answer']}")
        st.write(answer_text(question, lang))
        st.caption(t["disclaimer"])

    with st.expander(t["voice"]):
        st.write(t["voice_help"])
        live_audio = st.audio_input(t["audio"], key="voice_recorder")
        uploaded_audio = None
        try:
            uploaded_audio = st.file_uploader(
                "Or upload audio file",
                type=["mp3", "wav", "m4a", "ogg", "webm"],
                key="voice_uploader_main",
            )
        except Exception:
            st.warning(t["voice_missing"])
        audio_file = live_audio or uploaded_audio
        if st.button(t["transcribe"], key="voice_submit"):
            st.markdown(f"### {t['voice_status']}")
            st.write(voice_answer(audio_file, lang))

    with st.expander(t["photo"]):
        st.write(t["photo_help"])
        live_photo = st.camera_input(t["photo_input"], key="photo_camera")
        uploaded_photo = None
        try:
            uploaded_photo = st.file_uploader(
                "Or upload photo file",
                type=["jpg", "jpeg", "png"],
                key="photo_uploader_main",
            )
        except Exception:
            st.warning(t["photo_missing"])
        photo_file = live_photo or uploaded_photo
        if st.button(t["photo_button"], key="photo_submit"):
            if photo_file is None:
                st.warning(t["no_photo"])
            else:
                try:
                    result = photo_answer(photo_file, lang)
                    if "model_not_found" in result or "404" in result:
                        st.warning(t["photo_missing"])
                    else:
                        st.markdown(f"### {t['photo_status']}")
                        st.write(result)
                except Exception:
                    st.warning(t["photo_missing"])

with tab_profile:
    st.markdown(f"## {t['profile_title']}\n\n{t['profile_help']}")
    profiles = load_profiles()

    with st.form("animal_profile_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input(t["animal_name"])
            species = st.selectbox(t["animal_species"], ["Cow / Buffalo", "Goat", "Sheep", "Camel", "Poultry", "Other"])
        with c2:
            age = st.text_input(t["animal_age"])
            weight = st.text_input(t["animal_weight"])
        notes = st.text_area(t["animal_notes"], height=90)
        submitted = st.form_submit_button(t["save_profile"], type="primary")
        if submitted:
            if not name.strip():
                st.warning(t["profile_missing"])
            else:
                profiles.append({
                    "name": name.strip(),
                    "species": species,
                    "age": age.strip(),
                    "weight": weight.strip(),
                    "notes": notes.strip(),
                })
                save_profiles(profiles)
                st.success(t["profile_saved"])

    st.markdown(f"### {t['saved_profiles']}")
    if not profiles:
        st.info(t["no_profiles"])
    else:
        for i, p in enumerate(profiles):
            st.markdown(
                f"<div class='sl-panel'><h4>{p.get('name', '')} — {p.get('species', '')}</h4>"
                f"<p>{t['animal_age']}: {p.get('age', '-') or '-'} | {t['animal_weight']}: {p.get('weight', '-') or '-'}</p>"
                f"<p>{p.get('notes', '')}</p></div>",
                unsafe_allow_html=True,
            )
            if st.button(t["delete_profile"], key=f"del_profile_{i}"):
                profiles.pop(i)
                save_profiles(profiles)
                st.rerun()

with tab_quiz:
    st.markdown(f"## {t['quiz_title']}\n\n{t['quiz_help']}")
    quiz_answers = []
    letters = "ABCD"
    for i, (question_text, options, _) in enumerate(QUIZ[lang]):
        choices = [f"{letters[j]}. {opt}" for j, opt in enumerate(options)]
        selected = st.radio(
            f"{i+1}. {question_text}",
            options=list(range(len(choices))),
            format_func=lambda idx, ch=choices: ch[idx],
            index=None,
            key=f"q_{lang}_{i}",
        )
        quiz_answers.append(selected)
    if st.button(t["submit"], type="primary", key="quiz_submit"):
        st.markdown(f"### {t['score']}")
        st.markdown(score_quiz(quiz_answers, lang))

with tab_team:
    st.markdown(f"## {t['team_title']}\n\n{t['team_note']}")
    for start in (0, 3):
        cols = st.columns(3)
        for idx, (name, role) in enumerate(TEAM[start:start+3]):
            with cols[idx]:
                st.markdown(
                    f"<div class='sl-panel'><h3>{name}</h3><p>{t['lead'] if role == 'lead' else t['member']}</p></div>",
                    unsafe_allow_html=True,
                )

st.markdown(f"<div class='sl-footer'>{t['footer']}</div>", unsafe_allow_html=True)
