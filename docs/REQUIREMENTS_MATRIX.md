# ماتریس خواسته‌های استاد و شواهد (گروه ۷)

وضعیت: ✅ انجام و با فایل‌ها تأیید شده | ⏳ منتظر چیزی از گروه | ⚠ جزئی یا فرضیه.
شواهد عددی: `docs/VERIFICATION_REPORT.md` (اجرای `python 07_scripts/verify_deliverables.py`) و `05_logs/verified_numbers.json`.

## نرم‌افزار و داده
| خواسته‌ی استاد | شواهد | وضعیت |
|---|---|---|
| PDAL و QGIS | `docs/VERSIONS.md` (PDAL 2.10.2؛ QGIS 3.12.2 برای شکل‌ها، 3.40.15 نزد نفر ۱) | ✅ |
| دیتاست رایگان LAS/LAZ، ترجیحاً شهری/نیمه‌شهری با Ground، Building و ... | swissSURFACE3D، EPFL لوزان؛ کلاس‌های ۲، ۶، ۳، ۲۶ و ... (`01_info/metadata_table.md`)؛ استاد منبع دیگر را مجاز دانست | ✅ |
| محدوده‌ی کوچک تا Pipeline چند بار اجرا شود | Crop ۳۰۰×۳۰۰ متر، 1,981,789 نقطه؛ هر Pipeline چند ثانیه تا نیم دقیقه | ✅ |

## Checklist قبل از شروع
| خواسته | شواهد | وضعیت |
|---|---|---|
| لینک دقیق Dataset | `Raw_Data_Link.txt` | ✅ |
| CRS | EPSG:2056 (`Raw_Data_Link.txt`، `01_info/metadata_table.md`، DTM ها) | ✅ |
| واحد افقی و عمودی | متر؛ واحد عمودی از رجیستری EPSG:5728 و بازه‌ی داده تأیید شد (در هدر فایل نیست) | ✅ ⚠ |
| Raw در 00_raw بدون تغییر | هش فایل خام برابر ثبت نفر ۲ (`verify_deliverables.py`)؛ فایل در Git نیست | ✅ |
| نسخه‌ی PDAL و QGIS | `docs/VERSIONS.md` | ✅ |
| حجم Subset مناسب | 1.98 میلیون نقطه | ✅ |
| README با نام اعضا و نقش | `README.md` (۵ نام + استاد راهنما؛ شماره‌ی هر نفر حدسی است و باید تأیید شود) | ✅ ⚠ |

## مراحل اجرایی ۱ تا ۱۲
| مرحله | شواهد | وضعیت |
|---|---|---|
| ۱ محیط Conda مستقل | `environment.yml` (نفر ۱، با دو اصلاح)؛ در dry-run برای win-64 حل می‌شود؛ ساخت واقعی روی سیستم تازه آزموده نشده | ✅ ⏳ |
| ۲ `pdal info` (Metadata، Schema، Dimensions، Bounds، Point Count، CRS) | `01_info/info_full.json`، `info_metadata.json`، `info_schema.json`، `info_summary.json`؛ با فایل خام مطابقت داده شد | ✅ |
| ۳ Bounds برای Crop با Ground، Building، Vegetation | `01_info/crop_bounds.txt`؛ Crop از فایل خام = فایل نفر ۲ نقطه‌به‌نقطه | ✅ |
| ۴ `filters.outlier` | `02_pipelines/pipeline_B.json` (statistical، mean_k 12، multiplier 3.0) + حذف Class 7 | ✅ |
| ۵ `filters.smrf` | هر دو Pipeline؛ پارامترها با شبکه‌ی ۴۵ حالته تأیید شد (`05_logs/param_tests/smrf_grid_m5.csv`) | ✅ |
| ۶ `filters.expression` (`Classification == 2`) | هر دو Pipeline | ✅ |
| ۷ `writers.las` (LAZ پاک‌سازی و طبقه‌بندی‌شده) | `03_processed/pipeline_{A,B}_classified.laz` و `_ground.laz` | ✅ |
| ۸ `writers.gdal` (DTM) | `04_dtm/pipeline_{A,B}_dtm_*.tif`؛ مقدارها با محاسبه‌ی مستقل IDW تأیید شد | ✅ |
| ۹ دو Pipeline A (بدون) و B (با Noise Removal) | `02_pipelines/pipeline_A*.json`، `pipeline_B*.json`؛ تفاوتشان فقط دو مرحله‌ی Noise است | ✅ |
| ۱۰ حداقل دو Resolution | 1 m و 0.5 m برای هر دو Pipeline | ✅ |
| ۱۱ ثبت Runtime، Initial، Final، Reduction، Resolution، Output Size، تفاوت خروجی‌ها | `05_logs/results_comparison.csv`، `runtime_by_machine.csv`، `comparison_table_professor_format.csv`، `diff_stats_recomputed.json`؛ Runtime فقط Linux | ✅ ⏳ |
| ۱۲ ذخیره: JSON، Command، نسخه‌ی PDAL، README، Processed Data، Output Raster | همه در مخزن (Command: `python 07_scripts/run_all.py`) | ✅ |
| «یک JSON Pipeline واحد» (هدف پروژه) | `02_pipelines/pipeline_{A,B}_full.json`؛ LAZ ها یکسان، DTM ها تا ۰٫۱ m متفاوت (علت: نقاط روی شعاع IDW) | ✅ ⚠ |

## مقایسه‌ی Pipeline A و B: اثر Noise Removal بر ...
| مورد | جواب (با شاهد) | وضعیت |
|---|---|---|
| تعداد نقاط | −47,749 نقطه (2.41٪)؛ زمین 805,771 → 805,221 | ✅ |
| Runtime | Linux: از Crop‌شده 3.10 → 19.08 s؛ از تایل خام 15.8 → 29.9 s؛ Windows هنوز اندازه‌گیری نشده | ✅ ⏳ |
| Ground Classification | F1 0.9850 → 0.9848؛ نشت سقف 0.037٪ → 0.043٪ (محاسبه‌ی مستقل) | ✅ |
| DTM | 87.8٪ (1 m) و 93.6٪ (0.5 m) خانه‌ها دقیقاً برابر؛ RMSE 0.076 / 0.066 m | ✅ |
| Artifacts | NoData زیر ساختمان‌ها؛ حذف نمای ساختمان و تاج درخت؛ دو خانه‌ی حدی (توضیح فرضیه، روی ابر نقاط بررسی نشده) | ✅ ⚠ |

## «Validation و تحلیل کمی اجباری»
| مورد | شواهد | وضعیت |
|---|---|---|
| مقایسه‌ی A و B، Point Count قبل و بعد، Runtime، دو Resolution | `verified_numbers.json`، جدول‌ها | ✅ |
| ثبت PDAL Version، Command، Parameters | `docs/VERSIONS.md`، `run_all.py`، `docs/decisions.md`، `docs/parameters_member3.md` | ✅ |
| بررسی قابلیت Reproduction کامل | همان ورودی: هش‌ها یکسان (Linux و DTM روی Windows)؛ از تایل خام: نقاط و کلاس‌ها یکسان، هش متفاوت (هدر)؛ اجرای کامل روی Windows با محیط تازه ⏳ | ✅ ⏳ |

## جدول مقایسه‌ی پیشنهادی و DTM ها
| مورد | شواهد | وضعیت |
|---|---|---|
| ستون‌های Pipeline ID تا Observed Artifacts | `05_logs/comparison_table_professor_format.csv` (با همان ۱۰ ستون) | ✅ |
| DTM: جزئیات، Smoothness، NoData، Artifacts، File Size، Runtime | `05_logs/dtm_surface_metrics.csv`، `results_comparison.csv` | ✅ |

## Reproducibility
نام Input، Data Source، CRS، PDAL Version، Operating System، JSON، Parameters، Command، Output Names، Folder Structure، Software Version، README: همه ثبت شده (`Raw_Data_Link.txt`، `docs/provenance.md`، `docs/VERSIONS.md`، `README.md`) ✅. «با یک یا چند Command» → `python 07_scripts/run_all.py` ✅ (روی Windows آزموده نشده ⏳).

## Figureها
Flowchart ✅ `flowchart_pipelines.png` | Raw ✅ | Cropped ✅ | Noise Before/After ✅ `fig5_noise_before_after.png` | Ground Classification ✅ | Ground-only ✅ | DTM A و B ✅ | Resolution Comparison ✅ | Difference Map ✅ `fig_diff_1m.png`.

## خروجی‌های اجباری و Checklist نهایی
| مورد | وضعیت |
|---|---|
| JSON Pipeline، README اجرایی، خروجی pdal info، Clean/Classified LAZ، DTM ها، Flowchart | ✅ |
| جدول Runtime، جدول Point Count، مقایسه‌ی A و B و دو Resolution | ✅ (Runtime Windows ⏳) |
| Raw_Data_Link.txt با Citation و لینک | ✅ (لینک Cloud گروه ⏳) |
| Raw/Processed Data یا لینک Cloud | ⏳ |
| Code / Commands، Figures و Maps | ✅ |
| README مرحله‌به‌مرحله | ✅ |
| گزارش Word، گزارش PDF | ⏳ منتظر قالب (پیش‌نویس کامل با شکل‌ها آماده است) |
| Presentation حداکثر ۱۲ اسلاید | ⏳ ساخته نشده |
| حداقل ۸ Reference معتبر | ✅ در پیش‌نویس گزارش (۱۰ منبع، ۹ تا تأییدشده از منبع اصلی)؛ ⏳ انتقال به قالب |
| پاسخ ۱۴ سؤال Discussion | ✅ در پیش‌نویس گزارش؛ ⏳ انتقال به قالب |
