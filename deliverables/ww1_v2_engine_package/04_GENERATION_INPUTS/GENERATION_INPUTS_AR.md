# كل ما استُخدم في توليد المقدمة (GENERATION_INPUTS)
قائمة مُثبتة من الكود (`ww1_intro_v2.py` + `ww1_v2_audio.py` + `mapkit.py`) — كل مدخل ودوره:

## 1. الصوت (السرد)
| المدخل | الملف هنا | الدور في التوليد |
|---|---|---|
| **take الصوت الأصلي** | `voice_take_v1_source.mp3` (392KB, ~48.98s) | السرد البشري — الكود يشير إليه باسم `voice_take_v1.mp3` (docstring السطر 2 + `ww1_v2_audio.py` سطر ffmpeg). هذا هو "كلمة العبور" بين النص والصوت: كل التوقيتات (words.json) محسوبة عليه. |

## 2. التوقيت (النص)
| المدخل | الملف هنا | الدور |
|---|---|---|
| ساعة الكلمات | `words.json` | [بداية, نهاية, كلمة] لكل كلمة من 151 كلمة (0→48.54s) — تُربط بها: أختم القبول (s1)، إضاءة كلمات البند 6 (s2)، وتوقيتات SFX في `ww1_v2_audio.py` |
| السيناريو | `WWI_V2_Root_Fix_FULL_FILM_SCRIPT_DRAFT.md` | نص الفيلم الكامل (المقدمة = ثلثه الأول) — سياق النص المُسرَّد |

## 3. البصر (أصول)
| المدخل | الملف هنا | الدور |
|---|---|---|
| 5 خطوط | `assets_used/fonts/*.ttf` | BebasNeue (عناوين/تسميات)، Oswald/PlayfairDisplay (نصوص/أناقة)، IBMPlexMono (لوحة/أرقام) |
| حدود 1914 | `assets_used/geo/world_1914.geojson` | polygons الدول التاريخية (7 دول ملوّنة + البقية محايدة) |
| تضاريس أوروبا | `assets_used/geo/relief_eu.png` | shading الأرض + نسيج المسرح |
| ترخيص الخرائط | `assets_used/geo/HISTORICAL_BASEMAPS_GPLv3.txt` | **GPLv3** — يجب الإبقاء عليه مع أي إعادة نشر للبيانات |
| نسيج العالم (cache) | داخل `01_ENGINE/source_local/assets/geo/world_tex_lcc.png` | **مُولَّد** أثناء التشغيل من المصدرين أعلاه — ليس مدخلاً مستقلاً |

## 4. الكود (المنطق)
`01_ENGINE/source_local/` كاملاً: `ww1_intro_v2.py` (المشاهد — كل عنصر بصري مرسوم إجرائياً: لا صور خارجية إطلاقاً، لا Image.open)، `fxkit.py`، `mapkit.py`، `ww1_v2_audio.py` (توليد كل المؤثرات من numpy — لا مكتبة أصوات جاهزة)، `quality_gate.py`، `EXPLAINER_VISUAL_SYSTEM.md` (قواعد الأسلوب).

## 5. الاسترداد الجيني (genealogy)
`WWI_Pure_Explainer_Intro_v1_Source_Recovery.zip` — استرداد مصدر **v1** (إصدار "the agent الآخر" الذي أعاد v2 بناءه). محفوظ للمرجع التاريخي: كيف بدأ النص والتصميم قبل إعادة البناء.

## 6. مسار التوليد الكامل (من الكود إلى MP4)
1. `words.json` + take الصوت → توليد تلقائي لتوقيتات المشاهد (كل فعل مُسرَّد = حدث بصري)
2. `ww1_intro_v2.py render` → 1530 إطاراً JPG (quality 93) في `/home/user/build/ww1v2/frames/`
3. `ww1_v2_audio.py` → `mix_v2.wav` (voice + SFX procedural + bed مكتوم −17dB + loudnorm −16 LUFS)
4. ffmpeg: frames (30fps) + mix_v2.wav → **WWI_Explainer_Intro_v2.mp4** (51.000s)

## 7. ما لم يُستخدم (للأمانة)
- لا أرشيف صور (المقدمة إجرائية 100%).
- لا موسيقى ملحنين — الـ"bed" في الكود طبقات ضجيج/نقرات مُولَّدة رياضياً (تُسمع كأجواء خفيفة، وتُدفن −17dB تحت الصوت).
- لا TTS — السرد بشري (take واحد).
