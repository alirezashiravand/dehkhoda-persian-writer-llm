# کلیدواژه‌های async/await در جاوااسکریپت چه مشکلی را حل می‌کنند؟

بیشتر کارهای واقعی یک برنامهٔ وب منتظر چیزی‌اند: پاسخ سرور، خواندن فایل، کوئری پایگاه داده. جاوااسکریپت در هر لحظه فقط یک کار را اجرا می‌کند؛ اگر برای هر درخواست شبکه همان‌جا بایستد و صبر کند، صفحه یخ می‌زند و کاربر نمی‌تواند حتی روی دکمه‌ای کلیک کند.

راه حل جاوااسکریپت این است که کار زمان‌بر را شروع کند و بی‌آنکه منتظر بماند، سراغ کار بعدی برود. نتیجه بعداً می‌رسد. پیش‌تر این «بعداً» را با کال‌بک (callback) و بعد با پرامیس (Promise) و زنجیرهٔ `.then()` مدیریت می‌کردیم. هر دو کار می‌کنند، اما وقتی چند کار ناهمگام پشت‌سرهم می‌آیند، کد پر از تورفتگی و تابع‌های تودرتو می‌شود و دنبال کردن ترتیب اجرا سخت.

ساختار `async/await` همین پرامیس‌ها را با ظاهری شبیه کد معمولی و خط‌به‌خط می‌نویسد. یعنی کد ناهمگام را مثل کد همگام می‌خوانید، بی‌آنکه برنامه واقعاً متوقف شود.

## مثال

فرض کنید می‌خواهیم اطلاعات یک کاربر و بعد سفارش‌هایش را از سرور بگیریم:

```javascript
// نسخهٔ قدیمی با then: هر مرحله یک لایه پایین‌تر
function showOrders(userId) {
  fetch(`/api/users/${userId}`)
    .then((res) => res.json())
    .then((user) => fetch(`/api/orders?user=${user.id}`))
    .then((res) => res.json())
    .then((orders) => console.log(orders))
    .catch((err) => console.error("خطا:", err));
}

// همان کار با async/await
async function showOrders(userId) {
  try {
    const userRes = await fetch(`/api/users/${userId}`);
    const user = await userRes.json();

    const ordersRes = await fetch(`/api/orders?user=${user.id}`);
    const orders = await ordersRes.json();

    console.log(orders);
  } catch (err) {
    // خطای هر کدام از awaitها به اینجا می‌رسد
    console.error("خطا:", err);
  }
}
```

دو قاعده را به خاطر بسپارید:

- کلیدواژهٔ `await` فقط داخل تابعی کار می‌کند که با `async` تعریف شده باشد (یا در سطح بالای ماژول‌های ES).
- تابع `async` همیشه یک پرامیس برمی‌گرداند، حتی اگر در ظاهر یک عدد یا رشته `return` کند.

برای مدیریت خطا هم همان `try/catch` آشنا کافی است و دیگر لازم نیست `.catch()` را ته زنجیره یادتان بماند.

## خطای رایج: `await` را جا می‌اندازید

این کد بی‌خطا اجرا می‌شود، اما کار نمی‌کند:

```javascript
async function getUserName(userId) {
  const res = fetch(`/api/users/${userId}`); // await جا افتاده
  const user = res.json(); // TypeError: res.json is not a function
  return user.name;
}
```

بدون `await`، متغیر `res` پاسخ سرور نیست؛ یک پرامیس است که هنوز تمام نشده. برای همین `res.json` وجود ندارد و برنامه خطا می‌دهد. نسخهٔ بدترِ همین اشتباه وقتی است که خطایی هم نمی‌بینید و فقط در کنسول `Promise { <pending> }` چاپ می‌شود.

شکل دیگر این خطا در حلقه‌هاست:

```javascript
// این کار نمی‌کند: forEach منتظر تابع async نمی‌ماند
ids.forEach(async (id) => {
  await saveItem(id);
});
console.log("همه ذخیره شد"); // پیش از تمام شدن ذخیره‌ها چاپ می‌شود
```

به‌جایش از `for...of` استفاده کنید تا کارها یکی‌یکی انجام شوند، یا اگر ترتیب مهم نیست، همه را با `Promise.all` هم‌زمان اجرا کنید:

```javascript
for (const id of ids) {
  await saveItem(id);
}

// یا هم‌زمان:
await Promise.all(ids.map((id) => saveItem(id)));
```

هر وقت مقداری عجیب دیدید یا ترتیب اجرا به هم ریخت، اول بگردید ببینید کجا `await` جا افتاده است.
