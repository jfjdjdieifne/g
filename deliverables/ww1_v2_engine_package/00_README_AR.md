# حزمة WW1 v2 — محرك WWI Explainer Intro v2 + الفيديو + النتائج + كل ما استُخدم للتوليد
**تاريخ التجميع:** 2026-12-19 · الحزمة: `/home/user/video_studio/ww1_v2_engine_package/` (536MB)

هذه الحزمة تجمع **كل شيء** يخص محرك "WW1 v2" في مجلد واحد: كود المحرك كاملاً، الفيديو الذي ولّده، نتيجة الفيديو (إطارات + صوت + تحليلات)، وكل المدخلات التي استُخدمت في التوليد. كل الأدلة أدناه OBSERVED (مشاهدة/مقيسة) ما لم تُوسم بغير ذلك.

---

## 1. الهوية: ما هو "محرك WW1 v2"؟ (OBSERVED)
- المحرك = **`ww1_intro_v2.py`** مع مكتباته: `fxkit.py` (تأثيرات 2D)، `mapkit.py` (خرائط تاريخية 3D-shaded)، `ww1_v2_audio.py` (مكس صوتي كامل)، `quality_gate.py` (بوابة جودة)، `words.json` (ساعة الكلمات)، `EXPLAINER_VISUAL_SYSTEM.md` (نظام الأسلوب البصري).
- تعريف الملف نفسه (سطر 1–3 من الكود): **"WWI explainer intro v2 — remake of the other agent's v1 under EXPLAINER_VISUAL_SYSTEM.md. Same narration (voice_take_v1.mp3, 48.98s) and script. Every narrated verb -> a visual action."**
- أي: إعادة بناء إجرائية (procedural remake) للمقدمة بنفس السرد والنص، بمبدأ "كل فعل مُسرَّد → فعل بصري".

## 2. الفيديو: أي فيديو ولّد هذا المحرك؟ (OBSERVED)
| | `WWI_Explainer_Intro_v2.mp4` | `WWI_Intro_v4_HD_draft.mp4` |
|---|---|---|
| المدة | **51.000 ثانية** | 50.033 ثانية |
| الإطارات | **1530** (30fps) | 1501 (30fps) |
| التصميم عند t=2.0 | **شبكة بطاقات المطالب + عدّاد SERBIA ACCEPTED** | ورقة مخطوطة (parchment) بقائمة مرقّمة + علامة DRAFT |
| العلاقة بالمحرك | **مخرج المحرك** ✓ | تصميم مختلف — ليس مخرج هذا الكود |

- **الإثبات:** معاينة المحرك `prev_02.00.jpg` مطابقة التصميم ل إطار الفيديو عند 2.0 ث (`ENGINE_vs_VIDEO_v2intro.jpg` في 01_ENGINE)، وعدد الإطارات = DUR(51.0)×FPS(30) حرفياً، ووثيقة «تحليل 51 ثانية» تصف المشهد الأول "بطاقات المطالب" = مشهد s1 في الكود.
- `WWI_Intro_v4_HD_draft.mp4` = **مسودة مختلفة** (ورقة مخطوطة + علامة DRAFT) — هذا ما حلّله `reference_intelligence/00–08` سابقاً. العلاقة الدقيقة بين المسودتين **غير مؤكدة** (INFERRED: v4 إصدار من سلسلة موازية/"the other agent's"؛ الهوية الإطارية بينهما غير متحققة كما هو موثّق في `03_RESULT/analysis_local/08_UNCERTAINTIES.md` §6). كلاهما محفوظ هنا.
- صوت `WWI_Explainer_Intro_v2.mp4` = مخرج `ww1_v2_audio.py` (mix_v2.wav بعد loudnorm) — INFERRED (لم يُقَرَّن byte-wise لانعدام mix_v2.wav المحفوظ، لكن خط الأنابيب في الكود ينتهي به).

## 3. خريطة الحزمة
```
ww1_v2_engine_package/
├── 00_README_AR.md                  ← هذا الملف
├── MANIFEST_SHA256.txt              ← بصمات sha256 لكل ملف
├── 01_ENGINE/                       ← المحرك كاملاً + إثباتات المخرجات
│   ├── source_local/                ← كود المحرك + الأصول (نسخة محلية سليمة)
│   ├── explainer_engine_src.zip     ← snapshot المحرك "وقت WWI V2" من Drive
│   ├── snapshot_unpacked/           ← نفس الـsnapshot مفكوكة (مطابقة حرفية لـsource_local — موثّق)
│   ├── build_previews/              ← معاينات رندر فعلية (prev_02.00/05.50/10.80.jpg)
│   ├── ENGINE_vs_VIDEO_t2.jpg       ← مقارنة: معاينة المحرك ↔ v4 draft (تصميمان مختلفان!)
│   └── ENGINE_vs_VIDEO_v2intro.jpg  ← مقارنة: معاينة المحرك ↔ WWI_Explainer_Intro_v2 (مطابق!)
├── 02_VIDEO/
│   ├── WWI_Explainer_Intro_v2.mp4   ← ★ المقدمة الرسمية (مخرج المحرك، 51.000s, 1530 إطاراً)
│   └── WWI_Intro_v4_HD_draft.mp4    ← مسودة v4 (50.033s) للرجوع/المقارنة
├── 03_RESULT/                       ← نتيجة الفيديو
│   ├── intro_frames_full/           ← 1501 إطاراً مستخرجة من v4 (q2, لا شيء مفقود)
│   ├── intro.wav                    ← صوت v4 (مطابق bit-level لمسار الفيديو — مُثبت رقمياً)
│   ├── keyframes/ + intro_contact_1fps.jpg
│   ├── WWI_V2_1530_Frames_Study_Sheets.zip  ← لوحات مراجعة إطارات المحرك الـ1530 (من Drive)
│   ├── analysis_local/              ← 00–08: metadata, frame_index.csv (1501 صف), motion, audio, timeline, deep segment, uncertainties
│   └── analysis_drive/              ← «تحليل 51 ثانية وتعميم الإخراج.md» + QUALITY_BENCHMARK_AR + RUNTIME_TIMELINE + FINAL_QC_REPORT
├── 04_GENERATION_INPUTS/            ← كل ما استُخدم في التوليد
│   ├── voice_take_v1_source.mp3     ← ★ take الصوت الأصلي (48.98s) — مرجّع من الكود باسم voice_take_v1.mp3
│   ├── words.json                   ← ساعة الكلمات (توقيت كل كلمة 0→48.54s)
│   ├── WWI_V2_Root_Fix_FULL_FILM_SCRIPT_DRAFT.md  ← سيناريو الفيلم (سياق النص)
│   ├── WWI_Pure_Explainer_Intro_v1_Source_Recovery.zip  ← استرداد مصدر v1 ("the other agent's")
│   ├── assets_used/                 ← 5 خطوط + geo (world_1914.geojson, relief_eu.png + التراخيص)
│   └── GENERATION_INPUTS_AR.md      ← دور كل مدخل
└── 05_INDEX_RELATED_DRIVE_ASSETS.md ← فهرس كل ما تبقّى على Drive (الفيلم الكامل، V2.1، GOLD، NULTRACE…) بالـIDs
```

## 4. نص السرد الكامل (مُستخرج من words.json + take الصوت)
> "Serbia accepted almost every demand in Austria-Hungary's ultimatum. It refused one. Austrian officials taking part in the investigation on Serbian soil. Vienna declared war anyway. That was July 28, 1914, exactly a month after Archduke Franz Ferdinand and Sophie were assassinated in Sarajevo. In the days that followed, Germany declared war on Russia, then France. On August 4, German forces invaded neutral Belgium. Britain declared war on Germany that night. 37 days after the assassination, a crisis centered on Serbia had spread across Europe. Not through one automatic chain, but through choices. An ultimatum, mobilization, war plans, and decisions to cross borders. So what changed at each step? Follow the decisions and watch a regional crisis become a world war."

## 5. ما هو مفقود فعلاً (صدق موثّق — لا تخمين)
1. **`voice_take_v1.mp3` بالمسار الذي في الكود** (`/home/user/build/ww1/src/ww1_intro/voice_take_v1.mp3`) غير موجود في مساحة العمل — لكن **نفس الملف على Drive** باسم `WWI_V2_original_voice_take_v1_source.mp3` (392KB) ونُسِخ إلى `04_GENERATION_INPUTS/voice_take_v1_source.mp3`. (INFERRED أنه نفس الـtake: الاسم والمدة والدور مطابقة؛ لم يُقَرَّن hash لانعدام النسخة الأصلية.)
2. **`mix_v2.wav` / `mix.raw`** (مخرج المكس النهائي) غير محفوظ — يُعاد توليدها بتشغيل `ww1_v2_audio.py` (يحتاج take الصوت الموجود لدينا ✓).
3. **`MONTAGE_THEORY.md`** المذكور في `08_UNCERTAINTIES.md` §2 **غير موجود** لا في snapshot ولا في المصدر المحلي (فُحص كليهما) — لا ندّعي وجوده.
4. أصول الأرشيف (صور الاغتيال/الملوك) لمسودة v4 — **مفقودة** (سُبق التحقق؛ لا ملفات صور أصلية). المحرك لا يحتاجها أصلاً (إجرائي بالكامل — لا يوجد Image.open في الكود، كل شيء مرسوم بالكود).
5. كود/إعدادات توليد مسودة v4 بتصميم المخطوطة — **غير معروف** (ليس هذا المحرك — مثبت بصرياً).

## 6. كيف تشغّل المحرك (OBSERVED من الكود)
```bash
# المسارات المتوقعة (كما في mapkit.py): /home/user/engine/assets -> assets/ (symlink جاهز في workspace)
python3 ww1_intro_v2.py preview 2.0 5.5 10.8   # معاينات ثابتة -> /home/user/build/ww1v2/prev_*.jpg
python3 ww1_intro_v2.py render                  # 1530 إطاراً -> /home/user/build/ww1v2/frames/ (resumable)
python3 ww1_v2_audio.py                         # مكس: voice + SFX + bed -> mix_v2.wav (loudnorm -16 LUFS)
# ثم ffmpeg: frames + mix_v2.wav -> mp4 (انظر ENGINE_DETAIL_AR.md)
```

## 7. التراخيص (مذكورة في الملفات الأصلية)
- `world_1914.geojson` + `relief_eu.png`: مصدر تاريخي مرخّص **GPLv3** (انظر `HISTORICAL_BASEMAPS_GPLv3.txt` داخل assets/geo).
- الخطوط: BebasNeue, IBM Plex Mono (Bold/Regular), Oswald, PlayfairDisplay — ملفات ttf مرفقة كما كانت في المحرك.
- `WWI_Pure_Explainer_Intro_v1_Source_Recovery.zip` و`explainer_engine_src.zip`: مصادر داخلية معاد جلبها من Drive كما هي.
- كل ما في 03_RESULT مشتق من ملفاتنا على Drive (مرجع الـIDs في 05_INDEX).
