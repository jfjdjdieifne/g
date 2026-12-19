# محرك WW1 v2 — توثيق تفصيلي (ENGINE_DETAIL)
كل سطر أدناه مأخوذ من الكود الفعلي (traceable إلى ملف/دالة/ثابت). الكود في `source_local/` (مطابق حرفياً لـ`snapshot_unpacked/` = snapshot وقت WWI V2 — مُثبت بـdiff).

## 1. الملفات
| الملف | الحجم | الدور |
|---|---|---|
| `ww1_intro_v2.py` | 40.7KB | المُخرِّج الرئيسي: 9 مشاهد + frame(t) + render() |
| `fxkit.py` | 18.7KB | مكتبة تأثيرات 2D (ورق، مسرح، غبار، أختام، كاميرا، grain) |
| `mapkit.py` | 18.9KB | محرك خرائط تاريخية (projection + texture + render_map + أسهم) |
| `ww1_v2_audio.py` | 6.0KB | المكس الصوتي الكامل (SFX + voice + ducking + loudnorm) |
| `quality_gate.py` | 5.2KB | بوابة جودة آلية على MP4 (تشبع/تنوع/ثبات/أحداث) |
| `words.json` | 2.9KB | ساعة الكلمات: [بداية, نهاية, كلمة] من 0 إلى 48.54s |
| `EXPLAINER_VISUAL_SYSTEM.md` | 12.7KB | نظام الأسلوب البصري الذي بُني عليه v2 |
| `assets/fonts/` | 5 ttf | BebasNeue-Regular, IBMPlexMono-Bold/Regular, Oswald-Variable, PlayfairDisplay-Variable |
| `assets/geo/` | 3 مصادر + 1 cache | `world_1914.geojson` (حدود 1914), `relief_eu.png` (تضاريس), `HISTORICAL_BASEMAPS_GPLv3.txt` (الترخيص GPLv3), `world_tex_lcc.png` (**مُولَّد** بواسطة `build_world_texture()` — cache وليس أصلاً أصلياً) |

## 2. الثوابت الجوهرية (ww1_intro_v2.py)
- `FPS = 30` · `OFF = 0.5` (السرد يبدأ عند 0.5 ث) · `DUR = 51.0` · `V(x) = x + OFF` (تحويل زمن السرد → زمن الفيديو)
- `BUILD = /home/user/build/ww1v2` (مجلد الخرج)
- `COL`: ألوان 7 دول (DE أحمر، AH برتقالي، RS أزرق، RU أخضر، FR أزرق، UK بنفسجي، BE أصفر)
- `CITY`: إحداثيات VIENNA/BELGRADE/SARAJEVO/BERLIN (+ ST PETERSBURG/BRUSSELS/LONDON في s13)
- `DEMANDS`: نصوص المطالب العشر (10 demands) — منها البند 6 "Austro-Hungarian officials take part in the investigation on Serbian soil" (المرفوض تاريخياً)
- `TICK_ORDER = [0,1,2,3,4,6,7,8,9]` — 9 علامات قبول من 10: **البند 6 وحده لا يُعلَّم** = تنفيذ مرئي لجملة "It refused one"
- `T_TICK_T`: أوقات العلامات مرتبطة بساعة الكلمات (V(0.45) + منحنى 2.85*(k/8)^0.85)

## 3. المشاهد التسعة (SCENES) — الزمن زمن فيديو (بعد OFF)
| # | النافذة | الدالة | المحتوى |
|---|---|---|---|
| 1 | 0.0–4.6 | `s1` | مسرح أحمر + عنوان "AUSTRIA-HUNGARY'S ULTIMATUM TO SERBIA" + شبكة 10 بطاقات مطالب تدخل + علامات قبول خضراء متتالية + عدّاد "SERBIA ACCEPTED n/10" |
| 2 | 4.6–9.9 | `s2` | بطاقة "DEMAND NO. 6" (DOC = paper_card) + الكلمات تُضاء كلمة-بكلمة حسب words.json + ختم **REFUSED** + عدسة تفحص + صورة صربيا (silhouette) + "SERBIA'S REPLY · 25 JULY 1914" |
| 3 | 9.9–12.1 | `s3` | خريطة فيينا→بلغراد + سهم ينمو + صدمة موجية + ختم **WAR** عند الوصول |
| 4 | 12.1–15.9 | `s4` | مسرح أزرق + ورقة تقويم "28 JULY 1914" تسقط وتستقر ثم **ترجع صفحاتها** (flip) إلى 28 يونيو مع عدّاد أيام سالب |
| 5 | 15.9–18.6 | `s5` | تاج + "FRANZ FERDINAND" + "SOPHIE" + هيراركية أسماء + شق زجاج (crack) + ختم **ASSASSINATED** |
| 6 | 18.6–35.5 | `smap` | فصل الخريطة الكامل: سراييفو → ألمانيا تعلن على روسيا/فرنسا (سهمان) → أسهم شليفن عبر بلجيكا + شارة **NEUTRAL** تنقسم وتسقط (انتهاك الحياد) → بريطانيا (وضع ليل + أضواء مدن) → عدّاد **37 DAYS** → موجة دائرية تجتاح أوروبا + مفتاح الألوان |
| 7 | 35.5–38.8 | `s11` | 6 ميداليات دول + حلقات "NOT ONE AUTOMATIC CHAIN" → عند V(37.12) **تنفجر الروابط** (clank) → "CHOICES" |
| 8 | 38.8–43.8 | `s12` | 4 بطاقات اختيارات: ULTIMATUM (23 July) / MOBILIZATION (30 July) / WAR PLANS / CROSS BORDERS (1 Aug) |
| 9 | 43.8–51.0 | `s13` | خريطة + سؤال "SO WHAT CHANGED AT EACH STEP?" + مسار مرقّم: SARAJEVO→VIENNA→ST PETERSBURG→BERLIN→BRUSSELS→LONDON مع تسميات (ASSASSINATION/ULTIMATUM/MOBILIZATION/WAR DECLARATIONS/INVASION/BRITAIN JOINS) + عنوان **WORLD WAR I** متدرّج ذهبي + end hold |

- **WHIPS** (انتقالات whip) عند 12.1 (+1), 15.9 (−1), 35.5 (+1), 38.8 (−1) — عبر `X.whip` مع ramp 0.14s
- **FLASHES** عند 9.9 (0.7), 18.6 (0.5), 43.8 (0.35) — عبر `X.flash` decay 0.2s
- `frame(t)`: يبني الإطار → يطبق WHIPS/FLASHES → `X.finish(img, t, grain=5.5)` (grain+vignette+warm)
- `render()`: 1530 إطاراً `f{i:05d}.jpg` quality=93، **resumable** (يتخطى الموجود)، حفظ atomic (.tmp ثم os.replace)

## 4. مكتبة التأثيرات (fxkit.py) — القائمة الكاملة
`clamp, ease_out, ease_io, ease_back, prog` (.easing) · `smoke, _octaves` (دخان إجرائي) · `paper, paper_card, rounded` (ورق/بطاقات) · `stage` (إضاءة مسرح + smoke_col) · `dust` (غبار متوهج) · `text_layer(txt, fnt, size, fill, stroke, stroke_fill, track)` (نصوص بحدود) · `gradient_fill` (تدرّج ذهبي) · `put(base, im, cx, cy, alpha, scale, rot, shadow...)` (تركيب بظل — CENTER-anchored) · `wrap` (التفاف نص) · `stamp(text, size, color, rot)` (أختام مطاطية) · `check_icon, x_icon` ✓/✗ · `flag(code), medallion(code), icon(kind)` (أيقونات إجرائية: scroll/crown/magnifier…) · `silhouette` (حدود دول) · `cam2d(z, cx, cy, rot, shake)` (كاميرا 2D) · `shake_at(t, hits, amp, decay, freq)` (اهتزاز عند أحداث) · `flash, whip, zoom_blur` (انتقالات) · `finish(img, t, grain, vignette, warm)` (المعالجة النهائية) · `up` (تكبير مصفوفات numpy→PIL) · `_relief_crop` (قصّ التضاريس للـstage)

## 5. محرك الخرائط (mapkit.py)
- **الإسقاط:** Mercator معدّل (نسبة ~70px/درجة عرض) — `proj/unproj/P`
- `build_world_texture()`: يبني `world_tex_lcc.png` من relief + geojson (الـcache المذكور أعلاه)
- `_load_geoms()`: يحمّل polygons الدول من `world_1914.geojson` → `GEOMS/GEOM/BOUNDS`
- `class Cam(lon, lat, z, tilt, rot)`: كاميرا الخريطة + `lerp_cam` للحركة السلسة
- `render_map(cam, fills, lifts, night, border_alpha, extra_rims, desat_neutral)`: رسم الخريطة (بحار بتدرّج، أرض بتضاريس، إضاءة ليل، حدود) — fills=ألوان الدول، lifts=ارتفاع extrusion للدول
- `arc_points/draw_arrow/ring/pin/line_blend/label`: سهم مقوّس بتوهج، حلقة، دبوس نابض، تسميات بحدود (BebasNeue)

## 6. خط الأنابيب الصوتي (ww1_v2_audio.py) — تفصيل كامل
- `SR=44100, DUR=51.0, OFF=0.5`
- **الأدوات:** `thump` (هبوط 70→38Hz), `boom` (انفجار منخفض), `whoosh` (رياح 0.45s), `tick` (نقرة 2600Hz), `crack` (شق زجاج), `clank` (اصطدام معدني), `stamp_sfx` (ختم) — كلها procedural numpy.
- **الأحداث (كلها مرتبطة بساعة الكلمات V()):**
  - 9 ticks على علامات القبول (T_TICKS) + 30 tick سريع (14.14→15.1 = تقليب صفحات التقويم) + 18 tick (29.86→30.55 = عدّاد الأيام)
  - booms عند V(4.32/10.55/26.2/37.4/48.0) — لحظات الذروة
  - stamp_sfx عند أوقات الخوادم/الأختام (7+4)
  - crack عند V(17.6) (شق الزجاج) + clank عند V(37.12) (انكسار الروابط)
  - whoosh عند 13 انتقال مشهد + 5 لطيران الأسهم
  - thump عند 12.42 (هبوط التقويم)
- **الصوت البشري:** يقرأ take الصوت (voice_take_v1.mp3 → mono 44.1k) ويثبّته عند OFF=0.5
- **المعالجة:** sidechain ducking (الموسيقى −17dB تحت الصوت، SFX −12dB مع duck إضافي)، fade in/out، `loudnorm=I=-16:TP=-1.5:LRA=11` → `mix_v2.wav`، ثم تقرير `ebur128`.

## 7. بوابة الجودة (quality_gate.py)
عتبات آلية `TH = {vivid_min: 0.25, hue_families_min: 4, flat_max: 0.35, static_max: 4.0, events_per10: 4.0}` — تفحص MP4 عبر imageio_ffmpeg: colorfulness, saturation, flat_ratio, vivid_ratio, hue_hist → `gate(path)`.

## 8. ثغرات/ملاحظات تشغيلية (موثّقة لا مخفيّة)
- `mapkit.py` يقرأ من `/home/user/engine/assets/...` — في الـworkspace الحالي `/home/user/engine/assets` **symlink** إلى `explainer_engine/assets` (جاهز للتشغيل كما هو).
- الكود يُرجع `words.json` من مجلد العمل — شغّل من داخل مجلد المحرك.
- BebasNeue caps-only (لا أحرف صغيرة) — معروف من تشغيلات سابقة.
- `render()` يكتب 1530 إطاراً (≈300MB) — resumable.
