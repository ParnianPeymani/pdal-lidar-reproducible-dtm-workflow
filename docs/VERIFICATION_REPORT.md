# گزارش صحت‌سنجی مخزن گروه ۷

نتیجه: 93 مورد درست (PASS)، 0 مورد خطا (FAIL)، 5 مورد در انتظار (PENDING)، 3 یادداشت.

همه‌ی اعداد از روی خود فایل‌ها دوباره محاسبه شده‌اند (`python 07_scripts/verify_deliverables.py`).


## 1 داده و چک‌لیست قبل از شروع

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | لینک دقیق Dataset ذخیره شده | Raw_Data_Link.txt دارای لینک است |
| PASS | Citation در Raw_Data_Link.txt |  |
| PASS | CRS مشخص شده | EPSG:2056 ثبت شده است |
| PASS | واحد افقی و عمودی مشخص | واحد ارتفاع و مرجع آن در Raw_Data_Link.txt آمده |
| PASS | فایل Raw بدون تغییر (هش = هش ثبت‌شده‌ی نفر ۲) | SHA-256 برابر است (135,950,660 بایت) |
| PASS | خروجی pdal info نفر ۲ با فایل خام می‌خواند (تعداد نقاط و محدوده) | 21,041,805 نقطه، محدوده یکی است |
| PASS | CRS افقی فایل خام LV95 است |  |
| PASS | خروجی pdal info موجود: info_full.json |  |
| PASS | خروجی pdal info موجود: info_metadata.json |  |
| PASS | خروجی pdal info موجود: info_schema.json |  |
| PASS | خروجی pdal info موجود: info_summary.json |  |
| PASS | pdal info شامل Metadata، Schema، Dimensions، Bounds، Point Count و CRS | همه‌ی ۶ بخش در 01_info/info_full.json هست |

## 2 Crop

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | Bounds در crop_bounds.txt با Pipeline ها یکی است | ([2533250,2533550],[1152400,1152700]) |
| PASS | هش فایل Crop‌شده نفر ۲ | برابر مقدار ثبت‌شده |
| PASS | Crop از فایل خام = فایل Crop‌شده‌ی نفر ۲ (همان نقاط) | 1,981,789 نقطه، مجموعه‌ی نقاط یکسان |
| PASS | شمارش کلاس‌های نفر ۲ با داده می‌خواند | 10 کلاس، همه‌ی تعدادها برابر |
| PASS | کلاس نویز (7 یا 18) در داده‌ی منبع نیست | داده از قبل بدون کلاس نویز است |

## 3 JSON Pipeline

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | محیط Conda مستقل با نام lidar و PDAL 2.10.2 | environment.yml |
| PASS | environment.yml بدون نصب تکراری با pip |  |
| PASS | JSON معتبر برای PDAL: pipeline_A.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_A_dtm_1m.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_A_dtm_50cm.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_A_full.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_A_ground.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_dtm_1m.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_dtm_50cm.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_full.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_ground.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_mult22.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_mult22_dtm_1m.json |  |
| PASS | JSON معتبر برای PDAL: pipeline_B_mult22_dtm_50cm.json |  |
| PASS | Pipeline A شامل Crop، SMRF، Expression و Writer ها و بدون Outlier | readers.las ← filters.crop ← filters.assign ← filters.smrf ← writers.las ← readers.las ← filters.expression ← writers.las |
| PASS | Pipeline B شامل filters.outlier | readers.las ← filters.crop ← filters.assign ← filters.outlier ← filters.expression ← filters.smrf ← writers.las ← readers.las ← filters.expression ← writers.las |
| PASS | تفاوت A و B فقط حذف Noise است (filters.outlier و filters.expression اضافه) | مراحل اضافه در B: ['filters.outlier', 'filters.expression'] |
| PASS | پارامترهای Outlier ثبت و برابر تصمیم‌ها (statistical، mean_k 12، multiplier 3.0) | {"type": "filters.outlier", "tag": "outlier", "method": "statistical", "mean_k": 12, "multiplier": 3.0, "class": 7, "inputs": ["reset_class"]} |
| PASS | پارامترهای SMRF برابر تصمیم‌ها (cell 1.0، slope 0.1، window 30، threshold 0.3، scalar 1.25) | {"type": "filters.smrf", "tag": "smrf", "cell": 1.0, "slope": 0.1, "window": 30.0, "threshold": 0.3, "scalar": 1.25, "inputs": ["remove_noise"]} |
| PASS | انتخاب زمین با Classification == 2 | ['Classification != 7', 'Classification == 2'] |
| PASS | حذف واقعی Noise (Classification != 7) | filters.outlier فقط علامت می‌زند؛ حذف با Expression انجام می‌شود |
| PASS | writers.gdal Pipeline A، 1m: resolution، idw، radius، window_size | {"resolution": 1.0, "output_type": "idw", "radius": 1.5, "window_size": 3} |
| PASS | writers.gdal Pipeline B، 1m: resolution، idw، radius، window_size | {"resolution": 1.0, "output_type": "idw", "radius": 1.5, "window_size": 3} |
| PASS | writers.gdal Pipeline A، 50cm: resolution، idw، radius، window_size | {"resolution": 0.5, "output_type": "idw", "radius": 1.0, "window_size": 3} |
| PASS | writers.gdal Pipeline B، 50cm: resolution، idw، radius، window_size | {"resolution": 0.5, "output_type": "idw", "radius": 1.0, "window_size": 3} |
| PASS | یک JSON واحد برای هر Pipeline (pipeline_*_full.json) | علاوه بر JSON های مرحله‌ای |

## 4 خروجی‌ها (LAZ، DTM)

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | فایل موجود: 03_processed/pipeline_A_classified.laz | 12,882,999 بایت |
| PASS | فایل موجود: 03_processed/pipeline_A_ground.laz | 5,071,163 بایت |
| PASS | فایل موجود: 03_processed/pipeline_B_classified.laz | 12,554,041 بایت |
| PASS | فایل موجود: 03_processed/pipeline_B_ground.laz | 5,064,826 بایت |
| PASS | Final Point Count فقط‌زمین A و B | A 805,771  B 805,221 |
| PASS | نقاط بعد از حذف Noise (A = Initial، B = Initial − 47,749) |  |
| PASS | A: کلاس‌ها فقط 0، 1 و 2 | [0, 1, 2] |
| PASS | B: کلاس 7 (Noise) باقی نمانده |  |
| PASS | LAZ فقط‌زمین A همه کلاس 2 |  |
| PASS | LAZ فقط‌زمین B همه کلاس 2 |  |
| PASS | نقاط B زیرمجموعه‌ی نقاط A هستند و حذف‌شده‌ها 47,749 تا | حذف‌شده: 47,749 |
| PASS | چگالی و فاصله‌ی نقاط در جدول نفر ۲ درست است | {"raw_tile_pts_per_m2": 21.04, "crop_pts_per_m2": 22.02, "crop_spacing_m": 0.213, "ground_pts_per_m2": 8.95} |
| PASS | ترتیب نقاط A با فایل منبع یکی است (برای محاسبه‌ی F1) |  |
| PASS | F1 و نشت سقف برابر گزارش نفر ۳ (A 0.9850 / 0.037٪، B 0.9848 / 0.043٪) | {"A": {"precision": 0.9832, "recall": 0.9869, "f1": 0.985, "roof_leak_pct": 0.037}, "B": {"precision": 0.9833, "recall": 0.9863, "f1": 0.9848, "roof_leak_pct": 0.043}} |
| PASS | DTM A 1m: اندازه‌ی خانه 1.0 m، NoData −9999، CRS EPSG:2056 | 301×301 خانه، NoData 17.48٪، ارتفاع 385.76 تا 400.59 |
| PASS | DTM A 50cm: اندازه‌ی خانه 0.5 m، NoData −9999، CRS EPSG:2056 | 601×601 خانه، NoData 24.68٪، ارتفاع 385.75 تا 400.80 |
| PASS | DTM B 1m: اندازه‌ی خانه 1.0 m، NoData −9999، CRS EPSG:2056 | 301×301 خانه، NoData 17.82٪، ارتفاع 385.74 تا 400.59 |
| PASS | DTM B 50cm: اندازه‌ی خانه 0.5 m، NoData −9999، CRS EPSG:2056 | 601×601 خانه، NoData 24.99٪، ارتفاع 385.75 تا 400.80 |
| PASS | نقاط زمین همه داخل محدوده‌ی Crop |  |
| PASS | مقدار DTM A (1m) = درون‌یابی IDW نقاط زمین (محاسبه‌ی مستقل ۳۰۰ خانه) | 268 خانه، میانه‌ی اختلاف 7.7e-06 m، بیشینه 0.0000 m (توان IDW پیش‌فرض = 1) |
| PASS | مقدار DTM A (50cm) = درون‌یابی IDW نقاط زمین (محاسبه‌ی مستقل ۳۰۰ خانه) | 269 خانه، میانه‌ی اختلاف 7.4e-06 m، بیشینه 0.0000 m (توان IDW پیش‌فرض = 1) |
| PASS | DTM A و B روی یک شبکه‌اند (برای تفاضل خانه‌به‌خانه) |  |
| PASS | حداقل دو Resolution (1 m و 0.5 m) |  |
| PASS | DTM های نفر ۴ (QGIS، Windows) بایت‌به‌بایت = DTM های اولیه‌ی نفر ۳ (Linux، اجرای از فایل Crop‌شده) | هر ۴ فایل برابر |
| PASS | رستر تفاضل نفر ۴ (1m) = B − A محاسبه‌شده، روی همان شبکه | بیشینه‌ی اختلاف 0.00e+00 m |
| PASS | رستر تفاضل نفر ۴ (50cm) = B − A محاسبه‌شده، روی همان شبکه | بیشینه‌ی اختلاف 0.00e+00 m |

## 5 ثبت و بازتولید

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | هش همه‌ی ۸ خروجی با فهرست مرجع hashes_from_raw.txt برابر (خروجی اجرای Windows نفر ۱، تأییدشده روی Linux) | LAZ ها و DTM ها |
| PASS | لاگ اجرا با Runtime، نسخه‌ی PDAL، هش ورودی و دستور | 14 لاگ |
| PASS | جدول Runtime | 20 ردیف |
| PASS | Runtime روی سیستم Windows گروه | 8 ردیف |
| PASS | Processing Provenance با ورودی‌های مشخص | 17 ورودی: M2-001, M2-002, M3-001, M3-002 … |
| PASS | نسخه‌ی PDAL و QGIS ثبت شده | docs/VERSIONS.md |
| PASS | نسخه‌ی GDAL و Python ثبت شده |  |
| PASS | تصمیم‌ها و دلیل پارامترها ثبت شده | 28 ردیف |
| PASS | README: نام اعضا و نقش هر نفر | هر ۵ نام |
| PASS | README: روش اجرا (دستور)، ساختار پوشه‌ها، نسخه‌ها |  |
| PASS | دستور اجرای واحد (run_all.py) و فهرست هش‌ها |  |
| PASS | Input File، Data Source، Output Names در مستندات |  |
| PENDING | بازتولید از فایل خام روی Windows با محیط تازه | منتظر نفر ۱ |
| PENDING | لینک Cloud برای Raw و Processed Data | در Raw_Data_Link.txt هنوز pending است |

## 6 شکل‌ها

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | Flowchart کامل Pipeline | 06_figures/flowchart_pipelines.png |
| PASS | Raw Point Cloud | 06_figures/raw_overview_classification.png |
| PASS | Cropped Point Cloud | 06_figures/cropped_overview_classification.png |
| PASS | Noise Before / After | 06_figures/fig5_noise_before_after.png |
| PASS | Ground Classification | 06_figures/fig5_ground_classification.png |
| PASS | Ground-only Point Cloud | 06_figures/fig5_ground_only.png |
| PASS | DTM Pipeline A و B | 06_figures/fig5_dtm_A_B_1m.png |
| PASS | DTM Resolution Comparison | 06_figures/fig5_resolution_comparison.png |
| PASS | Difference Map | 06_figures/fig_diff_1m.png |

## 7 جای‌نگهدار و ناقص‌ها

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | جای‌نگهدارها (XXX، TODO، TBD، [name]) در مستندات اصلی |  |
| NOTE | مواردی که هنوز «pending» نوشته شده | docs/provenance.md، Raw_Data_Link.txt |

## 8 جدول مقایسه

| وضعیت | مورد | توضیح |
|---|---|---|
| PASS | جدول با ستون‌های دقیق متن استاد | 05_logs/comparison_table_professor_format.csv |

## 9 تحویلی‌های نهایی

| وضعیت | مورد | توضیح |
|---|---|---|
| PENDING | گزارش Word | منتظر قالب گزارش از طرف گروه / ساخته نشده |
| PENDING | گزارش PDF (از همان Word) | منتظر قالب گزارش از طرف گروه / ساخته نشده |
| PENDING | Presentation حداکثر ۱۲ اسلاید | منتظر قالب گزارش از طرف گروه / ساخته نشده |
| NOTE | حداقل ۸ Reference معتبر | ۱۰ منبع در پیش‌نویس گزارش هست (۹ تا از منبع اصلی تأیید شده)؛ باید در قالب جدید منتقل شود |
| NOTE | پاسخ ۱۴ سؤال Discussion | در پیش‌نویس گزارش هست؛ باید در قالب جدید منتقل شود |
