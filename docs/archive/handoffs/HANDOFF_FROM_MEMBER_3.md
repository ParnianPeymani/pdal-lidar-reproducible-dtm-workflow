# تحویل نفر ۳ (Pipeline Engineer) به نفر ۴ و ۵ (و نفر ۱)
*Handoff from Member 3 — 2026-11-19*

## ۱. وضعیت کار نفر ۳
**تمام‌شده:** Pipeline A و B (JSON)، تنظیم و توجیه پارامترها بر پایه‌ی sweep روی داده‌ی واقعی، LAZ طبقه‌بندی‌شده و فقط‌زمین، اعتبارسنجی `--validate`، ۳ بار اجرای هر Pipeline، لاگ Provenance، Flowchart، نمودار sweep، بخش گزارش (فارسی).
**شروع‌شده، نفر ۴ تمام می‌کند:** DTMها. دو رزولوشن (۰٫۵ و ۱ متر) برای A و B تولید شده‌اند، ولی `radius` و `window_size` فقط مقدار اولیه‌اند و NoData بالاست (۲۵٪ و ۱۷٫۵٪).
**انجام نشده / نیاز به گروه:** بررسی چشمی نتیجه‌ی SMRF در QGIS (ما فقط معیار عددی داریم)، اجرا روی فایل خام کامل، اجرا و تست روی سیستم‌های گروه (ویندوز).

## ۲. فایل‌ها (ساختار همان پوشه‌های پروژه)
| مسیر | محتوا |
|---|---|
| `02_pipelines/pipeline_A.json`, `pipeline_B.json` | مرحله‌ی ۱: Crop → Reset → [Outlier+Remove فقط B] → SMRF → LAZ طبقه‌بندی‌شده → ground → LAZ زمین |
| `02_pipelines/pipeline_{A,B}_dtm_{50cm,1m}.json` | مرحله‌ی ۲ (نفر ۴): LAZ زمین → writers.gdal |
| `03_processed/pipeline_{A,B}_{classified,ground}.laz` | خروجی‌ها (نفر ۴ از `*_ground.laz` استفاده می‌کند) |
| `04_dtm/*.tif` | DTMهای اولیه (۴ فایل) |
| `05_logs/run_{A,B}_0{1,2,3}.json` | لاگ هر اجرا: تاریخ، OS، نسخه PDAL، SHA-256 ورودی و JSON، دستور، exit، Runtime هر مرحله |
| `05_logs/results_member3.csv` | جدول نتایج A/B (تعداد نقاط، کاهش، F1، Runtime، NoData، حجم فایل) |
| `05_logs/param_tests/*.csv` | نتایج sweep (۹ ترکیب outlier، ۳۶ ترکیب SMRF) |
| `05_logs/hashes_run3.txt`, `hashes_run4.txt` | هش خروجی‌ها در دو اجرای جدا (یکسان) |
| `06_figures/flowchart_pipelines.png/.mmd`, `smrf_sweep_window_slope.png` | شکل‌ها |
| `07_scripts/run_pipeline.py`, `param_sweep.py`, `summarize_member3.py` | اسکریپت‌ها (کراس‌پلتفرم) |
| `docs/parameters_member3.md`, `decisions.md`, `provenance.md`, `report_section_pipeline.md` | جدول پارامتر، تصمیم‌ها، Provenance، بخش گزارش |

## ۳. دستورها (از ریشه‌ی پروژه، محیط `lidar`)
```
conda activate lidar
python 07_scripts/run_pipeline.py A 00_raw/input_cropped_by_member2.laz "([2533250,2533550],[1152400,1152700])" 01
python 07_scripts/run_pipeline.py B 00_raw/input_cropped_by_member2.laz "([2533250,2533550],[1152400,1152700])" 01
python 07_scripts/summarize_member3.py          # جدول نتایج و اختلاف A/B
```
ورودی `input_cropped_by_member2.laz` همان `03_processed/swisssurface3d_2533_1152_cropped.laz` نفر ۲ است (SHA-256: `cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44`) که در `00_raw` کپی شده. اگر فایل خام را دارید، می‌توانید `--readers.las.filename=` را به آن بدهید؛ باید همان ۱٬۹۸۱٬۷۸۹ نقطه بدهد (من این را آزمایش نکرده‌ام).

## ۴. نتایج کلیدی (شماره‌ها از `results_member3.csv`)
| | A | B |
|---|---|---|
| نقاط نهایی | 1,981,789 | 1,934,040 (−2٫409٪) |
| نقاط زمین | 805,771 | 805,221 |
| F1 نسبت به کلاس ۲ ارائه‌دهنده | 0٫9850 | 0٫9848 |
| Runtime مرحله‌ی ۱ (میانگین ۳ بار) | 3٫10 s | 19٫08 s |
| DTM 1 m: min/mean/max | 385٫76/394٫34/400٫59 | 385٫74/394٫33/400٫59 |
| NoData 0٫5 m / 1 m | 24٫7٪ / 17٫5٪ | 25٫0٪ / 17٫8٪ |
اختلاف DTM (B−A، 1 m): RMSE ≈ 0٫076 m، میانگین ≈ −0٫003 m، بیشینه‌ی مطلق ≈ 5 m (موضعی؛ باید در QGIS بررسی شود).
**Runtimeها روی کانتینر ابری ۲ هسته‌ای به‌دست آمده‌اند؛ مقایسه‌ی A/B معتبر است ولی اعداد مطلق برای گزارش باید روی سیستم گروه دوباره اندازه‌گیری شوند (نفر ۵).**

## ۵. کار نفر ۴ (Raster/GIS) — فقط به خروجی‌های نفر ۳ نیاز دارد
1. `*_ground.laz` و JSONهای DTM آماده‌اند؛ می‌توانید همین الان شروع کنید. اگر پارامتر writers.gdal را عوض می‌کنید، فایل JSON را تغییر دهید (نه خروجی را دستی) و در `decisions.md` ثبت کنید.
2. NoData: زیر ساختمان‌ها نقطه‌ی زمین وجود ندارد. تصمیم بگیرید حفره‌ها پر شوند (`window_size`، `radius` بزرگ‌تر) یا به‌عنوان NoData بمانند، و دلیلش را بنویسید.
3. QGIS: Hillshade/Slope، رستر تفاضل B−A، آمار تفاضل (من فقط عدد کلی داده‌ام: RMSE، میانگین)، Histogram، پروفایل مقطع، شکل‌های گزارش. بیشینه‌ی اختلاف ≈ 5 m را محل‌یابی کنید.
4. بررسی چشمی SMRF روی ساختمان‌های بزرگ (سقف‌ها نباید زمین باشند) و ثبت در `decisions.md`.

## ۶. کار نفر ۵ (Analyst) — فقط به خروجی‌های نفر ۳ نیاز دارد
1. جدول اجرا: `05_logs/run_*.json` و `results_member3.csv` را کامل کنید (Pipeline ID، Noise Removal، نقاط اولیه/نهایی، Reduction، Runtime، Resolution، Output Size، NoData، Artifacts).
2. Runtime را روی سیستم گروه ۳ بار دوباره اندازه بگیرید (`run_pipeline.py` همه را لاگ می‌کند).
3. نکته‌ی تحلیلی برای Discussion: داده از قبل بدون نویز است؛ outlier آماری بیشتر پوشش گیاهی را علامت زد (۱۰٫۹٪ کلاس ۳ در multiplier 2.2)، نه نویز واقعی؛ B ≈۶ برابر کندتر ولی تقریباً همان کیفیت. محدودیت‌ها: ارزیابی نسبت به کلاس ۲ ارائه‌دهنده است (مرجع، نه حقیقت)؛ یک ناحیه، یک دیتاست؛ کلاس‌های ۲۶ و ۲۷ در مستندات swisstopo توضیح داده نشده‌اند.

## ۷. نکته برای نفر ۱
- `run_all.sh` باید همین دو دستور `run_pipeline.py` (برای A و B) را صدا بزند؛ روی ویندوز `.sh` اجرا نمی‌شود، پس بهتر است `run_all.py` یا `.bat` باشد.
- تست بازتولید: با محیط تازه و فایل خام، بررسی کنید تعداد نقاط ۱٬۹۸۱٬۷۸۹ است و هش خروجی‌ها (`hashes_run4.txt`) یکسان می‌شود. در من خروجی دو اجرا روی یک سیستم یکسان بود؛ روی ویندوز یا نسخه‌ی دیگر PDAL تضمین نشده.

## ۸. هشدارهای صداقت علمی
- تمام عددها از اجرای واقعی آمده‌اند، ولی کار با کمک ابزار AI انجام شده؛ طبق قوانین استاد گروه مسئول بررسی است. حداقل یک بار sweep و A/B را خودتان اجرا کنید.
- ورودی همان فایل Crop نفر ۲ است نه فایل خام.
- پیشنهاد Commit: `pipelines: add A/B with tuned SMRF and outlier parameters` و `docs: add decisions, provenance and results for pipelines`.
