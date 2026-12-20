# دهخدا

**نگارش فارسی برای هوش مصنوعی.** مستندات کامل این پروژه انگلیسی است: [README.md](README.md). این صفحه فقط راه شروع را می‌گوید.

## نصب

- **Claude:** فایل `persian-writer-dehkhoda.skill` را از [آخرین انتشار](https://github.com/alirezashiravand/dehkhoda-persian-writer-llm/releases/latest) بگیرید و در «Customize ← Skills» بارگذاری کنید.
- **Claude Code:** `git clone https://github.com/alirezashiravand/dehkhoda-persian-writer-llm ~/.claude/skills/persian-writer-dehkhoda`
- **ChatGPT:** همان فایل را در «Plugins ← Skills ← Add ← Upload from your computer» بارگذاری کنید. اگر Skills ندارید، `universal/dehkhoda-full.md` را در یک Project یا GPT بارگذاری کنید.
- **Gemini:** یک skill بسازید و `universal/dehkhoda-full.md` را به آن بدهید.

جزئیات هر کدام و دستور کوتاهی که باید کنار فایل بگذارید در [README.md](README.md#install) است.

## استفاده

بعد از نصب، هر وقت متن فارسی بخواهید اسکیل فعال می‌شود. برای کار تخصصی:

| فرمان | خروجی |
|---|---|
| `/deck_generator` | دک (اسلاید HTML) |
| `/html_report_generator` | گزارش HTML |
| `/doc_writer` | گزارش Word و سند کاری |
| `/article_generator` | مقاله |

## بررسی یک متن

```bash
python3 tools/fix.py draft.md --write     # اصلاح خودکار و امن
python3 tools/style_check.py draft.md     # فعل، کلیشه، علائم
python3 tools/term_check.py draft.md      # یکدستی اصطلاح‌ها
python3 tools/spell_check.py draft.md     # غلط تایپی
```

قواعد زبان در `core/` و `domains/` به فارسی نوشته شده‌اند.
