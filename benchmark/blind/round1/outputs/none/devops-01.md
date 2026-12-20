# راهنمای رفع خطای 502 Bad Gateway (سایت‌های مبتنی بر Nginx و PHP-FPM)

## خطای 502 یعنی چه؟

وقتی سایتی را باز می‌کنید، درخواست شما اول به Nginx می‌رسد. Nginx خودش کد PHP را اجرا نمی‌کند؛ درخواست را به PHP-FPM می‌دهد و منتظر جواب می‌ماند. اگر PHP-FPM در دسترس نباشد، از کار افتاده باشد یا جواب نامعتبر بدهد، Nginx خطای **502 Bad Gateway** نشان می‌دهد. یعنی «دروازه» (Nginx) سالم است، اما سرویسی که پشت آن قرار دارد جواب درستی نداده است.

---

## بخش اول: برای کاربر عادی سایت

اگر هنگام باز کردن سایتی با این خطا روبه‌رو شدید، به احتمال زیاد مشکل از سمت سایت است، نه از دستگاه شما. با این حال، این چند کار را امتحان کنید:

1. **چند ثانیه صبر کنید و صفحه را دوباره بارگذاری کنید** (کلید F5 یا Ctrl+R). خیلی وقت‌ها خطای 502 موقتی است و بعد از یکی دو دقیقه برطرف می‌شود.
2. **سایت را در مرورگر یا دستگاه دیگری باز کنید.** اگر آنجا هم خطا دیدید، مشکل قطعاً از سمت سایت است.
3. **کش و کوکی‌های مرورگر را پاک کنید** یا سایت را در حالت ناشناس (Incognito) باز کنید.
4. **اگر از VPN یا پراکسی استفاده می‌کنید، یک بار بدون آن امتحان کنید.**
5. **اگر مشکل ادامه داشت، به پشتیبانی سایت خبر دهید** و ساعت دقیق خطا و آدرس صفحه را بگویید؛ این اطلاعات به مدیر سایت برای پیدا کردن مشکل خیلی کمک می‌کند.

> اگر صاحب سایت هستید ولی به سرور دسترسی ندارید (مثلاً هاست اشتراکی دارید)، همین اطلاعات را برای پشتیبانی هاستینگ بفرستید.

---

## بخش دوم: برای مدیر سرور

### قدم ۱: لاگ‌ها را ببینید

اولین و مهم‌ترین قدم، خواندن لاگ خطای Nginx است:

```bash
sudo tail -n 50 /var/log/nginx/error.log
```

پیام خطا معمولاً مستقیماً علت را نشان می‌دهد. رایج‌ترین‌ها:

| پیام در لاگ | معنی احتمالی |
|---|---|
| `connect() to unix:/run/php/php8.x-fpm.sock failed (2: No such file or directory)` | PHP-FPM اجرا نمی‌شود یا مسیر سوکت اشتباه است |
| `connect() ... failed (13: Permission denied)` | Nginx اجازهٔ دسترسی به فایل سوکت را ندارد |
| `connect() ... failed (111: Connection refused)` | PHP-FPM روی پورت یا سوکت مورد نظر گوش نمی‌دهد |
| `connect() ... failed (11: Resource temporarily unavailable)` | صف اتصال‌های PHP-FPM پر شده است |
| `upstream prematurely closed connection` | پردازهٔ PHP وسط کار بسته شده (کرش، کمبود حافظه یا timeout) |
| `upstream sent too big header` | هدر پاسخ PHP از بافر Nginx بزرگ‌تر است |

لاگ PHP-FPM را هم بررسی کنید (مسیر بسته به توزیع و نسخه فرق دارد):

```bash
sudo tail -n 50 /var/log/php8.x-fpm.log
sudo journalctl -u php8.x-fpm --since "30 min ago"
```

> در همهٔ دستورها، `8.x` را با نسخهٔ PHP نصب‌شده روی سرور خود جایگزین کنید.

### قدم ۲: وضعیت PHP-FPM را بررسی کنید

```bash
sudo systemctl status php8.x-fpm
```

اگر سرویس متوقف شده، آن را راه‌اندازی کنید و دوباره لاگ را ببینید تا بفهمید چرا متوقف شده بود:

```bash
sudo systemctl restart php8.x-fpm
```

قبل از راه‌اندازی مجدد، درستی پیکربندی را بسنجید:

```bash
sudo php-fpm8.x -t
```

### قدم ۳: تطابق آدرس سوکت یا پورت را چک کنید

آدرسی که Nginx به آن وصل می‌شود باید دقیقاً همان آدرسی باشد که PHP-FPM روی آن گوش می‌دهد.

در پیکربندی Nginx (مثلاً `/etc/nginx/sites-available/example.conf`):

```nginx
location ~ \.php$ {
    include fastcgi_params;
    fastcgi_pass unix:/run/php/php8.x-fpm.sock;
    fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
}
```

در پیکربندی pool مربوط به PHP-FPM (معمولاً `/etc/php/8.x/fpm/pool.d/www.conf`):

```ini
listen = /run/php/php8.x-fpm.sock
```

یک اشتباه رایج: بعد از ارتقای نسخهٔ PHP، مسیر سوکت عوض می‌شود ولی پیکربندی Nginx هنوز به سوکت نسخهٔ قبلی اشاره می‌کند.

### قدم ۴: سطح دسترسی سوکت را درست کنید

اگر در لاگ `Permission denied` دیدید، مالکیت سوکت را با کاربر Nginx هماهنگ کنید. در فایل pool:

```ini
listen.owner = www-data
listen.group = www-data
listen.mode = 0660
```

کاربر Nginx را با دستور زیر پیدا کنید (در دبیان و اوبونتو معمولاً `www-data` و در CentOS و RHEL معمولاً `nginx` است):

```bash
grep -E '^\s*user' /etc/nginx/nginx.conf
```

### قدم ۵: ظرفیت PHP-FPM را بسنجید

اگر خطا فقط در ساعات شلوغ رخ می‌دهد، احتمالاً پردازه‌های PHP-FPM کم است. در لاگ PHP-FPM دنبال این پیام بگردید:

```
WARNING: [pool www] server reached pm.max_children setting (5), consider raising it
```

در این صورت، `pm.max_children` را در فایل pool افزایش دهید. عدد مناسب را بر اساس حافظهٔ سرور حساب کنید:

```
pm.max_children ≈ حافظهٔ آزاد برای PHP ÷ میانگین حافظهٔ هر پردازهٔ PHP-FPM
```

میانگین مصرف حافظهٔ هر پردازه را این‌طور ببینید:

```bash
ps -ylC php-fpm8.x --sort:rss
```

اگر این عدد را بی‌حساب بالا ببرید، سرور دچار کمبود حافظه می‌شود و OOM Killer پردازه‌ها را می‌کشد؛ که خودش دوباره به 502 می‌رسد. برای بررسی این حالت:

```bash
sudo dmesg -T | grep -i -E "killed process|out of memory"
```

### قدم ۶: timeoutها را بررسی کنید

اگر اسکریپت‌های طولانی (گزارش‌گیری، ایمپورت، پردازش تصویر) خطا می‌دهند، ممکن است PHP زودتر از موعد قطع شود. این مقادیر باید با هم هماهنگ باشند:

- در PHP: `max_execution_time` در `php.ini`
- در pool مربوط به PHP-FPM: `request_terminate_timeout`
- در Nginx: `fastcgi_read_timeout`

```nginx
fastcgi_read_timeout 120s;
```

توجه کنید که بالا بردن timeout فقط علامت را پنهان می‌کند؛ کارهای واقعاً طولانی را بهتر است به صف پس‌زمینه (مثل cron یا یک سیستم صف) منتقل کنید.

> نکته: اگر Nginx به‌جای 502 خطای **504 Gateway Timeout** نشان می‌دهد، مشکل به‌طور مشخص طولانی شدن پاسخ است، نه از دسترس خارج شدن PHP-FPM.

### قدم ۷: اندازهٔ بافرها را تنظیم کنید

برای خطای `upstream sent too big header` (که معمولاً با کوکی‌ها یا هدرهای بزرگ پیش می‌آید):

```nginx
fastcgi_buffers 16 16k;
fastcgi_buffer_size 32k;
```

### قدم ۸: پیکربندی را اعمال و نتیجه را آزمایش کنید

```bash
sudo nginx -t && sudo systemctl reload nginx
sudo systemctl restart php8.x-fpm
curl -I https://example.com
```

### چک‌لیست سریع

- [ ] لاگ خطای Nginx را خواندم و پیام دقیق را پیدا کردم.
- [ ] سرویس PHP-FPM در حال اجراست.
- [ ] مسیر سوکت یا پورت در Nginx و PHP-FPM یکی است.
- [ ] Nginx به فایل سوکت دسترسی دارد.
- [ ] `pm.max_children` با حافظهٔ سرور متناسب است و پیام هشدار آن در لاگ نیست.
- [ ] نشانه‌ای از کمبود حافظه و OOM Killer در `dmesg` نیست.
- [ ] timeoutهای PHP، PHP-FPM و Nginx با هم هماهنگ‌اند.

### پیشگیری

- وضعیت PHP-FPM را با `pm.status_path` فعال و پایش کنید تا پیش از پر شدن ظرفیت باخبر شوید.
- برای خطاهای 5xx در لاگ Nginx هشدار خودکار تنظیم کنید.
- بعد از هر ارتقای PHP، مسیر سوکت را در پیکربندی Nginx دوباره بررسی کنید.
