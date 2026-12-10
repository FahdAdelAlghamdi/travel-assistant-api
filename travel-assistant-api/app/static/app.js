/* Travel Assistant · front-end
   Plain JavaScript, no build step. Talks to GET /web/trip-info. */
(() => {
  "use strict";

  // ------------------------------------------------------------------ i18n
  const I18N = {
    en: {
      brand: "Travel Assistant",
      statusChecking: "Checking…",
      statusOk: "API online",
      statusDown: "API offline",
      apiDocs: "API docs",
      eyebrow: "Weather · Prayer · Currency",
      heroTitle: "Every city,<br><em>at a glance.</em>",
      heroSub:
        "Live weather, today's prayer times and the exchange rate for any city in the world. Four sources, fetched in parallel, delivered in one request.",
      placeholder: "Search a city… e.g. Dubai",
      fromCurrency: "Convert from",
      explore: "Explore",
      popular: "Popular",
      recent: "Recent",
      localTime: "Local time",
      weather: "Weather now",
      feels: "Feels like",
      humidity: "Humidity",
      wind: "Wind",
      day: "Day",
      night: "Night",
      prayer: "Prayer times",
      nextPrayer: "Next prayer",
      startsIn: "starts in",
      currency: "Exchange rate",
      equals: "equals",
      updated: "Rates updated",
      amount: "Amount",
      behind: "Behind the scenes",
      behindIntro:
        "Geocoding runs first because everything else needs its coordinates. Then weather, prayer times and currency run at the same time.",
      total: "Total response",
      sequential: "If sequential",
      saved: "Time saved",
      cacheHitTitle: "Served instantly from cache",
      cacheHitBody: "No external API was called. Results stay fresh for 10 minutes.",
      externalCalls: "External calls",
      cache: "Cache",
      quota: "Requests left / min",
      sources: { geocoding: "Geocoding", weather: "Weather", prayer_times: "Prayer times", currency: "Currency" },
      prayers: { Fajr: "Fajr", Sunrise: "Sunrise", Dhuhr: "Dhuhr", Asr: "Asr", Maghrib: "Maghrib", Isha: "Isha" },
      unavailable: "Temporarily unavailable",
      unavailableBody: "This source did not answer in time. The rest of the page is unaffected.",
      loading: "Locating the city, then fetching <b>3 sources in parallel</b>…",
      tryAgain: "Try another city",
      errors: {
        city_not_found: ["We couldn't find that city", "Check the spelling, or try its English name."],
        rate_limit_exceeded: ["Slow down a little", "Too many searches in a minute. Try again in {s} seconds."],
        upstream_unavailable: ["Location service is down", "The geocoding service isn't responding. Please try again shortly."],
        validation_error: ["That doesn't look like a city", "Type at least two letters."],
        unsupported_currency: ["Unsupported currency", "Pick another base currency."],
        network: ["Can't reach the server", "Check your connection and try again."],
      },
      footerTag: "FastAPI · 4 APIs · one request",
      sources_: "Data: ",
    },
    ar: {
      brand: "مساعد المسافر",
      statusChecking: "جارٍ الفحص…",
      statusOk: "الخادم متصل",
      statusDown: "الخادم غير متصل",
      apiDocs: "توثيق الـ API",
      eyebrow: "الطقس · الصلاة · العملة",
      heroTitle: "كل مدينة،<br><em>في لمحة واحدة.</em>",
      heroSub:
        "الطقس الآن، وأوقات صلاة اليوم، وسعر الصرف لأي مدينة في العالم. أربعة مصادر تُجلب بالتوازي، في طلب واحد.",
      placeholder: "ابحث عن مدينة… مثل: دبي",
      fromCurrency: "التحويل من",
      explore: "استكشف",
      popular: "الأكثر بحثًا",
      recent: "بحثت مؤخرًا",
      localTime: "الوقت المحلي",
      weather: "الطقس الآن",
      feels: "الإحساس",
      humidity: "الرطوبة",
      wind: "الرياح",
      day: "نهار",
      night: "ليل",
      prayer: "أوقات الصلاة",
      nextPrayer: "الصلاة القادمة",
      startsIn: "بعد",
      currency: "سعر الصرف",
      equals: "يساوي",
      updated: "آخر تحديث للأسعار",
      amount: "المبلغ",
      behind: "خلف الكواليس",
      behindIntro:
        "تحديد الموقع يجري أولًا لأن الباقي يحتاج إحداثياته، ثم يُجلب الطقس والصلاة والعملة في نفس اللحظة.",
      total: "زمن الاستجابة",
      sequential: "لو كانت متسلسلة",
      saved: "الوقت الموفَّر",
      cacheHitTitle: "جاء الرد فورًا من الذاكرة المؤقتة",
      cacheHitBody: "لم نتصل بأي API خارجي. النتائج تبقى محدّثة لمدة 10 دقائق.",
      externalCalls: "اتصالات خارجية",
      cache: "الكاش",
      quota: "الطلبات المتبقية / دقيقة",
      sources: { geocoding: "تحديد الموقع", weather: "الطقس", prayer_times: "الصلاة", currency: "العملة" },
      prayers: { Fajr: "الفجر", Sunrise: "الشروق", Dhuhr: "الظهر", Asr: "العصر", Maghrib: "المغرب", Isha: "العشاء" },
      unavailable: "غير متاح مؤقتًا",
      unavailableBody: "هذا المصدر لم يرد في الوقت المحدد، وبقية الصفحة لم تتأثر.",
      loading: "نحدد موقع المدينة، ثم نجلب <b>3 مصادر بالتوازي</b>…",
      tryAgain: "جرّب مدينة أخرى",
      errors: {
        city_not_found: ["لم نجد هذه المدينة", "تأكد من الإملاء، أو جرّب اسمها بالإنجليزية."],
        rate_limit_exceeded: ["مهلًا قليلًا", "بحثت كثيرًا خلال دقيقة. حاول مرة أخرى بعد {s} ثانية."],
        upstream_unavailable: ["خدمة تحديد المواقع متوقفة", "خدمة الإحداثيات لا تستجيب حاليًا. حاول بعد قليل."],
        validation_error: ["هذا لا يبدو اسم مدينة", "اكتب حرفين على الأقل."],
        unsupported_currency: ["عملة غير مدعومة", "اختر عملة أساس أخرى."],
        network: ["تعذّر الاتصال بالخادم", "تحقق من اتصالك وحاول مرة أخرى."],
      },
      footerTag: "FastAPI · أربعة APIs · طلب واحد",
      sources_: "مصادر البيانات: ",
    },
  };

  const CONDITIONS_AR = {
    0: "سماء صافية", 1: "صافٍ غالبًا", 2: "غائم جزئيًا", 3: "غائم",
    45: "ضباب", 48: "ضباب متجمّد",
    51: "رذاذ خفيف", 53: "رذاذ معتدل", 55: "رذاذ كثيف", 56: "رذاذ متجمّد خفيف", 57: "رذاذ متجمّد كثيف",
    61: "مطر خفيف", 63: "مطر معتدل", 65: "مطر غزير", 66: "مطر متجمّد خفيف", 67: "مطر متجمّد غزير",
    71: "ثلج خفيف", 73: "ثلج معتدل", 75: "ثلج كثيف", 77: "حبيبات ثلجية",
    80: "زخات مطر خفيفة", 81: "زخات مطر معتدلة", 82: "زخات مطر عنيفة",
    85: "زخات ثلج خفيفة", 86: "زخات ثلج كثيفة",
    95: "عاصفة رعدية", 96: "عاصفة رعدية مع برد", 99: "عاصفة رعدية مع برد كثيف",
  };

  const POPULAR = [
    { q: "Dubai", ar: "دبي" },
    { q: "Istanbul", ar: "إسطنبول" },
    { q: "London", ar: "لندن" },
    { q: "Cairo", ar: "القاهرة" },
    { q: "Tokyo", ar: "طوكيو" },
    { q: "Paris", ar: "باريس" },
    { q: "Kuala Lumpur", ar: "كوالالمبور" },
    { q: "Mecca", ar: "مكة" },
  ];
  const BASES = ["SAR", "USD", "EUR", "GBP", "AED", "KWD", "QAR", "BHD", "OMR", "EGP", "JOD", "TRY", "JPY", "CNY", "INR", "MYR"];
  const PRAYER_ORDER = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"];
  const SOURCE_ORDER = ["geocoding", "weather", "prayer_times", "currency"];
  const SOURCE_COLORS = { geocoding: "#a9b6d6", weather: "#7fd3e6", prayer_times: "#f0d49c", currency: "#86dcb8" };

  // ------------------------------------------------------------------ state
  const state = {
    lang: localStorage.getItem("ta.lang") || "ar",
    base: localStorage.getItem("ta.base") || "SAR",
    query: null,
    data: null,
    headers: null,
    amount: 100,
    swapped: false,
    ticker: null,
    requestSeq: 0,
  };

  const $ = (sel, root = document) => root.querySelector(sel);
  const t = (key) => key.split(".").reduce((o, k) => (o ? o[k] : undefined), I18N[state.lang]) ?? key;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const numLocale = () => (state.lang === "ar" ? "ar-SA-u-nu-latn" : "en-US");
  const fmt = (n, opts = {}) => new Intl.NumberFormat(numLocale(), opts).format(n);

  // ------------------------------------------------------------------ i18n apply
  function applyLanguage() {
    const html = document.documentElement;
    html.lang = state.lang;
    html.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.title = state.lang === "ar" ? "مساعد المسافر · Travel Assistant" : "Travel Assistant · مساعد المسافر";
    document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
    document.querySelectorAll("[data-i18n-html]").forEach((el) => (el.innerHTML = t(el.dataset.i18nHtml)));
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => (el.placeholder = t(el.dataset.i18nPlaceholder)));
    renderBaseOptions();
    renderChips();
    renderRecent();
    checkHealth();
  }

  function currencyName(code) {
    try {
      return new Intl.DisplayNames([state.lang], { type: "currency" }).of(code);
    } catch {
      return code;
    }
  }

  function renderBaseOptions() {
    const sel = $("#baseSelect");
    sel.innerHTML = BASES.map((c) => `<option value="${c}" title="${esc(currencyName(c))}">${c}</option>`).join("");
    sel.value = BASES.includes(state.base) ? state.base : "SAR";
  }

  function renderChips() {
    $("#popularChips").innerHTML = POPULAR.map(
      (c) => `<button class="chip" type="button" data-q="${esc(c.q)}">${esc(state.lang === "ar" ? c.ar : c.q)}</button>`
    ).join("");
  }

  function getRecent() {
    try {
      return JSON.parse(localStorage.getItem("ta.recent") || "[]");
    } catch {
      return [];
    }
  }

  function saveRecent(q, label) {
    const list = getRecent().filter((r) => r.q.toLowerCase() !== q.toLowerCase());
    list.unshift({ q, label, lang: state.lang });
    localStorage.setItem("ta.recent", JSON.stringify(list.slice(0, 5)));
    renderRecent();
  }

  function renderRecent() {
    const list = getRecent();
    $("#recentRow").hidden = list.length === 0;
    $("#recentChips").innerHTML = list
      .map((r) => `<button class="chip recent" type="button" data-q="${esc(r.q)}">${esc(r.lang === state.lang && r.label ? r.label : r.q)}</button>`)
      .join("");
  }

  async function checkHealth() {
    const el = $("#status");
    try {
      const r = await fetch("/health", { cache: "no-store" });
      const ok = r.ok;
      el.className = "status " + (ok ? "ok" : "down");
      el.lastElementChild.textContent = t(ok ? "statusOk" : "statusDown");
    } catch {
      el.className = "status down";
      el.lastElementChild.textContent = t("statusDown");
    }
  }

  // ------------------------------------------------------------------ search
  async function search(query) {
    query = (query || "").trim();
    if (query.length < 2) {
      showError("validation_error");
      return;
    }
    state.query = query;
    $("#cityInput").value = query;
    const seq = ++state.requestSeq;

    setState("loading");
    renderSkeleton();
    const btn = $(".search-btn");
    btn.disabled = true;

    const params = new URLSearchParams({ city: query, base: state.base, lang: state.lang });
    const url = new URL(location.href);
    url.searchParams.set("city", query);
    url.searchParams.set("base", state.base);
    history.replaceState(null, "", url);

    try {
      const res = await fetch(`/web/trip-info?${params}`);
      const body = await res.json().catch(() => ({}));
      if (seq !== state.requestSeq) return; // a newer search started meanwhile
      if (!res.ok) {
        showError(body?.error?.code || "network", res.headers.get("Retry-After"));
        return;
      }
      state.data = body;
      state.headers = {
        cache: res.headers.get("X-Cache"),
        remaining: res.headers.get("X-RateLimit-Remaining"),
        limit: res.headers.get("X-RateLimit-Limit"),
      };
      saveRecent(query, body.city);
      $("#cityInput").value = body.city;
      renderResults();
    } catch {
      if (seq === state.requestSeq) showError("network");
    } finally {
      if (seq === state.requestSeq) btn.disabled = false;
    }
  }

  function setState(s) {
    document.body.dataset.state = s;
  }

  function stopTicker() {
    if (state.ticker) clearInterval(state.ticker);
    state.ticker = null;
  }

  function renderSkeleton() {
    stopTicker();
    const card = (cls) => `
      <div class="card ${cls}">
        <div class="sk sk-line" style="width:30%"></div>
        <div class="sk sk-big"></div>
        <div class="sk sk-line" style="width:80%"></div>
        <div class="sk sk-line" style="width:60%"></div>
      </div>`;
    $("#results").innerHTML = `
      <div class="skeleton">
        <div class="city-head">
          <div><div class="sk meta-sk"></div><div class="sk city-name-sk"></div></div>
        </div>
        <div class="grid">${card("card-weather")}${card("card-prayer")}${card("card-currency")}${card("card-behind")}</div>
        <p class="loading-note">${t("loading")}</p>
      </div>`;
  }

  function showError(code, retryAfter) {
    stopTicker();
    setState("error");
    const [title, body] = t("errors")[code] || t("errors").network;
    $("#results").innerHTML = `
      <div class="card error-card">
        <svg class="glyph" viewBox="0 0 64 64" aria-hidden="true">
          <circle cx="32" cy="32" r="26"/><circle cx="32" cy="32" r="17" stroke-dasharray="2 4"/>
          <path d="M32 12 L35 32 L32 52 L29 32 Z"/>
        </svg>
        <h2>${esc(title)}</h2>
        <p>${esc(body.replace("{s}", retryAfter || "60"))}</p>
        <button class="ghost-btn" type="button" id="retryBtn">${esc(t("tryAgain"))}</button>
      </div>`;
    $("#retryBtn").addEventListener("click", () => {
      const input = $("#cityInput");
      input.select();
      input.focus();
    });
  }

  // ------------------------------------------------------------------ results
  function renderResults() {
    const d = state.data;
    stopTicker();
    setState("results");
    document.body.dataset.mood = d.weather ? moodFor(d.weather) : "default";

    $("#results").innerHTML = `
      ${cityHead(d)}
      <div class="grid">
        ${weatherCard(d)}
        ${prayerCard(d)}
        ${currencyCard(d)}
        ${behindCard(d)}
      </div>`;

    bindCurrency();
    animateNumbers();
    requestAnimationFrame(() => {
      document.querySelectorAll(".meter i[data-w]").forEach((el) => (el.style.width = el.dataset.w + "%"));
      document.querySelectorAll(".wf-bar[data-l]").forEach((el) => {
        el.style.left = el.dataset.l + "%";
        el.style.width = el.dataset.w + "%";
      });
    });
    tick();
    state.ticker = setInterval(tick, 1000);
    if (window.scrollY > 200) window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function cityHead(d) {
    const cc = (d.country_code || "").toLowerCase();
    const flag = cc ? `<img class="flag" src="https://flagcdn.com/${esc(cc)}.svg" alt="" onerror="this.remove()">` : "";
    const lat = d.coordinates.lat, lon = d.coordinates.lon;
    const coords = `${Math.abs(lat).toFixed(2)}° ${lat >= 0 ? "N" : "S"} · ${Math.abs(lon).toFixed(2)}° ${lon >= 0 ? "E" : "W"}`;
    const hijri = d.prayer_times ? (state.lang === "ar" && d.prayer_times.hijri_date_ar) || d.prayer_times.hijri_date : "";
    return `
      <div class="city-head">
        <div>
          <div class="city-meta">${flag}<span>${esc(d.country || "")}</span><span class="sep"></span><span class="num" dir="ltr">${esc(d.timezone)}</span></div>
          <h2 class="city-name">${esc(d.city)}</h2>
          <div class="coords num" dir="ltr">${coords}</div>
        </div>
        <div class="clock">
          <div class="clock-label">${esc(t("localTime"))}</div>
          <div class="clock-time num" dir="ltr" id="clockTime">--:--</div>
          <div class="clock-date" id="clockDate"></div>
          ${hijri ? `<div class="clock-hijri">${esc(hijri)}</div>` : ""}
        </div>
      </div>`;
  }

  function unavailableBlock(d, source) {
    const u = (d.unavailable || []).find((x) => x.source === source);
    return `
      <div class="na">
        <strong>${esc(t("unavailable"))}</strong>
        <span>${esc(t("unavailableBody"))}</span>
        ${u ? `<code>${esc(u.reason)}</code>` : ""}
      </div>`;
  }

  const icon = {
    weather: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>`,
    prayer: `<svg viewBox="0 0 24 24"><path d="M12 3c-3 3-5 5.5-5 8.5V20h10v-8.5C17 8.5 15 6 12 3Z"/><path d="M4 20h16M10 20v-4a2 2 0 0 1 4 0v4"/></svg>`,
    currency: `<svg viewBox="0 0 24 24"><circle cx="9" cy="9" r="6"/><path d="M15.5 9.2A6 6 0 1 1 9.2 15.5"/></svg>`,
    behind: `<svg viewBox="0 0 24 24"><path d="M4 6h10M4 12h16M4 18h7"/><circle cx="17" cy="6" r="2"/><circle cx="14" cy="18" r="2"/></svg>`,
  };

  // ---- weather
  function weatherCard(d) {
    const w = d.weather;
    let body;
    if (!w) {
      body = unavailableBlock(d, "weather");
    } else {
      const cond = state.lang === "ar" ? CONDITIONS_AR[w.code] || w.condition : w.condition;
      const hum = w.humidity_pct ?? 0;
      body = `
        <div class="weather-main">
          <div>
            <div class="temp num" dir="ltr"><span data-count="${w.temp_c}" data-dec="0">0</span><sup>°C</sup></div>
            <div class="condition">${esc(cond)}</div>
          </div>
          ${weatherIcon(w)}
        </div>
        <div class="stats3">
          <div class="stat"><div class="stat-label">${esc(t("feels"))}</div>
            <div class="stat-value num" dir="ltr">${w.feels_like_c != null ? Math.round(w.feels_like_c) + "°" : "—"}</div>
            <div class="meter"><i data-w="${clamp(((w.feels_like_c ?? 0) + 10) / 55 * 100)}"></i></div></div>
          <div class="stat"><div class="stat-label">${esc(t("humidity"))}</div>
            <div class="stat-value num" dir="ltr">${Math.round(hum)}<small>%</small></div>
            <div class="meter"><i data-w="${clamp(hum)}"></i></div></div>
          <div class="stat"><div class="stat-label">${esc(t("wind"))}</div>
            <div class="stat-value num" dir="ltr">${Math.round(w.wind_kmh)}<small>km/h</small></div>
            <div class="meter"><i data-w="${clamp(w.wind_kmh / 60 * 100)}"></i></div></div>
        </div>`;
    }
    const dayPill = w && w.is_day != null ? `<span class="pill">${esc(t(w.is_day ? "day" : "night"))}</span>` : "";
    return `
      <article class="card card-weather">
        <div class="card-head"><h3 class="card-title">${icon.weather}${esc(t("weather"))}</h3>${dayPill}</div>
        ${body}
      </article>`;
  }

  function weatherKind(code) {
    if (code === 0 || code === 1) return "clear";
    if (code === 2) return "partly";
    if (code === 45 || code === 48) return "fog";
    if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82)) return "rain";
    if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow";
    if (code >= 95) return "storm";
    return "cloudy";
  }

  function moodFor(w) {
    const kind = weatherKind(w.code);
    if (kind === "clear" || kind === "partly") return w.is_day === false ? "night-clear" : "day-clear";
    return kind;
  }

  function weatherIcon(w) {
    const kind = weatherKind(w.code);
    const night = w.is_day === false;
    const defs = `
      <defs>
        <radialGradient id="gSun" cx="40%" cy="38%" r="70%"><stop offset="0" stop-color="#fff3cf"/><stop offset=".55" stop-color="#f3c76d"/><stop offset="1" stop-color="#d9932f"/></radialGradient>
        <linearGradient id="gCloud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f6fb"/><stop offset="1" stop-color="#aeb7c9"/></linearGradient>
        <linearGradient id="gDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8d96ad"/><stop offset="1" stop-color="#4b536a"/></linearGradient>
        <linearGradient id="gMoon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fdf6e3"/><stop offset="1" stop-color="#c9c3e6"/></linearGradient>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
      </defs>`;
    const sun = (cx, cy, r) => `
      <g class="wx-sun-rays" style="transform-origin:${cx}px ${cy}px">
        ${Array.from({ length: 12 }, (_, i) => {
          const a = (i * Math.PI) / 6;
          return `<line x1="${cx + Math.cos(a) * (r + 7)}" y1="${cy + Math.sin(a) * (r + 7)}" x2="${cx + Math.cos(a) * (r + 15)}" y2="${cy + Math.sin(a) * (r + 15)}" stroke="#f3c76d" stroke-width="3" stroke-linecap="round" opacity=".85"/>`;
        }).join("")}
      </g>
      <circle cx="${cx}" cy="${cy}" r="${r + 4}" fill="#f3c76d" opacity=".35" filter="url(#glow)"/>
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#gSun)"/>`;
    const moon = (cx, cy, r) => `
      <mask id="mMoon"><rect width="128" height="128" fill="#fff"/><circle cx="${cx + r * 0.55}" cy="${cy - r * 0.35}" r="${r * 0.9}" fill="#000"/></mask>
      <circle cx="${cx}" cy="${cy}" r="${r + 4}" fill="#c9c3e6" opacity=".25" filter="url(#glow)"/>
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#gMoon)" mask="url(#mMoon)"/>`;
    const stars = `
      <circle class="wx-star" cx="98" cy="30" r="2" fill="#fff"/>
      <circle class="wx-star" cx="108" cy="56" r="1.4" fill="#fff" style="animation-delay:-1s"/>
      <circle class="wx-star" cx="82" cy="18" r="1.2" fill="#fff" style="animation-delay:-2s"/>`;
    const cloud = (x, y, s, fill, cls = "") => `
      <g class="wx-cloud ${cls}" transform="translate(${x} ${y}) scale(${s})">
        <circle cx="30" cy="34" r="16" fill="${fill}"/>
        <circle cx="52" cy="26" r="22" fill="${fill}"/>
        <circle cx="74" cy="38" r="14" fill="${fill}"/>
        <rect x="16" y="34" width="72" height="22" rx="11" fill="${fill}"/>
      </g>`;
    const drops = (color, cls = "wx-drop") =>
      [34, 52, 70, 88]
        .map((x, i) => `<line class="${cls}" x1="${x}" y1="96" x2="${x - 4}" y2="106" stroke="${color}" stroke-width="3" stroke-linecap="round" style="animation-delay:${i * -0.3}s"/>`)
        .join("");
    const flakes = [34, 54, 74, 94].map((x, i) => `<circle class="wx-flake" cx="${x}" cy="100" r="3" fill="#fff" style="animation-delay:${i * -0.7}s"/>`).join("");

    let art = "";
    if (kind === "clear") art = night ? moon(60, 64, 28) + stars : sun(64, 64, 26);
    else if (kind === "partly") art = (night ? moon(48, 44, 20) + stars : sun(46, 46, 20)) + cloud(22, 44, 1, "url(#gCloud)");
    else if (kind === "cloudy") art = cloud(2, 22, 0.85, "url(#gDark)", "back") + cloud(18, 40, 1, "url(#gCloud)");
    else if (kind === "fog")
      art = cloud(14, 18, 1, "url(#gCloud)") + [88, 100, 112].map((y, i) => `<rect class="wx-fog" x="${18 + i * 6}" y="${y}" width="${80 - i * 10}" height="5" rx="2.5" fill="#cfd6e4" opacity=".7" style="animation-delay:${-i}s"/>`).join("");
    else if (kind === "rain") art = cloud(14, 18, 1, "url(#gCloud)") + drops("#7fc6ec");
    else if (kind === "snow") art = cloud(14, 18, 1, "url(#gCloud)") + flakes;
    else art = cloud(14, 16, 1, "url(#gDark)") + `<path class="wx-bolt" d="M66 78 L54 100 H64 L58 120 L80 92 H68 L76 78 Z" fill="#f3c76d"/>` + drops("#7fc6ec");

    return `<svg class="wx-icon" viewBox="0 0 128 128" aria-hidden="true">${defs}${art}</svg>`;
  }

  // ---- prayer
  function prayerCard(d) {
    const p = d.prayer_times;
    let body;
    if (!p) {
      body = unavailableBlock(d, "prayer_times");
    } else {
      body = `
        <div class="next-prayer">
          <div>
            <div class="next-label">${esc(t("nextPrayer"))}</div>
            <div class="next-name" id="nextName">—</div>
          </div>
          <div>
            <div class="countdown-label">${esc(t("startsIn"))}</div>
            <div class="countdown num" dir="ltr" id="countdown">--:--:--</div>
          </div>
        </div>
        <div class="day-track" id="dayTrack"></div>
        <div class="prayers">
          ${PRAYER_ORDER.map(
            (n) => `<div class="prayer ${n === "Sunrise" ? "sunrise" : ""}" data-prayer="${n}">
                <div class="prayer-name">${esc(t("prayers")[n])}</div>
                <div class="prayer-time num" dir="ltr">${esc(p[n])}</div>
              </div>`
          ).join("")}
        </div>
        <div class="method">${esc(p.method)}</div>`;
    }
    return `
      <article class="card card-prayer">
        <div class="card-head"><h3 class="card-title">${icon.prayer}${esc(t("prayer"))}</h3>
          ${p ? `<span class="pill gold num" dir="ltr">${esc(p.date)}</span>` : ""}</div>
        ${body}
      </article>`;
  }

  const toSec = (hhmm) => {
    const [h, m] = hhmm.split(":").map(Number);
    return h * 3600 + m * 60;
  };

  function cityNow(tz) {
    const parts = new Intl.DateTimeFormat("en-GB", {
      timeZone: tz, hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23",
    }).formatToParts(new Date());
    const get = (type) => Number(parts.find((x) => x.type === type)?.value || 0);
    return { h: get("hour"), m: get("minute"), s: get("second") };
  }

  const pad = (n) => String(n).padStart(2, "0");

  function tick() {
    const d = state.data;
    if (!d) return;
    let now;
    try {
      now = cityNow(d.timezone);
    } catch {
      now = cityNow("UTC");
    }
    const clock = $("#clockTime");
    if (clock) clock.innerHTML = `${pad(now.h)}:${pad(now.m)}<span class="sec">${pad(now.s)}</span>`;
    const date = $("#clockDate");
    if (date && !date.textContent) {
      try {
        date.textContent = new Intl.DateTimeFormat(state.lang === "ar" ? "ar-SA-u-ca-gregory-nu-latn" : "en-GB", {
          timeZone: d.timezone, weekday: "long", day: "numeric", month: "long", year: "numeric",
        }).format(new Date());
      } catch {
        /* unknown timezone */
      }
    }
    if (d.prayer_times) updatePrayer(d.prayer_times, now.h * 3600 + now.m * 60 + now.s);
  }

  function updatePrayer(p, nowSec) {
    const prayers = PRAYER_ORDER.filter((n) => n !== "Sunrise");
    let next = prayers.find((n) => toSec(p[n]) > nowSec);
    let target = next ? toSec(p[next]) : toSec(p.Fajr) + 86400;
    if (!next) next = "Fajr";
    const left = target - nowSec;

    const nameEl = $("#nextName");
    if (nameEl) nameEl.innerHTML = `<span>${esc(t("prayers")[next])}</span> <span class="num" dir="ltr" style="color:var(--ink-2);font-size:.55em">${esc(p[next])}</span>`;
    const cd = $("#countdown");
    if (cd) cd.textContent = `${pad(Math.floor(left / 3600))}:${pad(Math.floor((left % 3600) / 60))}:${pad(left % 60)}`;

    document.querySelectorAll(".prayer[data-prayer]").forEach((el) => {
      const n = el.dataset.prayer;
      el.classList.toggle("next", n === next);
      el.classList.toggle("past", toSec(p[n]) <= nowSec && n !== next);
    });

    // day track: from 1h before Fajr to 1h after Isha
    const track = $("#dayTrack");
    if (!track) return;
    const start = toSec(p.Fajr) - 3600;
    const end = toSec(p.Isha) + 3600;
    const pos = (s) => clamp(((s - start) / (end - start)) * 100);
    if (!track.dataset.built) {
      track.dataset.built = "1";
      track.innerHTML =
        `<div class="rail"></div><div class="rail-fill" style="width:0"></div>` +
        PRAYER_ORDER.map(
          (n) => `<div class="mark" data-m="${n}" style="inset-inline-start:${pos(toSec(p[n]))}%"></div>
                  <div class="mark-label" style="inset-inline-start:${pos(toSec(p[n]))}%">${esc(t("prayers")[n])}</div>`
        ).join("") +
        `<div class="now" style="inset-inline-start:${pos(nowSec)}%"></div>`;
    }
    track.querySelector(".rail-fill").style.width = pos(nowSec) + "%";
    track.querySelector(".now").style.insetInlineStart = pos(nowSec) + "%";
    track.querySelectorAll(".mark").forEach((m) => {
      const n = m.dataset.m;
      m.classList.toggle("past", toSec(p[n]) <= nowSec);
      m.classList.toggle("next", n === next);
    });
  }

  // ---- currency
  function rateDecimals(r) {
    if (r >= 100) return 2;
    if (r >= 1) return 4;
    return 6;
  }

  function currencyCard(d) {
    const c = d.currency;
    let body;
    if (!c) {
      body = unavailableBlock(d, "currency");
    } else {
      const dec = rateDecimals(c.rate);
      body = `
        <div class="rate-sub">1 ${esc(c.base)} · ${esc(currencyName(c.base))} ${esc(t("equals"))}</div>
        <div class="rate-line">
          <span class="rate-big num" dir="ltr" data-count="${c.rate}" data-dec="${dec}">0</span>
          <span class="rate-code">${esc(c.code)}</span>
        </div>
        <div class="rate-sub">${esc(currencyName(c.code))}</div>
        <div class="converter" dir="ltr">
          <div class="conv-side">
            <label id="convFromLabel">${esc(c.base)}</label>
            <input id="convIn" lang="en" dir="ltr" type="text" inputmode="decimal" maxlength="15" value="${state.amount}" aria-label="${esc(t("amount"))}">
          </div>
          <button class="swap" type="button" id="swapBtn" aria-label="Swap">
            <svg viewBox="0 0 24 24"><path d="M7 7h12l-3-3M17 17H5l3 3"/></svg>
          </button>
          <div class="conv-side">
            <label id="convToLabel">${esc(c.code)}</label>
            <div class="conv-out" id="convOut">—</div>
          </div>
        </div>
        <div class="quick">${[100, 500, 1000, 5000].map((v) => `<button type="button" data-amt="${v}" class="num">${fmt(v)}</button>`).join("")}</div>
        ${c.updated_at ? `<div class="updated">${esc(t("updated"))}: <span dir="ltr">${esc(c.updated_at.replace(" +0000", " UTC"))}</span></div>` : ""}`;
    }
    return `
      <article class="card card-currency">
        <div class="card-head"><h3 class="card-title">${icon.currency}${esc(t("currency"))}</h3>
          ${c ? `<span class="pill num" dir="ltr">${esc(c.base)} → ${esc(c.code)}</span>` : ""}</div>
        ${body}
      </article>`;
  }

  function bindCurrency() {
    const c = state.data.currency;
    const input = $("#convIn");
    if (!c || !input) return;
    const update = () => {
      // Accept Arabic-Indic digits and the Arabic decimal separator too.
      const raw = input.value.replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).replace(/[٫,]/g, ".");
      const amount = parseFloat(raw);
      state.amount = Number.isFinite(amount) ? amount : 0;
      const from = state.swapped ? c.code : c.base;
      const to = state.swapped ? c.base : c.code;
      const value = state.swapped ? state.amount / c.rate : state.amount * c.rate;
      $("#convFromLabel").textContent = from;
      $("#convToLabel").textContent = to;
      $("#convOut").textContent = new Intl.NumberFormat("en-US", { maximumFractionDigits: value < 1 ? 4 : 2 }).format(value);
    };
    input.addEventListener("input", update);
    $("#swapBtn").addEventListener("click", () => {
      state.swapped = !state.swapped;
      update();
    });
    document.querySelectorAll(".quick button").forEach((b) =>
      b.addEventListener("click", () => {
        input.value = b.dataset.amt;
        update();
      })
    );
    update();
  }

  // ---- behind the scenes
  function behindCard(d) {
    const ms = d.meta.sources_ms || {};
    const failed = new Set((d.unavailable || []).map((u) => u.source));
    const h = state.headers || {};
    const quota = h.remaining != null ? `${h.remaining}/${h.limit}` : "—";
    let body;

    if (d.cached || !Object.keys(ms).length) {
      body = `
        <div class="cache-hit">
          <svg viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/></svg>
          <div><strong>${esc(t("cacheHitTitle"))}</strong><span>${esc(t("cacheHitBody"))}</span></div>
        </div>
        <div class="kpis">
          <div class="kpi"><div class="kpi-value gold num" dir="ltr">${d.meta.duration_ms < 1 ? "&lt; 1" : fmt(d.meta.duration_ms, { maximumFractionDigits: 1 })} ms</div><div class="kpi-label">${esc(t("total"))}</div></div>
          <div class="kpi"><div class="kpi-value num">0</div><div class="kpi-label">${esc(t("externalCalls"))}</div></div>
          <div class="kpi"><div class="kpi-value num" dir="ltr">${esc(quota)}</div><div class="kpi-label">${esc(t("quota"))}</div></div>
        </div>`;
    } else {
      const g = ms.geocoding || 0;
      const parallel = ["weather", "prayer_times", "currency"];
      const slowest = Math.max(0, ...parallel.map((s) => ms[s] || 0));
      const span = g + slowest || 1;
      const scale = span * 1.04;
      const sequential = g + parallel.reduce((a, s) => a + (ms[s] || 0), 0);
      const saved = sequential > 0 ? Math.max(0, Math.round((1 - span / sequential) * 100)) : 0;

      const rows = SOURCE_ORDER.map((s) => {
        const dur = ms[s] || 0;
        const left = s === "geocoding" ? 0 : (g / scale) * 100;
        const width = Math.max(0.8, (dur / scale) * 100);
        return `
          <div class="wf-row">
            <div class="wf-label"><i style="background:${SOURCE_COLORS[s]}"></i>${esc(t("sources")[s])}</div>
            <div class="wf-track">
              ${s !== "geocoding" ? `<div class="wf-phase" style="left:${(g / scale) * 100}%"></div>` : ""}
              <div class="wf-bar ${s} ${failed.has(s) ? "failed" : ""}" data-l="${left}" data-w="${width}" style="left:${left}%"></div>
            </div>
            <div class="wf-ms num" dir="ltr">${fmt(dur, { maximumFractionDigits: 0 })} ms</div>
          </div>`;
      }).join("");

      body = `
        <p class="behind-intro">${esc(t("behindIntro"))}</p>
        <div class="waterfall">${rows}</div>
        <div class="wf-axis num"><span>0</span><span>${Math.round(scale / 2)} ms</span><span>${Math.round(scale)} ms</span></div>
        <div class="kpis">
          <div class="kpi"><div class="kpi-value gold num" dir="ltr"><span data-count="${d.meta.duration_ms}" data-dec="0">0</span> ms</div><div class="kpi-label">${esc(t("total"))}</div></div>
          <div class="kpi"><div class="kpi-value num" dir="ltr">${fmt(sequential, { maximumFractionDigits: 0 })} ms</div><div class="kpi-label">${esc(t("sequential"))}</div></div>
          <div class="kpi"><div class="kpi-value num" dir="ltr" style="color:var(--ok)">−<span data-count="${saved}" data-dec="0">0</span>%</div><div class="kpi-label">${esc(t("saved"))}</div></div>
        </div>`;
    }

    const cachePill = d.cached
      ? `<span class="pill ok">${esc(t("cache"))} · HIT</span>`
      : `<span class="pill">${esc(t("cache"))} · MISS</span>`;
    return `
      <article class="card card-behind">
        <div class="card-head"><h3 class="card-title">${icon.behind}${esc(t("behind"))}</h3>${cachePill}</div>
        ${body}
        <div class="req-id">request_id: ${esc(d.meta.request_id)} · GET /web/trip-info</div>
      </article>`;
  }

  // ------------------------------------------------------------------ helpers
  function clamp(v, lo = 0, hi = 100) {
    return Math.min(hi, Math.max(lo, v));
  }

  function animateNumbers() {
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    document.querySelectorAll("[data-count]").forEach((el) => {
      const to = parseFloat(el.dataset.count);
      const dec = parseInt(el.dataset.dec || "0", 10);
      const out = (v) => (el.textContent = fmt(v, { minimumFractionDigits: dec, maximumFractionDigits: dec }));
      if (reduce || !Number.isFinite(to)) return out(to || 0);
      const start = performance.now();
      const dur = 1100;
      const step = (now) => {
        const p = Math.min(1, (now - start) / dur);
        out(to * (1 - Math.pow(1 - p, 4)));
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  }

  // ------------------------------------------------------------------ events
  function bind() {
    $("#searchForm").addEventListener("submit", (e) => {
      e.preventDefault();
      search($("#cityInput").value);
    });
    document.addEventListener("click", (e) => {
      const chip = e.target.closest(".chip[data-q]");
      if (chip) search(chip.dataset.q);
    });
    $("#baseSelect").addEventListener("change", (e) => {
      state.base = e.target.value;
      localStorage.setItem("ta.base", state.base);
      state.swapped = false;
      if (state.query) search(state.query);
    });
    $("#langToggle").addEventListener("click", () => {
      state.lang = state.lang === "ar" ? "en" : "ar";
      localStorage.setItem("ta.lang", state.lang);
      applyLanguage();
      if (state.query && document.body.dataset.state === "results") search(state.query);
      else if (document.body.dataset.state === "error" && state.query) search(state.query);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement?.tagName !== "INPUT") {
        e.preventDefault();
        $("#cityInput").focus();
      }
    });
    const nav = $(".nav");
    addEventListener("scroll", () => nav.classList.toggle("scrolled", scrollY > 8), { passive: true });
  }

  // ------------------------------------------------------------------ boot
  applyLanguage();
  bind();
  const params = new URLSearchParams(location.search);
  if (params.get("base") && BASES.includes(params.get("base").toUpperCase())) {
    state.base = params.get("base").toUpperCase();
    $("#baseSelect").value = state.base;
  }
  if (params.get("city")) search(params.get("city"));
})();
