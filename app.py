"""Smart Livestock AI — multilingual Gradio app.
Run: pip install -r requirements.txt && python app.py
Optional: set GROQ_API_KEY, GROQ_MODEL, GROQ_VISION_MODEL.
"""
from pathlib import Path
import os, base64, io, sys, shutil, getpass
import gradio as gr

try:
    from groq import Groq
except Exception:
    Groq = None

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "logo.png"
VIDEO_DIR = BASE / "assets" / "videos"
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
API_KEY = os.getenv("GROQ_API_KEY", "").strip()
# On a local interactive CMD only, request a missing key without echoing it. Hosted
# environments should define GROQ_API_KEY as a server-side Secret.
if not API_KEY and sys.stdin.isatty() and not os.getenv("SPACE_ID"):
    try:
        API_KEY = getpass.getpass("GROQ_API_KEY (input hidden): ").strip()
    except (EOFError, KeyboardInterrupt):
        API_KEY = ""
TEXT_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "meta-llama/llama-4-scout-17b-16e-instruct")

# Central translation catalogue: every user-facing string is language-specific.
T = {
"English": {
"api_key_label":"Groq API Key","api_key_help":"Paste your Groq API key here. It is kept only for this browser session; use a hosting secret for deployment.","api_key_save":"Save API Key","api_key_saved":"API key saved for this session. AI features are ready to use.","api_key_empty":"Please enter a valid-looking API key first.","title":"Smart Livestock AI","tag":"Smarter care. Healthier livestock. Better farming.","language":"Language",
"home":"Home","tips":"Tips & Videos","assistant":"AI Assistant","quiz":"Quiz","team":"Developers",
"welcome":"Welcome to Smart Livestock AI","intro":"Your digital companion for livestock care, animal nutrition, health awareness and farm biosecurity.",
"high_title":"How this app helps","high":["Learn about common livestock health concerns.","Build practical prevention, hygiene and biosecurity habits.","Explore animal-care knowledge through tips and a quiz.","Use text, voice input or a photo for preliminary guidance when available."],
"tips_title":"Preventive livestock care","prevent":"Preventive tips","prevent_items":[
"Keep sheds, feeding areas and equipment clean and dry.","Provide clean drinking water and fresh, properly stored feed.",
"Keep newly arrived animals separate and observe them before mixing with the herd.",
"Follow vaccination and parasite-control schedules advised by a veterinarian.",
"Separate sick animals and contact a veterinarian promptly.",
"Use gloves and protective clothing around sick animals. Do not handle carcasses; seek veterinary or local-authority advice for safe disposal.",
"Limit unnecessary visitors, clean shared equipment and control pests."],
"human":"Human health precautions","human_items":[
"Boil or properly pasteurize milk before drinking; avoid raw milk.",
"Wash hands with soap after touching animals, manure or animal equipment.",
"Clean and sanitize milk containers and utensils.",
"Do not slaughter or handle an animal that died unexpectedly or appears seriously ill; contact a veterinarian or local authority.",
"Keep food and drinking water away from animal waste.",
"Seek medical advice after concerning exposure or if you become unwell."],
"videos":"Videos",
"ask_title":"Ask Smart Livestock AI","ask_help":"Describe the animal, age, symptoms, how long they have been present, and current feed. Do not delay veterinary care for serious symptoms.",
"question":"Your question","placeholder":"Example: What should I do if a goat stops eating?","ask":"Get AI Guidance","answer":"AI guidance",
"api_missing":"AI service is not configured. Add GROQ_API_KEY to enable AI answers. The rest of the app remains available.",
"api_error":"The AI service could not complete the request. Try again later or contact a qualified veterinarian.",
"disclaimer":"Educational guidance only—not a diagnosis or treatment plan. A qualified veterinarian should assess illness and decide treatment.",
"voice":"Voice input","voice_help":"Record a question with your microphone or upload audio. Transcription requires a configured Groq API key.",
"audio":"Record or upload audio","transcribe":"Transcribe and answer","voice_status":"Voice guidance",
"voice_missing":"Voice input is unavailable or could not be processed. You can type your question instead.",
"photo":"Photo / Camera","photo_help":"Upload an animal photo or use your device camera for preliminary visual observations.",
"photo_input":"Upload or capture a photo","photo_button":"Review photo","photo_status":"Photo guidance",
"photo_missing":"Image guidance is unavailable. Describe what you observe in the text assistant and consult a veterinarian.",
"photo_disclaimer":"Photo observations are preliminary and may be inaccurate. They cannot confirm disease or replace an in-person veterinary examination.",
"quiz_title":"Livestock health & biosecurity quiz","quiz_help":"Choose one answer for each question, then submit your quiz.",
"submit":"Submit Quiz","score":"Your score","correct":"Correct answer",
"feedback":["Keep learning—review the tips and try again.","Good effort! Keep building your livestock-care knowledge.","Excellent work! You understand key prevention principles."],
"quiz_result":"You answered {correct} out of {total} correctly.","quiz_incomplete":"Please answer every question before submitting.",
"team_title":"Meet the team","team_note":"Project development team","lead":"Software Developer / Team Lead","member":"Team Member",
"footer":"Smart Livestock AI • Educational livestock-care support","empty":"Please enter a question first.",
"no_audio":"Please record or upload an audio file first.","no_photo":"Please upload or capture a photo first."},
"اردو": {
"api_key_label":"Groq API Key","api_key_help":"اپنی Groq API key یہاں درج کریں۔ یہ صرف اس سیشن کے لیے استعمال ہوگی؛ مستقل تعیناتی کے لیے hosting secret استعمال کریں۔","api_key_save":"API Key محفوظ کریں","api_key_saved":"API Key اس سیشن کے لیے محفوظ ہوگئی۔ اب AI سہولیات استعمال کی جا سکتی ہیں۔","api_key_empty":"براہِ کرم پہلے درست API Key درج کریں۔","title":"اسمارٹ لائیوسٹاک اے آئی","tag":"بہتر دیکھ بھال، صحت مند مویشی، بہتر فارمنگ","language":"زبان",
"home":"صفحۂ اول","tips":"احتیاطی تدابیر اور ویڈیوز","assistant":"مصنوعی ذہانت معاون","quiz":"سوالات","team":"ترقیاتی ٹیم",
"welcome":"اسمارٹ لائیوسٹاک اے آئی میں خوش آمدید","intro":"مویشیوں کی دیکھ بھال، خوراک، صحت سے متعلق آگاہی اور فارم کی حفاظت کے لیے آپ کا ڈیجیٹل معاون۔",
"high_title":"یہ ایپ کس طرح مدد کرتی ہے؟","high":["مویشیوں کی عام صحت کے مسائل کے بارے میں تعلیمی رہنمائی حاصل کریں۔","بیماریوں سے بچاؤ، صفائی اور حفاظتی اصول سیکھیں۔","مختصر ہدایات اور سوالات کے ذریعے جانوروں کی دیکھ بھال کا علم بڑھائیں۔","دستیابی کی صورت میں تحریر، آواز یا تصویر سے ابتدائی رہنمائی حاصل کریں۔"],
"tips_title":"مویشیوں کی احتیاطی دیکھ بھال","prevent":"احتیاطی تدابیر","prevent_items":[
"جانوروں کے باڑے، خوراک کی جگہ اور سامان کو صاف اور خشک رکھیں۔","صاف پانی اور تازہ، مناسب طریقے سے محفوظ خوراک فراہم کریں۔",
"نئے جانوروں کو ریوڑ میں شامل کرنے سے پہلے الگ رکھیں اور نگرانی کریں۔",
"ویٹرنری ڈاکٹر کے مشورے کے مطابق ویکسین اور پیراسائٹ کنٹرول کا شیڈول اپنائیں۔",
"بیمار جانور کو الگ رکھیں اور فوری طور پر ویٹرنری ڈاکٹر سے رابطہ کریں۔",
"بیمار جانور کو سنبھالتے وقت دستانے اور حفاظتی لباس پہنیں۔ مردہ جانور کو نہ چھیڑیں؛ محفوظ تلفی کے لیے متعلقہ ماہر یا ادارے سے رہنمائی لیں۔",
"غیر ضروری افراد کی آمد محدود کریں، مشترکہ سامان صاف کریں اور کیڑوں پر قابو رکھیں۔"],
"human":"انسانی صحت کے لیے احتیاط","human_items":[
"دودھ پینے سے پہلے اسے اچھی طرح ابالیں یا پاسچرائز کریں؛ کچا دودھ استعمال نہ کریں۔",
"جانور، گوبر یا سامان کو چھونے کے بعد صابن سے ہاتھ دھوئیں۔",
"دودھ کے برتنوں اور دیگر سامان کو اچھی طرح صاف کریں۔",
"اچانک مرنے یا شدید بیمار جانور کو ذبح یا نہ سنبھالیں؛ ویٹرنری ڈاکٹر یا متعلقہ ادارے سے رابطہ کریں۔",
"کھانے پینے کی اشیا اور پانی کو جانوروں کے فضلے سے دور رکھیں۔",
"تشویش ناک رابطے کے بعد یا طبیعت خراب ہونے پر ڈاکٹر سے مشورہ کریں۔"],
"videos":"ویڈیوز",
"ask_title":"اسمارٹ لائیوسٹاک اے آئی سے سوال کریں","ask_help":"جانور کی قسم، عمر، علامات، علامات کی مدت اور موجودہ خوراک بتائیں۔ سنگین علامات کی صورت میں ویٹرنری علاج میں تاخیر نہ کریں۔",
"question":"اپنا سوال لکھیں","placeholder":"مثال: اگر بکری کھانا چھوڑ دے تو کیا کرنا چاہیے؟","ask":"اے آئی سے رہنمائی حاصل کریں","answer":"اے آئی کی رہنمائی",
"api_missing":"اے آئی سروس فعال نہیں ہے۔ جوابات کے لیے GROQ_API_KEY شامل کریں۔ ایپ کے باقی حصے دستیاب رہیں گے۔",
"api_error":"اے آئی سروس اس وقت جواب نہیں دے سکی۔ بعد میں کوشش کریں یا مستند ویٹرنری ڈاکٹر سے رابطہ کریں۔",
"disclaimer":"یہ صرف تعلیمی رہنمائی ہے، تشخیص یا علاج کا متبادل نہیں۔ بیماری کی جانچ اور علاج کا فیصلہ مستند ویٹرنری ڈاکٹر کرے۔",
"voice":"آواز کے ذریعے سوال","voice_help":"مائیکروفون سے سوال ریکارڈ کریں یا آڈیو فائل اپ لوڈ کریں۔ آواز کو تحریر میں بدلنے کے لیے Groq API key ضروری ہے۔",
"audio":"آڈیو ریکارڈ یا اپ لوڈ کریں","transcribe":"آواز سمجھ کر جواب دیں","voice_status":"آواز سے حاصل کردہ رہنمائی",
"voice_missing":"آواز کی سہولت دستیاب نہیں یا آڈیو پر کارروائی نہیں ہو سکی۔ آپ سوال تحریر میں بھیج سکتے ہیں۔",
"photo":"تصویر یا کیمرہ","photo_help":"جانور کی تصویر اپ لوڈ کریں یا ابتدائی مشاہدے کے لیے اپنے آلے کا کیمرہ استعمال کریں۔",
"photo_input":"تصویر اپ لوڈ کریں یا کھینچیں","photo_button":"تصویر کا جائزہ لیں","photo_status":"تصویر سے رہنمائی",
"photo_missing":"تصویر کا تجزیہ فی الحال دستیاب نہیں۔ اپنی مشاہدہ کردہ علامات تحریری معاون کو بتائیں اور ویٹرنری ڈاکٹر سے رابطہ کریں۔",
"photo_disclaimer":"تصویر سے حاصل ہونے والا مشاہدہ ابتدائی اور غلطی کا امکان رکھنے والا ہے۔ یہ بیماری کی تصدیق یا بالمشافہ معائنے کا متبادل نہیں۔",
"quiz_title":"مویشیوں کی صحت اور حفاظتی اصولوں کے سوالات","quiz_help":"ہر سوال کا ایک جواب منتخب کریں، پھر کوئز جمع کروائیں۔",
"submit":"جوابات جمع کروائیں","score":"آپ کا نتیجہ","correct":"درست جواب",
"feedback":["سیکھنا جاری رکھیں، ہدایات کا دوبارہ مطالعہ کرکے کوشش کریں۔","اچھی کوشش! مویشیوں کی دیکھ بھال کا علم بڑھاتے رہیں۔","بہترین! آپ بیماریوں سے بچاؤ کے اہم اصول سمجھتے ہیں۔"],
"quiz_result":"آپ نے {total} میں سے {correct} سوالات کے درست جواب دیے۔","quiz_incomplete":"کوئز جمع کروانے سے پہلے تمام سوالات کے جواب دیں۔",
"team_title":"ہماری ٹیم","team_note":"منصوبے کی ترقیاتی ٹیم","lead":"سافٹ ویئر ڈویلپر / ٹیم لیڈ","member":"ٹیم ممبر",
"footer":"اسمارٹ لائیوسٹاک اے آئی • مویشیوں کی دیکھ بھال کے لیے تعلیمی معاون","empty":"براہِ کرم پہلے اپنا سوال لکھیں۔",
"no_audio":"براہِ کرم پہلے آڈیو ریکارڈ یا اپ لوڈ کریں۔","no_photo":"براہِ کرم پہلے تصویر اپ لوڈ کریں یا کھینچیں۔"},
"Roman Urdu": {
"api_key_label":"Groq API Key","api_key_help":"Apni Groq API key yahan paste karein. Yeh sirf is session mein rahegi; hosting ke liye secret use karein.","api_key_save":"API Key Save Karein","api_key_saved":"API Key is session ke liye save ho gayi. AI features ab use kar sakte hain.","api_key_empty":"Pehle valid API key enter karein.","title":"Smart Livestock AI","tag":"Behtar dekh bhaal, sehatmand maweshī, behtar farming","language":"Zaban",
"home":"Home","tips":"Ehtiyati Tadabeer aur Videos","assistant":"AI Madadgar","quiz":"Quiz","team":"Developers",
"welcome":"Smart Livestock AI mein khush aamdeed","intro":"Maweshiyon ki dekh bhaal, ghiza, sehat ki maloomat aur farm ki hifazat ke liye aap ka digital madadgar.",
"high_title":"Yeh app kis tarah madad karti hai?","high":["Maweshiyon ke aam sehat ke masail par taleemi rehnumai hasil karein.","Bimari se bachao, safai aur biosecurity ke usool seekhein.","Tips aur quiz se janwaron ki dekh bhaal ka ilm barhayein.","Sahulat mojood ho to text, awaaz ya tasveer se ibtidai rehnumai lein."],
"tips_title":"Maweshiyon ki ehtiyati dekh bhaal","prevent":"Ehtiyati Tips","prevent_items":[
"Janwaron ke baare, charay ki jagah aur saman saaf aur khushk rakhein.","Saaf pani aur taza, theek tarah mehfooz ghiza dein.",
"Naye janwar ko rewar mein milane se pehle alag rakhein aur mushahida karein.",
"Veterinary doctor ke mashwaray se vaccination aur parasites control ka schedule apnayein.",
"Beemar janwar ko alag rakhein aur jald veterinary doctor se rabta karein.",
"Beemar janwar ko sambhalte waqt dastanay aur hifazati libas pehnein. Murda janwar ko na chhuyein; safe disposal ke liye mahir ya idaray se rehnumai lein.",
"Ghair zaroori logon ki amad kam rakhein, mushtarka saman saaf karein aur keeron par qaboo rakhein."],
"human":"Insani Sehat ke Liye Ehtiyat","human_items":[
"Doodh peenay se pehle achhi tarah ubaalein ya pasteurize karein; kacha doodh na piyein.",
"Janwar, gobar ya saman ko chhoone ke baad sabun se haath dhoyein.",
"Doodh ke bartanon aur doosray saman ko achhi tarah saaf karein.",
"Achanak marne ya shadeed beemar janwar ko zibah ya handle na karein; veterinary doctor ya mutaliqa idaray se rabta karein.",
"Khanay peenay ki cheezein aur pani janwaron ke waste se door rakhein.",
"Tashweesh-naak rabtay ke baad ya tabiyat kharab honay par doctor se mashwara karein."],
"videos":"Videos",
"ask_title":"Smart Livestock AI se sawal karein","ask_help":"Janwar ki qisam, umar, alamat, alamat ki muddat aur mojooda ghiza batayein. Sangin alamat hon to veterinary care mein dair na karein.",
"question":"Apna sawal likhein","placeholder":"Misal: Agar bakri khana chhor de to kya karna chahiye?","ask":"AI se Rehnumai Hasil Karein","answer":"AI ki Rehnumai",
"api_missing":"AI service set nahin hai. AI jawab ke liye GROQ_API_KEY add karein. App ke baqi hissay dastiyab rahenge.",
"api_error":"AI service abhi jawab nahin de saki. Baad mein koshish karein ya qualified veterinary doctor se rabta karein.",
"disclaimer":"Yeh sirf taleemi rehnumai hai, tashkhees ya ilaaj ka badal nahin. Bimari ki jaanch aur ilaaj ka faisla qualified veterinary doctor kare.",
"voice":"Awaaz se sawal","voice_help":"Microphone se sawal record karein ya audio file upload karein. Transcription ke liye Groq API key zaroori hai.",
"audio":"Audio record ya upload karein","transcribe":"Awaaz samajh kar jawab dein","voice_status":"Awaaz se hasil rehnumai",
"voice_missing":"Voice input dastiyab nahin ya audio process nahin ho saka. Aap sawal text mein likh sakte hain.",
"photo":"Tasveer / Camera","photo_help":"Janwar ki tasveer upload karein ya ibtidai mushahiday ke liye device camera istemal karein.",
"photo_input":"Tasveer upload karein ya khainchein","photo_button":"Tasveer ka jaiza lein","photo_status":"Tasveer se rehnumai",
"photo_missing":"Tasveer ka tajziya filhal dastiyab nahin. Alamat text assistant ko batayein aur veterinary doctor se rabta karein.",
"photo_disclaimer":"Tasveer ka mushahida ibtidai hai aur ghalat bhi ho sakta hai. Yeh bimari ki tasdeeq ya veterinary muainay ka badal nahin.",
"quiz_title":"Livestock Sehat aur Biosecurity Quiz","quiz_help":"Har sawal ka aik jawab chunein, phir quiz submit karein.",
"submit":"Quiz Submit Karein","score":"Aap ka Score","correct":"Durust jawab",
"feedback":["Seekhna jari rakhein; tips dobara parh kar koshish karein.","Achhi koshish! Maweshiyon ki dekh bhaal ka ilm barhate rahein.","Shabash! Aap bachao ke aham usool samajhte hain."],
"quiz_result":"Aap ne {total} mein se {correct} sawalon ke durust jawab diye.","quiz_incomplete":"Quiz submit karne se pehle tamam sawalon ke jawab dein.",
"team_title":"Hamari Team","team_note":"Project ki development team","lead":"Software Developer / Team Lead","member":"Team Member",
"footer":"Smart Livestock AI • Maweshiyon ki dekh bhaal ke liye taleemi madad","empty":"Pehle apna sawal likhein.",
"no_audio":"Pehle audio record ya upload karein.","no_photo":"Pehle tasveer upload karein ya khainchein"}
}

QUIZ = {
"English":[
("What is the safest first step when a new animal arrives?",["Mix it with the herd immediately","Keep it separate and observe it","Stop giving it water","Move it between sheds"],1),
("Why should drinking water be clean?",["To support animal health","To reduce feeding time","To replace all feed","To avoid cleaning sheds"],0),
("What should you do with a sick animal?",["Hide the symptoms","Mix it with young animals","Separate it and contact a veterinarian","Stop observing it"],2),
("Which practice helps reduce infection spread?",["Share dirty tools","Clean shared equipment","Allow unrestricted visitors","Store feed beside manure"],1),
("What should be done before drinking milk?",["Drink it raw","Leave it uncovered","Boil or pasteurize it","Mix it with untreated water"],2)],
"اردو":[
("نئے جانور کے آنے پر پہلا محفوظ قدم کیا ہے؟",["اسے فوراً ریوڑ میں شامل کریں","اسے الگ رکھ کر نگرانی کریں","اسے پانی دینا بند کریں","اسے مختلف باڑوں میں منتقل کریں"],1),
("پینے کا پانی صاف کیوں ہونا چاہیے؟",["جانور کی صحت کے لیے","خوراک کا وقت کم کرنے کے لیے","تمام خوراک کی جگہ لینے کے لیے","باڑے کی صفائی سے بچنے کے لیے"],0),
("بیمار جانور کے ساتھ کیا کرنا چاہیے؟",["علامات چھپائیں","اسے چھوٹے جانوروں کے ساتھ رکھیں","اسے الگ کرکے ویٹرنری ڈاکٹر سے رابطہ کریں","اس کی نگرانی بند کردیں"],2),
("انفیکشن کا پھیلاؤ کم کرنے کے لیے کیا کریں؟",["گندے اوزار مشترکہ استعمال کریں","مشترکہ سامان صاف کریں","ہر شخص کو آنے دیں","خوراک گوبر کے پاس رکھیں"],1),
("دودھ پینے سے پہلے کیا کرنا چاہیے؟",["کچا دودھ پینا","دودھ کھلا چھوڑنا","دودھ ابالنا یا پاسچرائز کرنا","غیر صاف پانی ملانا"],2)],
"Roman Urdu":[
("Naya janwar aaye to pehla mehfooz qadam kya hai?",["Foran rewar mein mila dein","Alag rakh kar mushahida karein","Pani dena band karein","Mukhtalif baaron mein le jayein"],1),
("Peenay ka pani saaf kyun hona chahiye?",["Janwar ki sehat ke liye","Ghiza ka waqt kam karne ke liye","Tamam ghiza ki jagah lene ke liye","Baara saaf karne se bachne ke liye"],0),
("Beemar janwar ke sath kya karna chahiye?",["Alamat chhupayein","Chhotay janwaron ke sath rakhein","Alag kar ke veterinary doctor se rabta karein","Mushahida band kar dein"],2),
("Infection ka phailao kam karne ke liye kya karein?",["Ganday auzar share karein","Mushtarka saman saaf karein","Har shakhs ko aane dein","Ghiza gobar ke paas rakhein"],1),
("Doodh peenay se pehle kya karna chahiye?",["Kacha doodh peena","Doodh khula chhorna","Doodh ubaalna ya pasteurize karna","Ghair saaf pani milana"],2)]
}
TEAM = [("Rashid Ali","lead"),("Muhammad Hasnain","member"),("Abdul Wasay Khan","member"),("Tahir Shah","member"),("Hania Saleem","member"),("Sarba Sonia","member")]

def client_or_none(api_key=None):
    key = (api_key or API_KEY or "").strip()
    if not key or Groq is None: return None
    try: return Groq(api_key=key)
    except Exception: return None

def api_status_text(lang):
    if API_KEY:
        return {"English":"<span style='color:green'>● GROQ_API_KEY is configured securely.</span>","اردو":"<span style='color:green'>● GROQ_API_KEY محفوظ طریقے سے سیٹ ہے۔</span>","Roman Urdu":"<span style='color:green'>● GROQ_API_KEY mehfooz tareeqay se set hai.</span>"}[lang]
    return {"English":"<span style='color:#b7791f'>● GROQ_API_KEY is not configured. Set it in CMD or hosting Secrets.</span>","اردو":"<span style='color:#b7791f'>● GROQ_API_KEY موجود نہیں۔ اسے CMD یا Hosting Secrets میں سیٹ کریں۔</span>","Roman Urdu":"<span style='color:#b7791f'>● GROQ_API_KEY mojood nahin. CMD ya Hosting Secrets mein set karein.</span>"}[lang]

def save_uploaded_videos(files):
    if not files:
        return 0
    saved = 0
    for item in files if isinstance(files, list) else [files]:
        src = Path(getattr(item, "name", item))
        if not src.is_file():
            continue
        suffix = src.suffix.lower()
        if suffix not in {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}:
            continue
        target = VIDEO_DIR / src.name
        stem, ext, n = target.stem, target.suffix, 1
        while target.exists():
            target = VIDEO_DIR / f"{stem}_{n}{ext}"
            n += 1
        shutil.copy2(src, target)
        saved += 1
    return saved

def video_files():
    return sorted([p for p in VIDEO_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"}])

def answer_text(question, lang, api_key=None):
    t=T[lang]
    if not question or not question.strip(): return t["empty"]
    c=client_or_none(api_key)
    if c is None: return t["api_missing"]
    instruction={"English":"Answer only in English.","اردو":"جواب صرف اردو زبان میں دیں۔","Roman Urdu":"Jawab sirf Roman Urdu mein dein."}[lang]
    system=("You are an educational livestock-care assistant. Give cautious husbandry and prevention guidance. "
            "Do not diagnose definitively, prescribe medicines or drug dosages. For severe or worsening symptoms, "
            "breathing difficulty, inability to stand, suspected poisoning or sudden death, advise prompt veterinary care. "+instruction)
    try:
        r=c.chat.completions.create(model=TEXT_MODEL,messages=[{"role":"system","content":system},{"role":"user","content":question.strip()}],temperature=0.3,max_tokens=850)
        return r.choices[0].message.content or t["api_error"]
    except Exception: return t["api_error"]

def voice_answer(path, lang, api_key=None):
    t=T[lang]
    if not path: return t["no_audio"]
    c=client_or_none(api_key)
    if c is None: return t["api_missing"]
    try:
        with open(path,"rb") as f:
            transcript=c.audio.transcriptions.create(file=(Path(path).name,f.read()),model="whisper-large-v3-turbo",response_format="text")
        words=transcript if isinstance(transcript,str) else getattr(transcript,"text","")
        return answer_text(words,lang,api_key) if words else t["voice_missing"]
    except Exception: return t["voice_missing"]

def photo_answer(img, lang, api_key=None):
    t=T[lang]
    if img is None: return t["no_photo"]
    c=client_or_none(api_key)
    if c is None: return t["api_missing"]
    instruction={"English":"Respond only in English.","اردو":"صرف اردو میں جواب دیں۔","Roman Urdu":"Sirf Roman Urdu mein jawab dein."}[lang]
    try:
        from PIL import Image
        b=io.BytesIO(); img.convert("RGB").save(b,format="JPEG",quality=82)
        encoded=base64.b64encode(b.getvalue()).decode()
        r=c.chat.completions.create(model=VISION_MODEL,temperature=0.2,max_tokens=650,messages=[
          {"role":"system","content":"Give cautious educational observations from livestock photos. Do not diagnose. Mention uncertainty and recommend a qualified veterinarian. "+instruction},
          {"role":"user","content":[{"type":"text","text":"Give preliminary observations about this animal photo."},{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+encoded}}]}])
        return (r.choices[0].message.content or t["photo_missing"])+"\n\n"+t["photo_disclaimer"]
    except Exception: return t["photo_missing"]+"\n\n"+t["photo_disclaimer"]

def score_quiz(answers, lang):
    t=T[lang]; qs=QUIZ[lang]
    if any(a is None for a in answers): return t["quiz_incomplete"]
    score=sum(int(a)==q[2] for a,q in zip(answers,qs))
    feedback=t["feedback"][0 if score<=2 else 1 if score<=4 else 2]
    lines=[t["quiz_result"].format(correct=score,total=len(qs)),feedback,""]
    letters="ABCD"
    for i,(answer,q) in enumerate(zip(answers,qs)):
        idx=int(answer); is_right=idx==q[2]
        if lang=="اردو": status="درست" if is_right else "غلط"
        elif lang=="Roman Urdu": status="Durust" if is_right else "Ghalat"
        else: status="Correct" if is_right else "Incorrect"
        lines.append(f"{i+1}. **{status}** — {letters[q[2]]}. {q[1][q[2]]}")
    return "\n".join(lines)

def logo_value():
    return str(LOGO) if LOGO.is_file() else None

CSS = """
:root {
  --sl-green: #137a4b;
  --sl-green-dark: #075b38;
  --sl-mint: #e9f8ef;
  --sl-border: #d4eadc;
}
.gradio-container {
  max-width: 1240px !important;
  margin: auto !important;
  background:
    radial-gradient(ellipse at 8% 0%, rgba(34,197,94,.10), transparent 34%),
    radial-gradient(ellipse at 95% 12%, rgba(16,185,129,.08), transparent 30%);
}
#hero {
  border-radius: 24px !important;
  padding: 22px 26px !important;
  background: linear-gradient(120deg, #064e3b 0%, #087a50 52%, #16a36a 100%) !important;
  border: 1px solid rgba(255,255,255,.20) !important;
  box-shadow: 0 14px 34px rgba(6,78,59,.18);
  color: white !important;
}
#hero h1, #hero p, #hero strong { color: white !important; }
#hero p { opacity: .92; }
.panel, .api-panel {
  border: 1px solid var(--sl-border) !important;
  border-radius: 20px !important;
  padding: 18px !important;
  background: rgba(255,255,255,.88) !important;
  box-shadow: 0 8px 24px rgba(15,80,48,.055);
}
.api-panel {
  background: linear-gradient(135deg, #effcf4, #ffffff) !important;
  border-color: #b9e4c8 !important;
}
.video-slot {
  min-height: 230px;
  padding: 12px;
  border: 1px dashed #a8d5b8;
  border-radius: 18px;
  background: rgba(239,252,244,.55);
}
button.primary {
  background: linear-gradient(110deg, #087a50, #16a36a) !important;
  border: 0 !important;
  box-shadow: 0 7px 18px rgba(8,122,80,.18);
}
button.primary:hover { filter: brightness(1.05); }
.tab-nav button { border-radius: 12px !important; }
input:focus, textarea:focus { border-color: #16a36a !important; }
footer { display: none !important; }
@media (max-width: 700px) {
  #hero { padding: 15px !important; }
  .panel, .api-panel { padding: 13px !important; }
}
"""

with gr.Blocks(title="Smart Livestock AI",theme=gr.themes.Soft(primary_hue="green", secondary_hue="emerald", neutral_hue="slate"),css=CSS) as demo:
    language=gr.Radio(choices=list(T),value="English",label="🌐",interactive=True)

    video_refresh = gr.State(0)

    @gr.render(inputs=[language, video_refresh])
    def build(lang, refresh):
        t=T.get(lang,T["English"])
        with gr.Row(elem_id="hero",equal_height=True):
            with gr.Column(scale=1,min_width=90):
                gr.Image(value=logo_value(),label=None,show_label=False,interactive=False,height=100,width=100,container=False)
            with gr.Column(scale=6):
                gr.Markdown(f"# {t['title']}\n{t['tag']}")
        with gr.Tabs():
            with gr.Tab(t["home"]):
                gr.Markdown(f"## {t['welcome']}\n\n{t['intro']}")
                with gr.Group(elem_classes=["panel"]):
                    gr.Markdown(f"### {t['high_title']}")
                    for x in t["high"]: gr.Markdown("- "+x)
            with gr.Tab(t["tips"]):
                gr.Markdown(f"## {t['tips_title']}")
                with gr.Group(elem_classes=["panel"]):
                    gr.Markdown("### "+t["prevent"])
                    for x in t["prevent_items"]: gr.Markdown("- "+x)
                with gr.Group(elem_classes=["panel"]):
                    gr.Markdown("### "+t["human"])
                    for x in t["human_items"]: gr.Markdown("- "+x)
                gr.Markdown("### "+t["videos"])
                gr.Markdown({"English":"Upload videos here; they are copied into `assets/videos` in the project folder.","اردو":"یہاں ویڈیوز اپلوڈ کریں؛ وہ پراجیکٹ کے `assets/videos` فولڈر میں محفوظ ہوں گی۔","Roman Urdu":"Yahan videos upload karein; woh project ke `assets/videos` folder mein save hongi."}[lang])
                video_upload = gr.File(label={"English":"Choose video files","اردو":"ویڈیو فائلیں منتخب کریں","Roman Urdu":"Video files select karein"}[lang], file_count="multiple", file_types=[".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v"], type="filepath")
                video_save = gr.Button({"English":"Save videos to project","اردو":"ویڈیوز پراجیکٹ میں محفوظ کریں","Roman Urdu":"Videos project mein save karein"}[lang], variant="secondary")
                video_note = gr.Markdown()
                video_save.click(lambda files: (save_uploaded_videos(files), gr.update(value=None)), inputs=video_upload, outputs=[video_refresh, video_upload]).then(lambda n: {"English":f"Saved {n} video file(s).","اردو":f"{n} ویڈیو فائل(یں) محفوظ ہوگئیں۔","Roman Urdu":f"{n} video file(s) save ho gayin."}[lang], inputs=video_refresh, outputs=video_note)
                saved_videos = video_files()
                if saved_videos:
                    with gr.Row(equal_height=True):
                        for video_path in saved_videos:
                            with gr.Column(elem_classes=["video-slot"]):
                                gr.Video(value=str(video_path), show_label=False, interactive=False, height=210)
                else:
                    with gr.Row(equal_height=True):
                        for _ in range(3):
                            with gr.Column(elem_classes=["video-slot"]):
                                gr.Video(value=None, show_label=False, interactive=False, height=210)
            with gr.Tab(t["assistant"]):
                gr.Markdown(f"## {t['ask_title']}\n\n{t['ask_help']}")
                with gr.Group(elem_classes=["api-panel"]):
                    gr.Markdown(api_status_text(lang))
                    gr.Markdown({"English":"For hosting, add `GROQ_API_KEY` under Space Settings → Variables and secrets → Secrets. The key is read only on the server and is never shown in the page.","اردو":"Hosting پر Space Settings → Variables and secrets → Secrets میں `GROQ_API_KEY` شامل کریں۔ Key صرف سرور پر پڑھی جاتی ہے اور ویب پیج پر ظاہر نہیں ہوتی۔","Roman Urdu":"Hosting par Space Settings → Variables and secrets → Secrets mein `GROQ_API_KEY` add karein. Key sirf server par read hoti hai aur page par nazar nahin aati."}[lang])
                with gr.Group(elem_classes=["panel"]):
                    q=gr.Textbox(label=t["question"],placeholder=t["placeholder"],lines=4)
                    go=gr.Button(t["ask"],variant="primary")
                    out=gr.Markdown(label=t["answer"])
                    gr.Markdown(t["disclaimer"])
                    go.click(lambda x,l=lang:answer_text(x,l),[q],out)
                with gr.Accordion(t["voice"],open=False):
                    gr.Markdown(t["voice_help"])
                    audio=gr.Audio(sources=["microphone","upload"],type="filepath",label=t["audio"])
                    voice_go=gr.Button(t["transcribe"]); voice_out=gr.Markdown(label=t["voice_status"])
                    voice_go.click(lambda x,l=lang:voice_answer(x,l),[audio],voice_out)
                with gr.Accordion(t["photo"],open=False):
                    gr.Markdown(t["photo_help"])
                    photo=gr.Image(sources=["webcam","upload"],type="pil",label=t["photo_input"])
                    photo_go=gr.Button(t["photo_button"]); photo_out=gr.Markdown(label=t["photo_status"])
                    gr.Markdown(t["photo_disclaimer"])
                    photo_go.click(lambda x,l=lang:photo_answer(x,l),[photo],photo_out)
            with gr.Tab(t["quiz"]):
                gr.Markdown(f"## {t['quiz_title']}\n\n{t['quiz_help']}")
                quiz_fields=[]
                for i,(question,options,correct) in enumerate(QUIZ[lang]):
                    quiz_fields.append(gr.Radio(choices=[f"{chr(65+j)}. {option}" for j,option in enumerate(options)],label=f"{i+1}. {question}",type="index"))
                submit=gr.Button(t["submit"],variant="primary"); result=gr.Markdown(label=t["score"])
                submit.click(lambda *a,l=lang:score_quiz(list(a),l),quiz_fields,result)
            with gr.Tab(t["team"]):
                gr.Markdown(f"## {t['team_title']}\n\n{t['team_note']}")
                for start in (0,3):
                    with gr.Row():
                        for name,role in TEAM[start:start+3]:
                            with gr.Column(elem_classes=["panel"]):
                                gr.Markdown("### "+name)
                                gr.Markdown(t["lead"] if role=="lead" else t["member"])
        gr.Markdown(f"<div style='text-align:center;opacity:.72;padding:12px'>{t['footer']}</div>")

#if __name__=="__main__":
    #demo.launch(server_name="0.0.0.0",server_port=int(os.getenv("PORT","7860")))
