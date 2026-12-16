// SECURITY & SANITIZATION HELPERS (XSS PREVENTION)
function escapeHTML(value) {
  if (value === null || value === undefined) return "";
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// SEED DATA & STORAGE SERVICE (BACKEND READY ABSTRACTION)
const defaultPackages = {
  mondstadt: {
    id: "mondstadt",
    nation: "Mondstadt",
    eyebrow: "The Nation of Freedom",
    title: "The City of Freedom Expedition",
    description: "Experience the romantic charm of windmills, rolling green hills, and historic stone architecture. Perfect for travelers looking for a relaxing nature getaway.",
    stops: ["Cider Lake", "Windrise", "Grand Cathedral of Mondstadt"],
    price: 12500,
    duration: "3 Days / 2 Nights",
    slots: 14,
    active: true,
    image: "../static/images/mondstadt.webp",
    homeHeroImage: "../static/images/homebg.png",
    color: "#287d73",
    itinerary: [
      ["Arrival in the City of Freedom", "Private transfer, old-city orientation walk, Cathedral visit, and welcome dinner.", "../static/images/cath.webp"],
      ["Windrise", "A guided countryside escape, lakeside picnic, and golden-hour windmill views.", "../static/images/wind.png"],
      ["Leisurely farewell", "Local market morning and a relaxed departure transfer.", "../static/images/depart1.webp"]
    ]
  },
  liyue: {
    id: "liyue",
    nation: "Liyue",
    eyebrow: "The Nation of Contracts",
    title: "The Harbor of Stone and Commerce",
    description: "A bustling port city tour blending breathtaking mountain ranges, ancient folklore, and world-class culinary adventures.",
    stops: ["Liyue Harbor", "Mt. Aocang", "Wangshu Inn"],
    price: 15000,
    duration: "4 Days / 3 Nights",
    slots: 10,
    active: true,
    image: "../static/images/liyue.jpg",
    color: "#a4681d",
    directorImage: "../static/images/director.png",
    itinerary: [
      ["Harbor lights", "Arrival, waterfront promenade, and chef-led tasting dinner.", "../static/images/harbor.webp"],
      ["Above the clouds", "Full-day Mt. Aocang scenic excursion with a private guide.", "../static/images/mt.webp"],
      ["Ancient roads", "Folklore trail and sunset at Wangshu Inn.", "../static/images/wangshu.webp"],
      ["Market morning", "Souvenir stop and assisted departure.", "../static/images/depart2.webp"]
    ]
  },
  inazuma: {
    id: "inazuma",
    nation: "Inazuma",
    eyebrow: "The Nation of Eternity",
    title: "The Realm of Eternal Thunder",
    description: "Discover a culturally rich archipelago featuring striking purple foliage, traditional shrines, and serene coastal views.",
    stops: ["Narukami Island Grand Shrine", "Ritou Trading Port", "Tenshukaku"],
    price: 18000,
    duration: "4 Days / 3 Nights",
    slots: 8,
    active: true,
    image: "../static/images/inazuma.webp",
    color: "#7954a7",
    itinerary: [
      ["Across the narrows", "Arrival at Ritou and a lantern-lit welcome meal.", "../static/images/ritou.webp"],
      ["Sacred Narukami", "Shrine trail, garden tea, and coastal viewpoints.", "../static/images/narukami.png"],
      ["Seat of eternity", "Tenshukaku heritage tour and artisan workshop.", "../static/images/tenshukaku.webp"],
      ["Island farewell", "A relaxed breakfast and port transfer.", "../static/images/depart3.webp"]
    ]
  },
  sumeru: {
    id: "sumeru",
    nation: "Sumeru",
    eyebrow: "The Nation of Wisdom",
    title: "The City of Wisdom & Rainforest Retreat",
    description: "A dual-environment journey taking you from the majestic halls of learning to the dense, mystical canopies of the rainforest.",
    stops: ["Sumeru City Academy", "Gandharva Ville", "Caravan Ribat"],
    price: 14000,
    duration: "3 Days / 3 Nights",
    slots: 12,
    active: true,
    image: "../static/images/sumeru.webp",
    color: "#397a4c",
    itinerary: [
      ["City of scholars", "Academy district walk, bazaar lunch, and cultural briefing.", "../static/images/academy.webp"],
      ["Under the canopy", "Guided rainforest trek and evening in Gandharva Ville.", "../static/images/gandharva.png"],
      ["Desert threshold", "Caravan Ribat excursion and stargazing supper.", "../static/images/caravan.png"]
    ]
  },
  fontaine: {
    id: "fontaine",
    nation: "Fontaine",
    eyebrow: "The Nation of Justice",
    title: "The Capital of Justice, Steam, and Aquanics",
    description: "Step into a picturesque hub of art, fashion, and advanced clockwork engineering surrounded by pristine waters.",
    stops: ["Court of Fontaine", "Opera Epiclese", "Lucine Fountain"],
    price: 20000,
    duration: "5 Days / 4 Nights",
    slots: 6,
    active: true,
    image: "../static/images/fontaine.webp",
    color: "#3975a9",
    itinerary: [
      ["A grand entrance", "Aquabus arrival and boulevard orientation.", "../static/images/aquabus.webp"],
      ["Court & couture", "Architecture walk and fashion atelier visit.", "../static/images/court.jpg"],
      ["A day at the opera", "Opera Epiclese tour and evening performance.", "../static/images/opera.png"],
      ["Waters of Fontaine", "Lucine Fountain, and tasting menu.", "../static/images/waters.jpg"],
      ["Final promenade", "Leisure time and private departure.", "../static/images/depart5.jpg"]
    ]
  },
  natlan: {
    id: "natlan",
    nation: "Natlan",
    eyebrow: "The Nation of War",
    title: "The Land of Ash, Hot Springs, and Valor",
    description: "An energetic adventure featuring dramatic volcanic landscapes, therapeutic thermal springs, and vibrant tribal festivals.",
    stops: ["Tepecac Stadium", "Children of the Echoes Canyon", "People of the Springs basin"],
    price: 16500,
    duration: "4 Days / 3 Nights",
    slots: 9,
    active: true,
    image: "../static/images/natlan.png",
    color: "#b84c31",
    itinerary: [
      ["Welcome to Natlan", "Arrival celebration and regional feast.", "../static/images/welcome.webp"],
      ["Echoes of the canyon", "Guided canyon route and craft village visit.", "../static/images/canyon.webp"],
      ["Fire & water", "Volcanic overlook, hot springs, and festival evening.", "../static/images/spring.jpg"],
      ["Champion's farewell", "Tepecac Stadium tour and departure.", "../static/images/stadium.webp"]
    ]
  },
  snezhnaya: {
    id: "snezhnaya",
    nation: "Snezhnaya",
    eyebrow: "The Nation of Love",
    title: "The Eternal White Tundra",
    description: "A majestic winter expedition exploring frosted architectural marvels, grand palaces, and cozy alpine chalets under the aurora.",
    stops: ["Zapolyarny Palace outskirts", "Frost-bound Valleys", "Glacial Outposts"],
    price: 22000,
    duration: "5 Days / 4 Nights",
    slots: 4,
    active: true,
    image: "../static/images/snezhnaya.webp",
    color: "#568295",
    itinerary: [
      ["Into the north", "Heated transfer, equipment fitting, and fireside dinner.", "../static/images/arrival.webp"],
      ["Palace horizons", "Architecture route around the Zapolyarny outskirts.", "../static/images/palace.avif"],
      ["Frost-bound valleys", "Guided snow trek and alpine chalet lunch.", "../static/images/valley.webp"],
      ["Under the aurora", "Glacial outpost excursion and northern-lights watch.", "../static/images/aurora.webp"],
      ["Warm farewell", "Slow breakfast and assisted departure.", "../static/images/farewell.jpg"]
    ]
  }
};

const STORAGE_KEYS = {
  USERS: "cp_t4_users",
  SESSION: "cp_t4_session",
  PACKAGES: "cp_t4_packages",
  BOOKINGS: "cp_t4_bookings",
  TICKETS: "cp_t4_tickets"
};

// Note for backend devs: Replace these localStorage helpers with fetch() calls to your prepared-statement API endpoints.
const StorageService = {
  init() {
    const defaultUsers = [
      {
        id: "USR-DIR-01",
        name: "Travel Director",
        email: "director@celestiapassage.com",
        password: "director123",
        role: "director"
      },
      {
        id: "USR-CUST-01",
        name: "Aether Traveler",
        email: "traveler@celestiapassage.com",
        password: "traveler123",
        role: "customer"
      }
    ];

    const existingUsers = JSON.parse(localStorage.getItem(STORAGE_KEYS.USERS) || "[]");
    defaultUsers.forEach(def => {
      if (!existingUsers.some(u => u.email.toLowerCase() === def.email.toLowerCase())) {
        existingUsers.push(def);
      }
    });
    localStorage.setItem(STORAGE_KEYS.USERS, JSON.stringify(existingUsers));

    if (!localStorage.getItem(STORAGE_KEYS.PACKAGES)) {
      localStorage.setItem(STORAGE_KEYS.PACKAGES, JSON.stringify(defaultPackages));
    }

    if (!localStorage.getItem(STORAGE_KEYS.BOOKINGS)) {
      const futureDate = new Date(Date.now() + 18 * 86400000).toISOString().split("T")[0];
      const seedBookings = [
        {
          id: "BK-1001",
          invoiceRef: "INV-2026-8841",
          userId: "USR-CUST-01",
          customerName: "Aether Traveler",
          customerEmail: "traveler@celestiapassage.com",
          packageKey: "mondstadt",
          packageTitle: "The City of Freedom Expedition",
          nation: "Mondstadt",
          travelDate: futureDate,
          travelersCount: 2,
          unitPrice: 12500,
          totalAmount: 25000,
          status: "Confirmed",
          paymentStatus: "Paid",
          createdAt: new Date().toISOString(),
          passengers: [
            { id: "PAX-101", fullName: "Aether Traveler", age: 21, passportNo: "TVT-994012", dietary: "None" },
            { id: "PAX-102", fullName: "Paimon Guide", age: 18, passportNo: "TVT-994013", dietary: "Sweet Madame preference" }
          ]
        }
      ];
      localStorage.setItem(STORAGE_KEYS.BOOKINGS, JSON.stringify(seedBookings));
    }

    if (!localStorage.getItem(STORAGE_KEYS.TICKETS)) {
      const seedTickets = [
        {
          id: "TKT-2001",
          ticketRef: "INQ-2026-4109",
          kind: "inquiry",
          typeLabel: "General Inquiry",
          userId: "USR-CUST-01",
          name: "Aether Traveler",
          email: "traveler@celestiapassage.com",
          phone: "+63 917 555 0142",
          topic: "Custom Itinerary & Pace",
          message: "Can we add an extra half-day around Windrise for photography and request vegetarian meals for two travelers?",
          status: "Open",
          directorReply: "",
          createdAt: new Date(Date.now() - 2 * 3600000).toISOString(),
          updatedAt: new Date(Date.now() - 2 * 3600000).toISOString()
        },
        {
          id: "TKT-2002",
          ticketRef: "SRV-2026-7320",
          kind: "services",
          typeLabel: "Travel Service",
          userId: "USR-CUST-01",
          name: "Aether Traveler",
          email: "traveler@celestiapassage.com",
          phone: "+63 917 555 0142",
          topic: "Passport Assistance — Passport Renewal",
          message: "Travelling to Fontaine next month; need guidance on document checklist and appointment timing.",
          status: "In Progress",
          directorReply: "We have prepared your Fontaine entry & renewal checklist and will message you today with slot options.",
          createdAt: new Date(Date.now() - 24 * 3600000).toISOString(),
          updatedAt: new Date(Date.now() - 3 * 3600000).toISOString()
        }
      ];
      localStorage.setItem(STORAGE_KEYS.TICKETS, JSON.stringify(seedTickets));
    }
  },

  getUsers() {
    return JSON.parse(localStorage.getItem(STORAGE_KEYS.USERS) || "[]");
  },
  saveUsers(users) {
    localStorage.setItem(STORAGE_KEYS.USERS, JSON.stringify(users));
  },
  getSession() {
    return JSON.parse(localStorage.getItem(STORAGE_KEYS.SESSION) || "null");
  },
  setSession(user) {
    localStorage.setItem(STORAGE_KEYS.SESSION, JSON.stringify({
      id: user.id,
      name: user.name,
      email: user.email,
      role: user.role
    }));
  },
  clearSession() {
    localStorage.removeItem(STORAGE_KEYS.SESSION);
  },
  getPackages() {
    return JSON.parse(localStorage.getItem(STORAGE_KEYS.PACKAGES) || "{}");
  },
  savePackages(pkgs) {
    localStorage.setItem(STORAGE_KEYS.PACKAGES, JSON.stringify(pkgs));
  },
  getBookings() {
    const list = JSON.parse(localStorage.getItem(STORAGE_KEYS.BOOKINGS) || "[]");
    let patched = false;
    list.forEach((b, bIdx) => {
      if (!b.id) { b.id = `BK-${Date.now()}-${bIdx}`; patched = true; }
      (b.passengers || []).forEach((px, pIdx) => {
        if (!px.id) { px.id = `PAX-${b.id}-${pIdx}`; patched = true; }
      });
    });
    if (patched) this.saveBookings(list);
    return list;
  },
  saveBookings(bookings) {
    localStorage.setItem(STORAGE_KEYS.BOOKINGS, JSON.stringify(bookings));
  },

  getTickets() {
    return JSON.parse(localStorage.getItem(STORAGE_KEYS.TICKETS) || "[]");
  },
  saveTickets(tickets) {
    localStorage.setItem(STORAGE_KEYS.TICKETS, JSON.stringify(tickets));
  }
};

StorageService.init();

const peso = new Intl.NumberFormat("en-PH", { style: "currency", currency: "PHP", maximumFractionDigits: 0 });

const icons = {
  chevronUp: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>',
  compass: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2.1 4.9-4.9 2.1 2.1-4.9 4.9-2.1Z"/></svg>',
  logo: '<img src="../static/images/CPlogom.png" alt="Celestia Passage Logo" class="brand-icon" />',
  arrow: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
  moon: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 15.2A8.5 8.5 0 1 1 8.8 4 7 7 0 0 0 20 15.2Z"/></svg>',
  sun: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  menu: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
  close: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>',
  calendar: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></svg>',
  users: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/></svg>',
  pin: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
  eye: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>',
  eyeOff: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10.6 5.1A10.4 10.4 0 0 1 12 5c6.4 0 10 7 10 7a17.6 17.6 0 0 1-3.2 4.3M6.6 6.6A17.4 17.4 0 0 0 2 12s3.6 7 10 7a9.8 9.8 0 0 0 5.4-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2"/><path d="m3 3 18 18"/></svg>',
  shield: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>'
};


// COUNTDOWN & INVOICE HELPERS
function getCountdownInfo(travelDateStr) {
  const target = new Date(`${travelDateStr}T08:00:00`);
  const now = new Date();
  const diffMs = target - now;
  const paymentDeadline = new Date(target.getTime() - 5 * 86400000).toLocaleDateString("en-PH", {
    month: "short", day: "numeric", year: "numeric"
  });

  if (Number.isNaN(target.getTime())) {
    return { label: "Date pending confirmation", deadline: "TBD" };
  }
  if (diffMs <= 0) {
    return { label: "Departure window reached", deadline: paymentDeadline };
  }
  const days = Math.floor(diffMs / 86400000);
  const hours = Math.floor((diffMs % 86400000) / 3600000);
  return {
    label: `${days}d ${hours}h until departure`,
    deadline: paymentDeadline
  };
}

function generateInvoiceRef() {
  const rand = Math.floor(1000 + Math.random() * 9000);
  return `INV-2026-${rand}`;
}


// SHARED HEADER & FOOTER (ROLE-AWARE)
function header(session = null) {
  const isDirector = session?.role === "director";

  return `<header class="site-header">
    <a class="brand" href="${isDirector ? "director.html" : "index.html"}" aria-label="Celestia Passage home">
      ${icons.logo}<span>Celestia <i>Passage</i></span>
    </a>
    ${session ? `
      <nav class="desktop-nav" aria-label="Primary">
        ${isDirector ? `
          <a href="#director-kpis">Overview</a>
          <a href="#director-workspace">Console Workspace</a>
        ` : `
          <a href="index.html#journeys">Journeys</a>
          <a href="index.html#my-bookings">My Bookings &amp; Invoices</a>
          <a href="index.html#why-us">About Us</a>
          <a href="index.html#faq">FAQs</a>
        `}
      </nav>
    ` : ""}
    <div class="header-actions">
      <button class="icon-btn theme-toggle" aria-label="Switch color theme">${icons.moon}</button>
      ${session ? `
        <span class="session-pill" title="Signed in as ${escapeHTML(session.email)}">
          <span class="status-dot"></span>
          ${isDirector ? "Director" : escapeHTML(session.name.split(" ")[0])}
        </span>
        ${!isDirector ? `<button class="button button-small open-booking">Plan my journey</button>` : ""}
        <button class="button-outline logout-btn" type="button">Log out</button>
        <button class="icon-btn menu-toggle" aria-label="Open menu" aria-expanded="false">${icons.menu}</button>
      ` : `
        <span class="session-pill">Guest Preview</span>
      `}
    </div>
    ${session ? `
      <div class="mobile-menu">
        ${isDirector ? `
          <a href="#director-kpis">Overview</a>
          <a href="#director-workspace">Console Workspace</a>
        ` : `
          <a href="index.html#journeys">Journeys</a>
          <a href="index.html#my-bookings">My Bookings &amp; Invoices</a>
          <a href="index.html#why-us">About Us</a>
          <a href="index.html#faq">FAQs</a>
          <button class="button open-booking">Plan my journey</button>
        `}
        <button class="button-outline logout-btn" type="button">Log out (${escapeHTML(session.name)})</button>
      </div>
    ` : ""}
  </header>`;
}

function footer() {
  return `<footer id="contact">
    <div class="footer-inner">
      <div>
        <a class="brand footer-brand" href="index.html">
          ${icons.logo}
          <span>Celestia <i>Passage</i></span>
        </a>
        <p>Thoughtful journeys across Teyvat, planned with care from first question to final farewell.</p>
      </div>
      <div>
        <strong>Explore</strong>
        <a href="index.html#journeys">All journeys</a>
        <a href="index.html#faq">Travel FAQs</a>
        <a href="mailto:celestiapassage@gmail.com">Contact Us</a>
      </div>
      <div>
        <strong>Direct line</strong>
        <a href="tel:+639691234567">+63 969 123 4567</a>
        <a href="mailto:celestiapassage@gmail.com">celestiapassage@gmail.com</a>
        <span>Mon–Sat, 8:00 AM–6:00 PM</span>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 Celestia Passage (All rights reserved - School project purpose only)</span>
      <span>Made for travelers, by a traveler.</span>
    </div>
    <button class="back-to-top" aria-label="Back to top" title="Back to top">
      ${icons.chevronUp}
    </button>
  </footer>`;
}


// LANDING PAGE WITH CYCLING NATION PREVIEWS & UNIFIED LOGIN / SIGNUP
// LANDING PAGE WITH LIVE VIDEO BACKDROP, NATION SHOWCASE & AUTH MODAL
function landingGatePage() {
  const packages = StorageService.getPackages();
  const entries = Object.entries(packages);
  const first = entries[0][1];

  return `<main class="landing-gate">
    <video autoplay muted loop playsinline class="landing-video-bg">
      <source src="../static/images/live-hero.mp4" type="video/mp4">
    </video>
    <div class="landing-shade"></div>

    <!-- TOP EDITORIAL HEADER -->
    <div class="landing-topbar">
      <div class="landing-brand">
        <img src="../static/images/CPlogom.png" alt="Celestia Passage Emblem">
        <div class="landing-brand-text">
          <strong>Celestia <i>Passage</i></strong>
          <small>Bespoke Teyvat Expeditions</small>
        </div>
      </div>

      <div class="landing-top-actions">
        <button class="icon-btn theme-toggle" aria-label="Switch color theme">${icons.moon}</button>
        <button type="button" class="landing-login-trigger open-auth-modal" data-auth-open="login">Log In</button>
        <button type="button" class="button landing-signup-trigger open-auth-modal" data-auth-open="signup">Sign Up</button>
      </div>
    </div>

    <!-- HERO EDITORIAL + CYCLING NATION SHOWCASE -->
    <div class="landing-stage">
      <div class="landing-preview-copy">
        <span class="section-kicker" style="color:#e6d2a9;">Curated Journeys Across Seven Nations</span>
        <h1>Go where wonder<br><em>leads you.</em></h1>
        <p>Seven nations. Countless stories. Sign in to explore curated itineraries, reserve open slots, and manage your itemized invoices and passenger manifests.</p>
        <div class="landing-cta-row">
          <button type="button" class="button button-light open-auth-modal" data-auth-open="login">Begin Your Passage ${icons.arrow}</button>
          <button type="button" class="landing-cta-secondary open-auth-modal" data-auth-open="signup">Create Traveler Account</button>
        </div>
      </div>

      <div class="landing-showcase-col">
        <article class="nation-showcase-card" id="nation-showcase-card" aria-live="polite">
          <div class="nation-showcase-media">
            <img id="showcase-img" src="${escapeHTML(first.image)}" alt="${escapeHTML(first.nation)} landscape">
            <span class="nation-showcase-badge" id="showcase-nation">${escapeHTML(first.nation)}</span>
            <span class="nation-showcase-duration" id="showcase-duration">${escapeHTML(first.duration)}</span>
          </div>
          <div class="nation-showcase-body">
            <div>
              <small id="showcase-eyebrow">${escapeHTML(first.eyebrow)}</small>
              <h3 id="showcase-title">${escapeHTML(first.title)}</h3>
              <p id="showcase-desc">${escapeHTML(first.description)}</p>
            </div>
            <div class="nation-showcase-footer">
              <span>Starting from <strong id="showcase-price">${peso.format(first.price)}</strong> / traveler</span>
              <span id="showcase-slots">${first.slots} slots open</span>
            </div>
          </div>
        </article>

        <div class="slide-dots" id="slide-dots" role="tablist" aria-label="Destination previews">
          ${entries.map(([, p], idx) => `
            <button type="button" class="slide-dot ${idx === 0 ? "active" : ""}" data-slide="${idx}">
              ${escapeHTML(p.nation)}
            </button>
          `).join("")}
        </div>
      </div>
    </div>
  </main>

  <!-- LOGIN / SIGN UP MODAL -->
  <dialog class="auth-dialog" id="auth-dialog" aria-label="Account access">
    <button type="button" class="dialog-close" id="close-auth-modal" aria-label="Close login dialog">${icons.close}</button>

    <div class="auth-dialog-brand">
      <img src="../static/images/CPlogom.png" alt="Celestia Passage Emblem">
      <span>Celestia <i>Passage</i></span>
    </div>

    <div style="margin-bottom:18px;">
      <span class="section-kicker" style="margin-bottom:6px;">Ready to Embark on Your Journey?</span>
      <h2 style="font-size:2rem; margin:0;">Begin your passage.</h2>
    </div>

    <div class="auth-tabs">
      <button type="button" class="auth-tab active" data-auth-mode="login">Log In</button>
      <button type="button" class="auth-tab" data-auth-mode="signup">Sign Up</button>
    </div>

    <div id="auth-error" class="auth-error" hidden></div>

    <!-- UNIFIED LOGIN FORM -->
    <form id="login-form" class="auth-form">
      <label>Email address
        <input type="email" name="email" autocomplete="email" placeholder="you@example.com" required>
      </label>
      <label>Password
        <span class="password-field">
          <input type="password" name="password" autocomplete="current-password" placeholder="Enter your password" required>
          <button type="button" class="password-toggle-btn" aria-label="Show password" aria-pressed="false">${icons.eye}</button>
        </span>
      </label>
      <button class="button button-full" type="submit">Continue to Passage ${icons.arrow}</button>
    </form>

    <!-- CUSTOMER SIGNUP FORM -->
    <form id="signup-form" class="auth-form" hidden>
      <label>Full name
        <input type="text" name="name" autocomplete="name" placeholder="e.g. Lumine Traveler" required>
      </label>
      <label>Email address
        <input type="email" name="email" autocomplete="email" placeholder="you@example.com" required>
      </label>
      <label>Create password
        <span class="password-field">
          <input type="password" name="password" minlength="6" placeholder="Minimum 6 characters" required>
          <button type="button" class="password-toggle-btn" aria-label="Show password" aria-pressed="false">${icons.eye}</button>
        </span>
      </label>
      <button class="button button-full" type="submit">Create Traveler Account ${icons.arrow}</button>
    </form>
  </dialog>`;
}


// CUSTOMER PORTAL SECTIONS
function heroSection(session) {
  return `<section class="hero">
    <video autoplay muted loop playsinline class="hero-video">
      <source src="../static/images/live-hero.mp4" type="video/mp4">
    </video>
    <div class="hero-shade"></div>
    <div class="hero-content">
      <span class="hero-kicker">Welcome back, ${escapeHTML(session.name)}</span>
      <h1>Go where wonder<br><em>leads you.</em></h1>
      <p>Seven nations await! Countless stories to be made. Your next big adventure starts the moment you book.</p>
      <div class="hero-actions">
        <a class="button button-light" href="#journeys">Explore journeys ${icons.arrow}</a>
        <a class="text-button" href="#my-bookings">View my bookings &amp; invoices</a>
      </div>
    </div>
  </section>`;
}

function journeysSection() {
  const packages = StorageService.getPackages();
  const activePackages = Object.entries(packages).filter(([, p]) => p.active !== false);

  return `<section class="journeys section" id="journeys">
    <div class="section-heading">
      <div>
        <span class="section-kicker">The seven nations</span>
        <h2>Choose your horizon.</h2>
      </div>
      <p>Filter destinations by nation, budget ceiling, or open slot availability.</p>
    </div>

    <!-- FILTERABLE PACKAGE CATALOG -->
    <div class="catalog-filters">
      <input type="search" id="filter-search" placeholder="Search nation, title, or landmark..." aria-label="Search packages">
      <select id="filter-budget" aria-label="Filter by maximum budget">
        <option value="all">All Price Tiers</option>
        <option value="15000">Up to ₱15,000</option>
        <option value="18000">Up to ₱18,000</option>
        <option value="25000">Up to ₱25,000</option>
      </select>
      <select id="filter-availability" aria-label="Filter by availability">
        <option value="all">All Availability</option>
        <option value="open">Available Slots Only</option>
      </select>
      <button type="button" id="filter-reset" class="button-outline">Reset</button>
    </div>

    <div class="bento-grid" id="journeys-grid">
      ${renderJourneyCards(activePackages)}
    </div>
  </section>`;
}

function renderJourneyCards(entries) {
  if (!entries.length) {
    return `<p style="grid-column:1/-1; color:var(--muted);">No packages match your selected filters.</p>`;
  }
  return entries.map(([key, p], i) => {
    const slotClass = p.slots <= 0 ? "soldout" : p.slots <= 5 ? "low" : "";
    const slotText = p.slots <= 0 ? "Fully Booked" : `${p.slots} slots left`;
    return `
      <a class="journey-card card-${(i % 7) + 1}" href="${escapeHTML(key)}.html" style="--accent:${escapeHTML(p.color)}">
        <span class="slot-badge ${slotClass}">${escapeHTML(slotText)}</span>
        <img src="${escapeHTML(p.image)}" alt="${escapeHTML(p.nation)} landscape" loading="lazy">
        <div class="card-overlay"></div>
        <div class="card-copy">
          <small>· ${escapeHTML(p.nation)} · ${escapeHTML(p.duration)}</small>
          <h3>${escapeHTML(p.title)}</h3>
          <div>
            <span>From ${peso.format(p.price)}</span>
            <span class="round-arrow">${icons.arrow}</span>
          </div>
        </div>
      </a>
    `;
  }).join("");
}

// CUSTOMER MY BOOKINGS, INVOICES, COUNTDOWN & PASSENGER MANIFESTS
function customerBookingsSection(session) {
  const allBookings = StorageService.getBookings();
  const myBookings = allBookings.filter(b => b.userId === session.id || b.customerEmail === session.email);
  const myTickets = StorageService.getTickets().filter(
    t => t.userId === session.id || t.email?.toLowerCase() === session.email?.toLowerCase()
  );

  return `<section class="section" id="my-bookings" style="border-top:1px solid var(--line);">
    <div class="section-heading">
      <div>
        <span class="section-kicker">Traveler Ledger</span>
        <h2>My Bookings &amp; Invoices.</h2>
      </div>
      <button class="button open-booking" type="button">New Reservation ${icons.arrow}</button>
    </div>

    ${myBookings.length === 0 ? `
      <div class="booking-record-card">
        <p style="margin:0; color:var(--muted);">You have no active reservations yet. Click <strong>New Reservation</strong> to generate your first itemized invoice and passenger manifest.</p>
      </div>
    ` : `
      <div class="booking-cards-grid">
        ${myBookings.map(b => {
          const cd = getCountdownInfo(b.travelDate);
          return `
            <article class="booking-record-card">
              <div class="record-top">
                <span class="invoice-chip">${escapeHTML(b.invoiceRef)}</span>
                <span class="status-badge status-${escapeHTML(b.status)}">${escapeHTML(b.status)}</span>
              </div>
              <div>
                <small style="color:var(--gold); text-transform:uppercase; letter-spacing:.12em; font-size:.68rem; font-weight:700;">${escapeHTML(b.nation)}</small>
                <h3 style="margin:4px 0 6px; font-family:var(--serif); font-size:1.5rem; font-weight:500;">${escapeHTML(b.packageTitle)}</h3>
                <p style="margin:0; font-size:.86rem; color:var(--muted);">
                  Departure: <strong>${escapeHTML(b.travelDate)}</strong> · ${b.travelersCount} Traveler(s)
                </p>
              </div>
              <div class="countdown-box">
                <strong>${escapeHTML(cd.label)}</strong>
                <small style="color:var(--muted);">Final settlement deadline: ${escapeHTML(cd.deadline)} · Payment: ${escapeHTML(b.paymentStatus || "Pending")}</small>
              </div>
              <div style="display:flex; justify-content:space-between; align-items:center; padding-top:8px; border-top:1px solid var(--line);">
                <span style="font-size:.8rem; color:var(--muted);">Total Invoice</span>
                <strong style="font-family:var(--serif); font-size:1.4rem;">${peso.format(b.totalAmount)}</strong>
              </div>
              <div>
                <small style="display:block; margin-bottom:6px; font-weight:700; font-size:.72rem; text-transform:uppercase; letter-spacing:.08em;">Passenger Manifest (${b.passengers.length})</small>
                <ul style="margin:0; padding-left:18px; font-size:.83rem; color:var(--muted);">
                  ${b.passengers.map(px => `<li><strong>${escapeHTML(px.fullName)}</strong> (Age ${escapeHTML(px.age)}) — ID: ${escapeHTML(px.passportNo || "Pending")}</li>`).join("")}
                </ul>
              </div>
              <div class="table-actions" style="margin-top:auto;">
                <button type="button" class="btn-xs edit-my-passengers-btn" data-booking-id="${escapeHTML(b.id)}">Edit Passenger Records</button>
              </div>
            </article>
          `;
        }).join("")}
      </div>
      <div style="margin-top:48px;">
      <div class="section-heading" style="margin-bottom:24px;">
        <div>
          <span class="section-kicker">Concierge Desk</span>
          <h3 style="margin:0; font-family:var(--serif); font-size:2rem; font-weight:500;">Inquiries &amp; Travel Services</h3>
        </div>
      </div>
      ${myTickets.length === 0 ? `
        <div class="booking-record-card">
          <p style="margin:0; color:var(--muted);">No general inquiries or service requests submitted yet.</p>
        </div>
      ` : `
        <div class="booking-cards-grid">
          ${myTickets.map(t => `
            <article class="booking-record-card">
              <div class="record-top">
                <span class="invoice-chip">${escapeHTML(t.ticketRef)}</span>
                <span class="status-badge status-${escapeHTML(t.status)}">${escapeHTML(t.status)}</span>
              </div>
              <div>
                <span class="ticket-type-badge ticket-type-${escapeHTML(t.kind)}">${escapeHTML(t.typeLabel)}</span>
                <h4 style="margin:8px 0 6px; font-family:var(--serif); font-size:1.25rem; font-weight:500;">${escapeHTML(t.topic)}</h4>
                <p style="margin:0; font-size:.86rem; color:var(--muted);">${escapeHTML(t.message)}</p>
              </div>
              ${t.directorReply ? `
                <div class="director-reply-box">
                  <strong>Director Response</strong>
                  <span>${escapeHTML(t.directorReply)}</span>
                </div>
              ` : `
                <small style="color:var(--muted);">Awaiting Travel Director response.</small>
              `}
            </article>
          `).join("")}
        </div>
      `}
    </div>
    `}
  </section>`;
}

function promiseSection() {
  const packages = StorageService.getPackages();
  const directorImg = packages.liyue?.directorImage || "../static/images/director.png";
  return `<section class="promise section" id="why-us">
    <div class="promise-image">
      <img src="${escapeHTML(directorImg)}" alt="Mountains and river in Liyue" loading="lazy">
      <span>Journeys paced<br>for memory.</span>
    </div>
    <div class="promise-copy">
      <span class="section-kicker">The Celestia standard</span>
      <h2>Travel director.<br>Every detail considered.</h2>
      <p>"Celestia Passage was founded by a former traveler after traversing every corner of Teyvat's seven nations. Wanting to share the experiences, he created an agency rooted in his own real adventures. The Director personally crafts every journey, sharing the exact secret vistas and quiet moments that defined his own path."</p>
      <div class="benefits">
        <div>${icons.compass}<span><strong>Locally considered</strong><small>Routes balanced around culture, nature, and breathing room.</small></span></div>
        <div>${icons.shield}<span><strong>Clear from day one</strong><small>Transparent itemized invoices and one place for every trip detail.</small></span></div>
        <div>${icons.users}<span><strong>Human support</strong><small>A dedicated point of contact before and during your journey.</small></span></div>
      </div>
    </div>
  </section>`;
}

function quoteBandSection() {
  return `<section class="quote-band">
    <blockquote>“The world opens itself to those who choose to wander with intention.”</blockquote>
    <span>— The Celestia Passage philosophy</span>
  </section>`;
}

function faqSection() {
  const faqs = [
    ["What is included in the base price?", "Your package includes accommodation, scheduled destination transfers, guided activities listed in the itinerary, and select meals. International transport and personal expenses are not included."],
    ["How do group prices work?", "The displayed rate is per person. Select your party size in the reservation form for an instant itemized invoice estimate."],
    ["Can I edit passenger records after booking?", "Yes. Open your booking card under My Bookings & Invoices to update passenger names, ages, or passport/ID details prior to your settlement deadline."],
    ["Can an itinerary be customized?", "Absolutely. Tell us about dietary needs, accessibility requirements, or special interests in your inquiry."],
    ["What is your cancellation policy?", "You may cancel without charge before accepting your final quotation. Confirmed trips follow the cancellation terms shown with your invoice."]
  ];
  return `<section class="faq section" id="faq">
    <div class="section-intro">
      <span class="section-kicker">Good to know</span>
      <h2>Questions before you wander?</h2>
      <p>Clear answers for a smooth passage from inquiry to departure.</p>
    </div>
    <div class="faq-list">
      ${faqs.map((f, i) => `<details ${i === 0 ? "open" : ""}><summary>${escapeHTML(f[0])}<span>+</span></summary><p>${escapeHTML(f[1])}</p></details>`).join("")}
    </div>
  </section>`;
}

function ctaSection() {
  return `<section class="cta">
    <div>
      <span class="section-kicker">Your passage awaits</span>
      <h2>Let’s turn a distant place<br>into your next story.</h2>
      <button class="button button-light open-booking">Begin planning ${icons.arrow}</button>
    </div>
  </section>`;
}


// BOOKING MODAL (WITH DYNAMIC PASSENGER MANIFEST & INVOICE GENERATION)
function bookingModal(session, selected = "mondstadt") {
  const packages = StorageService.getPackages();
  const packageList = Object.entries(packages).filter(([, p]) => p.active !== false);

  return `<dialog class="booking-dialog">
    <button class="dialog-close" aria-label="Close modal">${icons.close}</button>

    <div id="step-choose" class="modal-step">
      <div class="dialog-heading">
        <span class="section-kicker">Start your passage</span>
        <h2>How may we assist you?</h2>
        <p>Select an option below to get started.</p>
      </div>
      <div class="intent-options" role="radiogroup" aria-label="Inquiry type">
        <label class="intent-card">
          <input type="radio" name="intent" value="package">
          <div>
            <strong>Destinations &amp; Tour Packages</strong>
            <small>Reserve a curated journey with instant itemized invoice &amp; passenger manifest creation.</small>
          </div>
        </label>
        <label class="intent-card">
          <input type="radio" name="intent" value="inquiry">
          <div>
            <strong>General Inquiries</strong>
            <small>Ask about custom itineraries, group arrangements, or travel advice.</small>
          </div>
        </label>
        <label class="intent-card">
          <input type="radio" name="intent" value="services">
          <div>
            <strong>Other Travel Services</strong>
            <small>Passport assistance, travel documents, or bespoke lodging upgrades.</small>
          </div>
        </label>
      </div>
      <button id="intent-next-btn" class="button button-full" type="button" hidden>Next ${icons.arrow}</button>
    </div>

    <div id="step-package" class="modal-step" hidden>
      <button type="button" class="step-back">← Back to options</button>
      <div class="dialog-heading">
        <span class="section-kicker">Itemized Reservation</span>
        <h2>Book your passage</h2>
        <p>Generates an official invoice reference and passenger manifest under your account.</p>
      </div>
      <form id="booking-form" class="modal-form" data-type="Tour Package">
        <label>Destination Package
          <select id="booking-package" name="package">
            ${packageList.map(([key, p]) => `<option value="${escapeHTML(key)}" ${key === selected ? "selected" : ""}>${escapeHTML(p.nation)} — ${escapeHTML(p.title)} (${p.slots} slots)</option>`).join("")}
          </select>
        </label>
        <div class="form-row">
          <label>Departure date<input type="date" name="date" required></label>
          <label>Travelers (Max 10)<input id="traveler-count" type="number" name="travelers" min="1" max="10" value="2" required></label>
        </div>
        <div class="form-row">
          <label>Account holder<input type="text" name="name" value="${escapeHTML(session?.name || "")}" required></label>
          <label>Account email<input type="email" name="email" value="${escapeHTML(session?.email || "")}" required></label>
        </div>

        <!-- DYNAMIC PASSENGER MANIFEST INPUTS -->
        <div class="passenger-manifest-box">
          <h4>Passenger Manifest Details</h4>
          <div id="passenger-fields-container"></div>
        </div>

        <div class="estimate">
          <span>Itemized package total</span>
          <strong id="booking-total"></strong>
          <small id="booking-breakdown">Includes accommodation, transfers, and guided activities.</small>
        </div>
        <button class="button button-full" type="submit">Confirm &amp; Generate Invoice ${icons.arrow}</button>
      </form>
    </div>

    <div id="step-inquiry" class="modal-step" hidden>
      <button type="button" class="step-back">← Back to options</button>
      <div class="dialog-heading">
        <span class="section-kicker">Ask our directors</span>
        <h2>General inquiry</h2>
        <p>Send us your questions and we’ll respond within one business day.</p>
      </div>
      <form id="inquiry-form" class="modal-form" data-type="General Inquiry">
        <label>Full name<input type="text" name="name" value="${escapeHTML(session?.name || "")}" required></label>
        <div class="form-row">
          <label>Phone number<input type="tel" name="phone" placeholder="+63 9XX XXX XXXX" required></label>
          <label>Email address<input type="email" name="email" value="${escapeHTML(session?.email || "")}" required></label>
        </div>
        <label>Your questions
          <textarea name="questions" rows="4" placeholder="Tell us about your plans, group size, or any questions you have..." required></textarea>
        </label>
        <button class="button button-full" type="submit">Send inquiry ${icons.arrow}</button>
      </form>
    </div>

    <div id="step-services" class="modal-step" hidden>
      <button type="button" class="step-back">← Back to options</button>
      <div class="dialog-heading">
        <span class="section-kicker">Concierge support</span>
        <h2>Other travel services</h2>
        <p>Select the assistance you need and we’ll guide you through the requirements.</p>
      </div>
      <form id="services-form" class="modal-form" data-type="Travel Service">
        <label>Service needed
          <select id="service-category" name="service" required>
            <option value="passport">Passport Assistance</option>
            <option value="documents">Travel Documents &amp; Permits</option>
            <option value="lodging">Bespoke Villa &amp; Lodging Upgrades</option>
          </select>
        </label>
        <label id="service-sub-wrapper">
          <span id="service-sub-label">Passport application type</span>
          <select id="service-sub-select" name="serviceDetail" required></select>
        </label>
        <div class="form-row">
          <label>Full name<input type="text" name="name" value="${escapeHTML(session?.name || "")}" required></label>
          <label>Phone number<input type="tel" name="phone" placeholder="+63 9XX XXX XXXX" required></label>
        </div>
        <label>Email address<input type="email" name="email" value="${escapeHTML(session?.email || "")}" required></label>
        <label>Additional details <span style="font-weight:400; color:var(--muted);">(Optional)</span>
          <textarea name="notes" rows="3" placeholder="Preferred dates, destination nation, or specific document requirements..."></textarea>
        </label>
        <button class="button button-full" type="submit">Request assistance ${icons.arrow}</button>
      </form>
    </div>

    <div class="success-state" hidden>
      <span class="success-mark">${icons.shield}</span>
      <h2>Booking &amp; Invoice Created</h2>
      <p id="success-message"></p>
      <button class="button dialog-done" type="button">Done</button>
    </div>
  </dialog>

  <!-- PASSENGER EDIT DIALOG -->
  <dialog class="booking-dialog" id="edit-passenger-dialog">
    <button class="dialog-close" id="close-edit-passenger" aria-label="Close">${icons.close}</button>
    <div class="dialog-heading">
      <span class="section-kicker">Passenger Manifest</span>
      <h2>Update Traveler Records</h2>
      <p>Keep passenger names, ages, and passport/ID numbers accurate before departure.</p>
    </div>
    <form id="edit-passenger-form" class="modal-form">
      <input type="hidden" name="bookingId" id="edit-pax-booking-id">
      <div id="edit-pax-fields"></div>
      <button class="button button-full" type="submit">Save Passenger Records</button>
    </form>
  </dialog>`;
}

function customerHomePage(session) {
  return `${header(session)}
  <main>
    ${heroSection(session)}
    ${journeysSection()}
    ${customerBookingsSection(session)}
    ${promiseSection()}
    ${quoteBandSection()}
    ${faqSection()}
    ${ctaSection()}
  </main>
  ${footer()}
  ${bookingModal(session)}`;
}

function nationPage(key, session) {
  const packages = StorageService.getPackages();
  const packageList = Object.entries(packages);
  const p = packages[key] || packages.mondstadt;
  const others = packageList.filter(([k]) => k !== key).slice(0, 3);

  return `${header(session)}
  <main class="nation-page" style="--nation-color:${escapeHTML(p.color)}">
    <section class="nation-hero">
      <img src="${escapeHTML(p.image)}" alt="${escapeHTML(p.nation)} destination landscape">
      <div class="hero-shade"></div>
      <div class="nation-hero-content">
        <span>${escapeHTML(p.eyebrow)}</span>
        <h1>${escapeHTML(p.nation)}</h1>
        <p>${escapeHTML(p.title)}</p>
      </div>
    </section>

    <section class="package-overview section">
      <div class="overview-main">
        <span class="section-kicker">The passage</span>
        <h2>${escapeHTML(p.title)}</h2>
        <p class="lead">${escapeHTML(p.description)}</p>
        <div class="quick-facts">
          <div>${icons.calendar}<span><small>Duration</small><strong>${escapeHTML(p.duration)}</strong></span></div>
          <div>${icons.pin}<span><small>Available slots</small><strong>${p.slots} open slots</strong></span></div>
          <div>${icons.users}<span><small>Best for</small><strong>Couples &amp; small groups</strong></span></div>
        </div>
      </div>
      <aside class="price-card">
        <span>Package rate</span>
        <strong>${peso.format(p.price)}</strong>
        <small>per traveler</small>
        <hr>
        <p>Accommodation, guided experiences, and destination transfers included.</p>
        <button class="button button-full open-booking" data-package="${escapeHTML(key)}" ${p.slots <= 0 ? "disabled" : ""}>
          ${p.slots <= 0 ? "Fully Booked" : `Book &amp; Generate Invoice ${icons.arrow}`}
        </button>
        <small>Instant invoice reference upon submission</small>
      </aside>
    </section>

    <section class="itinerary section">
      <div class="section-intro">
        <span class="section-kicker">Day by day</span>
        <h2>A considered itinerary.</h2>
        <p>Planned enough to feel effortless, spacious enough to make it your own.</p>
      </div>
      <div class="timeline">
        ${p.itinerary.map((day, i) => `
          <details class="itinerary-details" ${i === 0 ? "open" : ""}>
            <summary>
              <span class="day-num">${String(i + 1).padStart(2, "0")}</span>
              <div>
                <small>Day ${i + 1}</small>
                <h3>${escapeHTML(day[0])}<span>+</span></h3>
              </div>
            </summary>
            <div class="itinerary-animation-wrapper">
              <div class="itinerary-content">
                <p>${escapeHTML(day[1])}</p>
                <img src="${escapeHTML(day[2])}" alt="${escapeHTML(day[0])} view" loading="lazy">
              </div>
            </div>
          </details>
        `).join("")}
      </div>
    </section>

    <section class="stops section">
      <div class="section-heading">
        <div>
          <span class="section-kicker">Along the way</span>
          <h2>Every place holds a piece of the story.</h2>
        </div>
      </div>
      <div class="stop-grid">
        ${p.stops.map((stop, i) => `
          <div>
            <span>0${i + 1}</span>
            <h3>${escapeHTML(stop)}</h3>
            <p>${["A signature landmark with time to look beyond the usual viewpoint.", "A guided visit enriched by local context and unhurried discovery.", "A memorable final stop chosen for atmosphere, beauty, and a sense of place."][i] || "A curated highlight along your passage."}</p>
          </div>
        `).join("")}
      </div>
    </section>

    ${faqSection()}

    <section class="more-journeys section">
      <div class="section-heading">
        <div>
          <span class="section-kicker">Keep wandering</span>
          <h2>Other passages to consider.</h2>
        </div>
        <a href="index.html#journeys">View all journeys ${icons.arrow}</a>
      </div>
      <div class="more-grid">
        ${others.map(([k, o]) => `
          <a href="${escapeHTML(k)}.html">
            <img src="${escapeHTML(o.image)}" alt="${escapeHTML(o.nation)}" loading="lazy">
            <span>${escapeHTML(o.nation)}</span>
            <h3>${escapeHTML(o.title)}</h3>
            <small>From ${peso.format(o.price)} · ${o.slots} slots</small>
          </a>
        `).join("")}
      </div>
    </section>
  </main>
  ${footer()}
  ${bookingModal(session, key)}`;
}


// DIRECTOR DASHBOARD & ACCOUNT JOURNEY 
function directorDashboardPage(session) {
  const bookings = StorageService.getBookings();
  const packagesObj = StorageService.getPackages();
  const packageEntries = Object.entries(packagesObj);

  const totalBookings = bookings.length;
  const pendingConfirmedCount = bookings.filter(b => b.status === "Pending" || b.status === "Confirmed").length;
  const activePackagesCount = packageEntries.filter(([, p]) => p.active !== false).length;
  const openTicketsCount = StorageService.getTickets().filter(t => t.status !== "Resolved").length;
  const totalRevenue = bookings
    .filter(b => b.status !== "Cancelled")
    .reduce((sum, b) => sum + Number(b.totalAmount || 0), 0);

  return `${header(session)}
  <main class="section portal-section" id="director-kpis">
    <div class="section-heading" style="margin-bottom:30px;">
      <div>
        <span class="section-kicker">Administrative Oversight</span>
        <h2>Director Operations Console.</h2>
      </div>
      <p>Manage incoming bookings, invoice statuses, tour package slot inventory, and passenger manifests.</p>
    </div>

    <!-- LIVE SUMMARY METRICS (4 KPIs) -->
    <div class="kpi-grid">
      <div class="kpi-card">
        <span>Total Bookings</span>
        <strong id="kpi-total-bookings">${totalBookings}</strong>
      </div>
      <div class="kpi-card">
        <span>Pending / Confirmed</span>
        <strong id="kpi-active-bookings">${pendingConfirmedCount}</strong>
      </div>
      <div class="kpi-card">
        <span>Active Packages</span>
        <strong id="kpi-active-packages">${activePackagesCount}</strong>
      </div>
      <div class="kpi-card">
        <span>Open Concierge</span>
        <strong id="kpi-open-tickets">${openTicketsCount}</strong>
      </div>
      <div class="kpi-card">
        <span>Total Revenue</span>
        <strong id="kpi-total-revenue">${peso.format(totalRevenue)}</strong>
      </div>
    </div>

    <!-- WORKSPACE NAVIGATION TABS -->
    <div class="portal-tabs" id="director-workspace">
      <button type="button" class="portal-tab-btn active" data-dir-tab="tab-bookings">Booking Queue &amp; Invoices</button>
      <button type="button" class="portal-tab-btn" data-dir-tab="tab-packages">Tour Packages &amp; Slots</button>
      <button type="button" class="portal-tab-btn" data-dir-tab="tab-passengers">Passenger Records</button>
      <button type="button" class="portal-tab-btn" data-dir-tab="tab-tickets">
        Inquiries &amp; Services <span class="tab-counter" id="dir-open-tickets-count">0</span>
      </button>
    </div>

    <!-- TAB 1: BOOKING QUEUE (READ / UPDATE + SEARCH & FILTER) -->
    <section id="tab-bookings" class="dir-tab-panel">
      <div class="catalog-filters" style="grid-template-columns: 2fr 1fr auto;">
        <input type="search" id="dir-booking-search" placeholder="Search invoice ref, traveler name, or nation...">
        <select id="dir-booking-status">
          <option value="all">All Statuses</option>
          <option value="Pending">Pending</option>
          <option value="Confirmed">Confirmed</option>
          <option value="Cancelled">Cancelled</option>
        </select>
        <button type="button" id="dir-booking-reset" class="button-outline">Reset</button>
      </div>
      <div class="table-wrap" id="dir-bookings-table-wrap"></div>
    </section>

    <!-- TAB 2: TOUR PACKAGE & SLOT INVENTORY CRUD -->
    <section id="tab-packages" class="dir-tab-panel" hidden>
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px;">
        <h3 style="margin:0; font-family:var(--serif); font-size:1.6rem;">Package &amp; Slot Inventory</h3>
        <button type="button" class="button button-small" id="open-new-package-btn" style="background:var(--forest); color:white;">+ Create Package</button>
      </div>
      <div class="table-wrap" id="dir-packages-table-wrap"></div>
    </section>

    <!-- TAB 3: PASSENGER RECORD MANAGEMENT (READ / UPDATE / DELETE) -->
    <section id="tab-passengers" class="dir-tab-panel" hidden>
      <div class="catalog-filters" style="grid-template-columns: 1fr auto;">
        <input type="search" id="dir-pax-search" placeholder="Search passenger name, passport/ID, or invoice ref...">
        <button type="button" id="dir-pax-reset" class="button-outline">Reset</button>
      </div>
      <div class="table-wrap" id="dir-passengers-table-wrap"></div>
    </section>

    <!-- TAB 4: GENERAL INQUIRIES & OTHER TRAVEL SERVICES -->
    <section id="tab-tickets" class="dir-tab-panel" hidden>
      <div class="catalog-filters" style="grid-template-columns: 1.6fr 1fr 1fr auto;">
        <input type="search" id="dir-ticket-search" placeholder="Search ticket ref, customer, topic, or question...">
        <select id="dir-ticket-kind">
          <option value="all">All Request Types</option>
          <option value="inquiry">General Inquiries</option>
          <option value="services">Other Travel Services</option>
        </select>
        <select id="dir-ticket-status">
          <option value="all">All Statuses</option>
          <option value="Open">Open</option>
          <option value="In Progress">In Progress</option>
          <option value="Resolved">Resolved</option>
        </select>
        <button type="button" id="dir-ticket-reset" class="button-outline">Reset</button>
      </div>
      <div class="table-wrap" id="dir-tickets-table-wrap"></div>
    </section>
  </main>

  <!-- PACKAGE CREATE / UPDATE MODAL -->
  <dialog class="booking-dialog" id="package-crud-dialog">
    <button class="dialog-close" id="close-pkg-modal" aria-label="Close">${icons.close}</button>
    <div class="dialog-heading">
      <span class="section-kicker">Inventory Management</span>
      <h2 id="pkg-modal-title">Create Tour Package</h2>
    </div>
    <form id="package-crud-form" class="modal-form">
      <input type="hidden" name="pkgKey" id="pkg-key-input">
      <div class="form-row">
        <label>Nation Name<input type="text" name="nation" id="pkg-nation-input" placeholder="e.g. Khaenri'ah" required></label>
        <label>Eyebrow Subtitle<input type="text" name="eyebrow" id="pkg-eyebrow-input" placeholder="e.g. The Hidden Realm" required></label>
      </div>
      <label>Package Title<input type="text" name="title" id="pkg-title-input" placeholder="e.g. Eclipse Heritage Expedition" required></label>
      <div class="form-row">
        <label>Rate per Traveler (PHP)<input type="number" name="price" id="pkg-price-input" min="1000" step="500" required></label>
        <label>Available Slots<input type="number" name="slots" id="pkg-slots-input" min="0" max="100" required></label>
      </div>
      <div class="form-row">
        <label>Duration<input type="text" name="duration" id="pkg-duration-input" placeholder="4 Days / 3 Nights" required></label>
        <label>Status
          <select name="active" id="pkg-active-input">
            <option value="true">Active (Visible to Customers)</option>
            <option value="false">Inactive (Archived)</option>
          </select>
        </label>
      </div>
      <label>Description<textarea name="description" id="pkg-desc-input" rows="3" required></textarea></label>
      <button class="button button-full" type="submit">Save Package</button>
    </form>
  </dialog>

  <!-- DIRECTOR PASSENGER EDIT MODAL -->
  <dialog class="booking-dialog" id="dir-pax-dialog">
    <button class="dialog-close" id="close-dir-pax-modal" aria-label="Close">${icons.close}</button>
    <div class="dialog-heading">
      <span class="section-kicker">Manifest Control</span>
      <h2>Edit Passenger Record</h2>
    </div>
    <form id="dir-pax-form" class="modal-form">
      <input type="hidden" name="bookingId" id="dir-pax-booking-id">
      <input type="hidden" name="paxId" id="dir-pax-id">
      <label>Full Name<input type="text" name="fullName" id="dir-pax-name" required></label>
      <div class="form-row">
        <label>Age<input type="number" name="age" id="dir-pax-age" min="1" max="120" required></label>
        <label>Passport / Travel ID<input type="text" name="passportNo" id="dir-pax-passport" required></label>
      </div>
      <label>Dietary / Special Notes<input type="text" name="dietary" id="dir-pax-dietary"></label>
      <button class="button button-full" type="submit">Update Passenger</button>
    </form>
  </dialog>

  <!-- DIRECTOR CONCIERGE REPLY MODAL -->
  <dialog class="booking-dialog" id="dir-ticket-dialog">
    <button class="dialog-close" id="close-dir-ticket-modal" aria-label="Close">${icons.close}</button>
    <div class="dialog-heading">
      <span class="section-kicker">Concierge Response</span>
      <h2 id="dir-ticket-modal-title">Reply to Request</h2>
      <p id="dir-ticket-customer-summary" style="font-size:.88rem;"></p>
    </div>
    <form id="dir-ticket-form" class="modal-form">
      <input type="hidden" id="dir-ticket-id" name="ticketId">
      <div class="passenger-manifest-box" style="margin-top:0;">
        <span class="passenger-entry-title" id="dir-ticket-topic-label"></span>
        <p id="dir-ticket-body-text" style="margin:0; font-size:.88rem; color:var(--ink);"></p>
      </div>
      <label>Status
        <select id="dir-ticket-status-select" name="status">
          <option value="Open">Open</option>
          <option value="In Progress">In Progress</option>
          <option value="Resolved">Resolved</option>
        </select>
      </label>
      <label>Director Reply / Notes for Customer
        <textarea id="dir-ticket-reply-input" name="directorReply" rows="4" placeholder="Write your answer, document checklist, or confirmation notes..."></textarea>
      </label>
      <button class="button button-full" type="submit">Save Response &amp; Update Status</button>
    </form>
  </dialog>

  <!-- DIRECTOR DELETE CONFIRMATION MODAL -->
  <dialog class="confirm-dialog" id="dir-confirm-dialog" aria-labelledby="dir-confirm-title">
    <button type="button" class="dialog-close" id="close-dir-confirm" aria-label="Close confirmation">${icons.close}</button>
    <span class="section-kicker" style="color:#a62b2b; margin-bottom:8px;">Confirm Removal</span>
    <h2 id="dir-confirm-title" style="font-size:1.85rem; margin-bottom:10px;">Delete Record?</h2>
    <p id="dir-confirm-message" style="margin:0; color:var(--muted); font-size:0.9rem;"></p>
    <div class="confirm-actions">
      <button type="button" class="button-outline" id="cancel-dir-confirm">Cancel</button>
      <button type="button" class="button-danger" id="accept-dir-confirm">Delete</button>
    </div>
  </dialog>
  ${footer()}`;
}


// INTERACTION HANDLERS (LANDING, CUSTOMER, DIRECTOR)
let toastTimer = null;

function showToast(message, variant = "info") {
  let toast = document.querySelector("#cp-toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "cp-toast";
    toast.className = "cp-toast";
    toast.setAttribute("role", "status");
    toast.setAttribute("aria-live", "polite");
    document.body.appendChild(toast);
  }

  toast.textContent = message;
  toast.className = `cp-toast ${variant}`;
  requestAnimationFrame(() => toast.classList.add("show"));

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove("show");
  }, 3200);
}

let globalChromeBound = false;

function initializeThemeAndHeader() {
  const root = document.documentElement;
  const savedTheme = localStorage.getItem("celestia-theme");
  const preferredDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  if (!root.dataset.theme) {
    root.dataset.theme = savedTheme || (preferredDark ? "dark" : "light");
  }

  const syncThemeIcons = () => {
    document.querySelectorAll(".theme-toggle").forEach(btn => {
      btn.innerHTML = root.dataset.theme === "dark" ? icons.sun : icons.moon;
    });
  };
  syncThemeIcons();

  const closeMobileMenu = () => {
    const mobileMenu = document.querySelector(".mobile-menu");
    const menuButton = document.querySelector(".menu-toggle");
    mobileMenu?.classList.remove("open");
    menuButton?.setAttribute("aria-expanded", "false");
    if (menuButton) menuButton.innerHTML = icons.menu;
  };

  if (!globalChromeBound) {
    globalChromeBound = true;

    document.addEventListener("click", e => {
      const themeBtn = e.target.closest(".theme-toggle");
      if (themeBtn) {
        const nextTheme = root.dataset.theme === "dark" ? "light" : "dark";
        root.dataset.theme = nextTheme;
        localStorage.setItem("celestia-theme", nextTheme);
        syncThemeIcons();
        return;
      }

      const menuBtn = e.target.closest(".menu-toggle");
      if (menuBtn) {
        const mobileMenu = document.querySelector(".mobile-menu");
        const isOpen = mobileMenu?.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(Boolean(isOpen)));
        menuBtn.innerHTML = isOpen ? icons.close : icons.menu;
        return;
      }

      const mobileMenuLink = e.target.closest(".mobile-menu a, .mobile-menu button");
      if (mobileMenuLink) {
        closeMobileMenu();
      }

      const logoutBtn = e.target.closest(".logout-btn");
      if (logoutBtn) {
        closeMobileMenu();
        StorageService.clearSession();
        window.location.href = "index.html";
        return;
      }

      const backToTopBtn = e.target.closest(".back-to-top");
      if (backToTopBtn) {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });

    window.addEventListener("scroll", () => {
      const backToTopBtn = document.querySelector(".back-to-top");
      backToTopBtn?.classList.toggle("visible", window.scrollY > 120);
    }, { passive: true });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 900) {
        closeMobileMenu();
      }
    });
  }

  const backToTopBtn = document.querySelector(".back-to-top");
  backToTopBtn?.classList.toggle("visible", window.scrollY > 120);
}

function initializeLandingInteractions() {
const packages = StorageService.getPackages();
  const entries = Object.entries(packages);
  const dots = document.querySelectorAll(".slide-dot");
  const showcaseImg = document.querySelector("#showcase-img");
  const showcaseNation = document.querySelector("#showcase-nation");
  const showcaseEyebrow = document.querySelector("#showcase-eyebrow");
  const showcaseTitle = document.querySelector("#showcase-title");
  const showcaseDesc = document.querySelector("#showcase-desc");
  const showcasePrice = document.querySelector("#showcase-price");
  const showcaseSlots = document.querySelector("#showcase-slots");
  const showcaseDuration = document.querySelector("#showcase-duration");
  let currentSlide = 0;

  const setSlide = (idx) => {
    currentSlide = (idx + entries.length) % entries.length;
    dots.forEach((d, i) => d.classList.toggle("active", i === currentSlide));
    const [, p] = entries[currentSlide];

    if (showcaseImg) {
      showcaseImg.src = p.image;
      showcaseImg.alt = `${p.nation} landscape`;
    }
    if (showcaseNation) showcaseNation.textContent = p.nation;
    if (showcaseDuration) showcaseDuration.textContent = p.duration;
    if (showcaseEyebrow) showcaseEyebrow.textContent = p.eyebrow;
    if (showcaseTitle) showcaseTitle.textContent = p.title;
    if (showcaseDesc) showcaseDesc.textContent = p.description;
    if (showcasePrice) showcasePrice.textContent = peso.format(p.price);
    if (showcaseSlots) showcaseSlots.textContent = `${p.slots} slots open`;
  };

  let timer = setInterval(() => setSlide(currentSlide + 1), 4500);
  dots.forEach(dot => {
    dot.addEventListener("click", () => {
      clearInterval(timer);
      setSlide(Number(dot.dataset.slide));
      timer = setInterval(() => setSlide(currentSlide + 1), 4500);
    });
  });

  // Auth Tabs (Log In/Sign Up)
  const authTabs = document.querySelectorAll(".auth-tab");
  const loginForm = document.querySelector("#login-form");
  const signupForm = document.querySelector("#signup-form");
  const authError = document.querySelector("#auth-error");
  const loginEmailInput = loginForm?.querySelector('input[name="email"]');
  const loginPasswordInput = loginForm?.querySelector('input[name="password"]');

  const showError = (msg) => {
    if (!authError) return;
    authError.textContent = msg;
    authError.hidden = false;
  };

  const authDialog = document.querySelector("#auth-dialog");
  const closeAuthBtn = document.querySelector("#close-auth-modal");

  const setAuthMode = (mode) => {
    const isLogin = mode === "login";
    authTabs.forEach(t => t.classList.toggle("active", t.dataset.authMode === mode));
    if (authError) authError.hidden = true;
    if (loginForm) loginForm.hidden = !isLogin;
    if (signupForm) signupForm.hidden = isLogin;
  };

  document.querySelectorAll(".open-auth-modal").forEach(btn => {
    btn.addEventListener("click", () => {
      setAuthMode(btn.dataset.authOpen || "login");
      authDialog?.showModal();
      document.body.classList.add("modal-open");
    });
  });

  closeAuthBtn?.addEventListener("click", () => authDialog?.close());
  authDialog?.addEventListener("click", e => {
    if (e.target === authDialog) authDialog.close();
  });
  authDialog?.addEventListener("close", () => document.body.classList.remove("modal-open"));

  authTabs.forEach(tab => {
    tab.addEventListener("click", () => setAuthMode(tab.dataset.authMode));
  });

  authTabs.forEach(tab => {
    tab.addEventListener("click", () => {
      authTabs.forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      if (authError) authError.hidden = true;
      const isLogin = tab.dataset.authMode === "login";
      if (loginForm) loginForm.hidden = !isLogin;
      if (signupForm) signupForm.hidden = isLogin;
    });
  });

  // Password Visibility Eye Toggle
  document.querySelectorAll(".password-toggle-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const input = btn.closest(".password-field")?.querySelector("input");
      if (!input) return;
      const showing = input.type === "password";
      input.type = showing ? "text" : "password";
      btn.innerHTML = showing ? icons.eyeOff : icons.eye;
      btn.setAttribute("aria-pressed", String(showing));
      btn.setAttribute("aria-label", showing ? "Hide password" : "Show password");
    });
  });

  // Unified Login Handler (Routes automatically based on role)
  loginForm?.addEventListener("submit", e => {
    e.preventDefault();
    const email = (loginEmailInput?.value || "").trim().toLowerCase();
    const password = (loginPasswordInput?.value || "").trim();
    const users = StorageService.getUsers();
    const matched = users.find(
      u => u.email.trim().toLowerCase() === email && u.password.trim() === password
    );

    if (!matched) {
      showError("Invalid email or password. Please check your credentials or sign up for a new account.");
      return;
    }

    StorageService.setSession(matched);
    if (matched.role === "director") {
      window.location.href = "director.html";
    } else {
      renderApp();
    }
  });

  // Customer Signup Handler
  signupForm?.addEventListener("submit", e => {
    e.preventDefault();
    const name = signupForm.name.value.trim();
    const email = signupForm.email.value.trim().toLowerCase();
    const password = signupForm.password.value;

    const users = StorageService.getUsers();
    if (users.some(u => u.email.toLowerCase() === email)) {
      showError("An account with this email already exists. Please log in instead.");
      return;
    }

    const newUser = {
      id: `USR-${Date.now()}`,
      name,
      email,
      password,
      role: "customer"
    };
    users.push(newUser);
    StorageService.saveUsers(users);
    StorageService.setSession(newUser);
    renderApp();
  });
}

function initializeCustomerInteractions(session) {
  // Package Catalog Filtering
  const searchInput = document.querySelector("#filter-search");
  const budgetSelect = document.querySelector("#filter-budget");
  const availSelect = document.querySelector("#filter-availability");
  const resetBtn = document.querySelector("#filter-reset");
  const grid = document.querySelector("#journeys-grid");

  const applyCatalogFilters = () => {
    if (!grid) return;
    const packages = StorageService.getPackages();
    const q = (searchInput?.value || "").trim().toLowerCase();
    const maxBudget = budgetSelect?.value || "all";
    const avail = availSelect?.value || "all";

    const filtered = Object.entries(packages).filter(([, p]) => {
      if (p.active === false) return false;
      const matchesQuery = !q ||
        p.nation.toLowerCase().includes(q) ||
        p.title.toLowerCase().includes(q) ||
        p.stops.some(s => s.toLowerCase().includes(q));
      const matchesBudget = maxBudget === "all" || Number(p.price) <= Number(maxBudget);
      const matchesAvail = avail === "all" || Number(p.slots) > 0;
      return matchesQuery && matchesBudget && matchesAvail;
    });

    grid.innerHTML = renderJourneyCards(filtered);
  };

  searchInput?.addEventListener("input", applyCatalogFilters);
  budgetSelect?.addEventListener("change", applyCatalogFilters);
  availSelect?.addEventListener("change", applyCatalogFilters);
  resetBtn?.addEventListener("click", () => {
    if (searchInput) searchInput.value = "";
    if (budgetSelect) budgetSelect.value = "all";
    if (availSelect) availSelect.value = "all";
    applyCatalogFilters();
  });

  // Dynamic Sub-Options for Travel Services
  const serviceOptions = {
    passport: { label: "Passport application type", choices: ["New Passport Application", "Passport Renewal", "Damaged or Lost Passport Replacement", "Expedited / Rush Processing"] },
    documents: { label: "Document or permit needed", choices: ["Cross-Border Visa & Entry Clearance", "Travel Insurance & Medical Coverage", "Special Excursion & Heritage Permits", "Document Authentication & Notarization"] },
    lodging: { label: "Accommodation upgrade preference", choices: ["Private Cliffside or Lakeside Villa", "Heritage Suite & Penthouse Upgrade", "Private Butler & In-Villa Dining", "Extended Stay / Extra Nights"] }
  };

  const serviceCategory = document.querySelector("#service-category");
  const serviceSubLabel = document.querySelector("#service-sub-label");
  const serviceSubSelect = document.querySelector("#service-sub-select");

  const updateServiceSubOptions = () => {
    if (!serviceCategory || !serviceSubSelect || !serviceSubLabel) return;
    const config = serviceOptions[serviceCategory.value] || serviceOptions.passport;
    serviceSubLabel.textContent = config.label;
    serviceSubSelect.innerHTML = config.choices.map(c => `<option value="${escapeHTML(c)}">${escapeHTML(c)}</option>`).join("");
  };
  serviceCategory?.addEventListener("change", updateServiceSubOptions);
  updateServiceSubOptions();

  // Booking Modal & Dynamic Passenger Manifest Fields
  const dialog = document.querySelector(".booking-dialog");
  const select = document.querySelector("#booking-package");
  const travelers = document.querySelector("#traveler-count");
  const total = document.querySelector("#booking-total");
  const breakdown = document.querySelector("#booking-breakdown");
  const paxContainer = document.querySelector("#passenger-fields-container");
  const steps = document.querySelectorAll(".modal-step");
  const successState = document.querySelector(".success-state");
  const intentRadios = document.querySelectorAll('input[name="intent"]');
  const nextBtn = document.querySelector("#intent-next-btn");

  const renderPassengerInputs = (count) => {
    if (!paxContainer) return;
    paxContainer.innerHTML = Array.from({ length: count }, (_, idx) => `
      <div class="passenger-entry">
        <span class="passenger-entry-title">Traveler ${idx + 1} ${idx === 0 ? "(Primary)" : ""}</span>
        <div class="form-row">
          <label>Full Name<input type="text" name="paxName_${idx}" value="${idx === 0 ? escapeHTML(session.name) : ""}" placeholder="Full legal name" required></label>
          <label>Age<input type="number" name="paxAge_${idx}" min="1" max="120" value="${idx === 0 ? "22" : "20"}" required></label>
        </div>
        <div class="form-row">
          <label>Passport / ID No.<input type="text" name="paxPassport_${idx}" placeholder="e.g. TVT-102938" required></label>
          <label>Dietary / Notes<input type="text" name="paxDietary_${idx}" placeholder="Optional"></label>
        </div>
      </div>
    `).join("");
  };

  const updateTotal = () => {
    const packages = StorageService.getPackages();
    if (travelers) {
      const digitsOnly = travelers.value.replace(/\D/g, "");
      travelers.value = digitsOnly === "" ? "" : String(Math.min(10, Math.max(1, Number(digitsOnly))));
    }
    const count = Math.min(10, Math.max(1, Number(travelers?.value) || 1));
    const selected = packages[select?.value] || Object.values(packages)[0];
    if (total && selected) {
      total.textContent = peso.format(selected.price * count);
    }
    if (breakdown && selected) {
      breakdown.textContent = `${peso.format(selected.price)} × ${count} traveler(s) · ${selected.slots} slot(s) currently available`;
    }
    renderPassengerInputs(count);
  };

  const showStep = (stepId) => {
    steps.forEach(s => { s.hidden = s.id !== stepId; });
    if (successState) successState.hidden = true;
  };

  intentRadios.forEach(r => r.addEventListener("change", () => { if (nextBtn) nextBtn.hidden = false; }));
  nextBtn?.addEventListener("click", () => {
    const chosen = document.querySelector('input[name="intent"]:checked')?.value;
    if (chosen === "package") showStep("step-package");
    else if (chosen === "inquiry") showStep("step-inquiry");
    else if (chosen === "services") showStep("step-services");
  });
  document.querySelectorAll(".step-back").forEach(b => b.addEventListener("click", () => showStep("step-choose")));

  document.querySelectorAll(".open-booking").forEach(btn => {
    btn.addEventListener("click", () => {
      const key = btn.dataset.package;
      if (key && select) select.value = key;
      updateTotal();
      if (key) {
        showStep("step-package");
      } else {
        intentRadios.forEach(r => { r.checked = false; });
        if (nextBtn) nextBtn.hidden = true;
        showStep("step-choose");
      }
      dialog?.showModal();
      document.body.classList.add("modal-open");
    });
  });

  document.querySelector(".dialog-close")?.addEventListener("click", () => dialog?.close());
  document.querySelector(".dialog-done")?.addEventListener("click", () => {
    dialog?.close();
    renderApp();
  });
  dialog?.addEventListener("close", () => document.body.classList.remove("modal-open"));

  select?.addEventListener("change", updateTotal);
  travelers?.addEventListener("input", updateTotal);
  updateTotal();

  document.querySelectorAll('input[type="date"]').forEach(input => {
    input.min = new Date(Date.now() + 86400000).toISOString().split("T")[0];
  });

  // Submit Itemized Booking -> Create Invoice, Deduct Slots, Save Passenger Manifest
  const bookingForm = document.querySelector("#booking-form");
  bookingForm?.addEventListener("submit", e => {
    e.preventDefault();
    const fd = new FormData(bookingForm);
    const pkgKey = fd.get("package");
    const packages = StorageService.getPackages();
    const pkg = packages[pkgKey];
    const count = Math.min(10, Math.max(1, Number(fd.get("travelers")) || 1));

    if (!pkg || pkg.slots < count) {
      alert(`Sorry, only ${pkg ? pkg.slots : 0} slot(s) remain for this destination.`);
      return;
    }

    const passengers = [];
    for (let i = 0; i < count; i++) {
      passengers.push({
        id: `PAX-${Date.now()}-${i + 1}`,
        fullName: String(fd.get(`paxName_${i}`) || "").trim(),
        age: Number(fd.get(`paxAge_${i}`)) || 18,
        passportNo: String(fd.get(`paxPassport_${i}`) || "").trim(),
        dietary: String(fd.get(`paxDietary_${i}`) || "None").trim()
      });
    }

    const invoiceRef = generateInvoiceRef();
    const newBooking = {
      id: `BK-${Date.now()}`,
      invoiceRef,
      userId: session.id,
      customerName: String(fd.get("name") || session.name).trim(),
      customerEmail: String(fd.get("email") || session.email).trim(),
      packageKey: pkgKey,
      packageTitle: pkg.title,
      nation: pkg.nation,
      travelDate: String(fd.get("date")),
      travelersCount: count,
      unitPrice: pkg.price,
      totalAmount: pkg.price * count,
      status: "Pending",
      paymentStatus: "Unpaid",
      createdAt: new Date().toISOString(),
      passengers
    };

    // Deduct available slots & save booking
    pkg.slots -= count;
    StorageService.savePackages(packages);

    const bookings = StorageService.getBookings();
    bookings.unshift(newBooking);
    StorageService.saveBookings(bookings);

    const msg = document.querySelector("#success-message");
    if (msg) {
      msg.textContent = `Invoice ${invoiceRef} has been generated for ${pkg.nation} (${count} traveler(s), Total: ${peso.format(newBooking.totalAmount)}). View your live countdown and passenger manifest under My Bookings.`;
    }
    steps.forEach(s => { s.hidden = true; });
    if (successState) successState.hidden = false;
  });

  // General Inquiry & Travel Services submissions
  ["#inquiry-form", "#services-form"].forEach(selector => {
    const form = document.querySelector(selector);
    form?.addEventListener("submit", e => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      const isService = selector === "#services-form";
      const ticketRef = `${isService ? "SRV" : "INQ"}-2026-${Math.floor(1000 + Math.random() * 9000)}`;

      const topic = isService
        ? `${data.service || "Service"} — ${data.serviceDetail || "Standard"}`
        : "General Travel Inquiry";
      const message = isService
        ? (String(data.notes || "").trim() || `Requested ${data.serviceDetail || data.service}.`)
        : String(data.questions || "").trim();

      const tickets = StorageService.getTickets();
      tickets.unshift({
        id: `TKT-${Date.now()}`,
        ticketRef,
        kind: isService ? "services" : "inquiry",
        typeLabel: form.dataset.type || (isService ? "Travel Service" : "General Inquiry"),
        userId: session.id,
        name: String(data.name || session.name).trim(),
        email: String(data.email || session.email).trim(),
        phone: String(data.phone || "").trim(),
        topic,
        message,
        status: "Open",
        directorReply: "",
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      });
      StorageService.saveTickets(tickets);

      const msg = document.querySelector("#success-message");
      if (msg) {
        msg.textContent = `Ticket ${ticketRef} logged for ${data.name}. Our Travel Director will review your ${form.dataset.type.toLowerCase()} and reply in your portal and via ${data.email}.`;
      }
      steps.forEach(s => { s.hidden = true; });
      if (successState) successState.hidden = false;
      form.reset();
      updateServiceSubOptions();
    });
  });

  // Customer Passenger Record Editing
  const editPaxDialog = document.querySelector("#edit-passenger-dialog");
  const editPaxFields = document.querySelector("#edit-pax-fields");
  const editPaxBookingId = document.querySelector("#edit-pax-booking-id");

  document.querySelectorAll(".edit-my-passengers-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const bookingId = btn.dataset.bookingId;
      const booking = StorageService.getBookings().find(b => b.id === bookingId);
      if (!booking || !editPaxFields || !editPaxBookingId) return;

      editPaxBookingId.value = booking.id;
      editPaxFields.innerHTML = booking.passengers.map((px, idx) => `
        <div class="passenger-entry">
          <span class="passenger-entry-title">Passenger ${idx + 1}</span>
          <input type="hidden" name="paxId_${idx}" value="${escapeHTML(px.id)}">
          <div class="form-row">
            <label>Full Name<input type="text" name="fullName_${idx}" value="${escapeHTML(px.fullName)}" required></label>
            <label>Age<input type="number" name="age_${idx}" value="${escapeHTML(px.age)}" min="1" max="120" required></label>
          </div>
          <div class="form-row">
            <label>Passport / ID<input type="text" name="passportNo_${idx}" value="${escapeHTML(px.passportNo)}" required></label>
            <label>Dietary Notes<input type="text" name="dietary_${idx}" value="${escapeHTML(px.dietary || "")}"></label>
          </div>
        </div>
      `).join("");

      editPaxDialog?.showModal();
    });
  });

  document.querySelector("#close-edit-passenger")?.addEventListener("click", () => editPaxDialog?.close());
  document.querySelector("#edit-passenger-form")?.addEventListener("submit", e => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const bookingId = fd.get("bookingId");
    const bookings = StorageService.getBookings();
    const target = bookings.find(b => b.id === bookingId);
    if (target) {
      target.passengers = target.passengers.map((px, idx) => ({
        ...px,
        fullName: String(fd.get(`fullName_${idx}`) || px.fullName).trim(),
        age: Number(fd.get(`age_${idx}`)) || px.age,
        passportNo: String(fd.get(`passportNo_${idx}`) || px.passportNo).trim(),
        dietary: String(fd.get(`dietary_${idx}`) || "None").trim()
      }));
      StorageService.saveBookings(bookings);
    }
    editPaxDialog?.close();
    renderApp();
  });

  // Single-open Itinerary Accordion Animation
  const itineraryItems = document.querySelectorAll(".itinerary-details");
  itineraryItems.forEach(item => {
    const summary = item.querySelector("summary");
    const wrapper = item.querySelector(".itinerary-animation-wrapper");
    summary?.addEventListener("click", e => {
      e.preventDefault();
      wrapper.getAnimations().forEach(a => a.cancel());
      if (item.open) {
        wrapper.animate([{ height: `${wrapper.offsetHeight}px`, opacity: 1 }, { height: "0px", opacity: 0 }], { duration: 320 }).onfinish = () => { item.open = false; };
      } else {
        itineraryItems.forEach(other => {
          if (other !== item && other.open) {
            const ow = other.querySelector(".itinerary-animation-wrapper");
            ow.animate([{ height: `${ow.offsetHeight}px`, opacity: 1 }, { height: "0px", opacity: 0 }], { duration: 320 }).onfinish = () => { other.open = false; };
          }
        });
        item.open = true;
        wrapper.animate([{ height: "0px", opacity: 0 }, { height: `${wrapper.scrollHeight}px`, opacity: 1 }], { duration: 360 });
      }
    });
  });
}

function initializeDirectorInteractions() {
// Toast & Confirmation Dialog
  const confirmDialog = document.querySelector("#dir-confirm-dialog");
  const confirmTitleEl = document.querySelector("#dir-confirm-title");
  const confirmMsgEl = document.querySelector("#dir-confirm-message");
  const acceptConfirmBtn = document.querySelector("#accept-dir-confirm");
  const cancelConfirmBtn = document.querySelector("#cancel-dir-confirm");
  const closeConfirmBtn = document.querySelector("#close-dir-confirm");
  let pendingDeleteAction = null;

  const requestDeleteConfirm = ({ title, message, confirmLabel = "Delete", onConfirm }) => {
    pendingDeleteAction = onConfirm;
    if (confirmTitleEl) confirmTitleEl.textContent = title;
    if (confirmMsgEl) confirmMsgEl.textContent = message;
    if (acceptConfirmBtn) acceptConfirmBtn.textContent = confirmLabel;
    confirmDialog?.showModal();
    document.body.classList.add("modal-open");
  };

  const closeConfirmDialog = () => {
    pendingDeleteAction = null;
    confirmDialog?.close();
    document.body.classList.remove("modal-open");
  };

  acceptConfirmBtn?.addEventListener("click", () => {
    const action = pendingDeleteAction;
    closeConfirmDialog();
    if (typeof action === "function") action();
  });
  cancelConfirmBtn?.addEventListener("click", closeConfirmDialog);
  closeConfirmBtn?.addEventListener("click", closeConfirmDialog);
  confirmDialog?.addEventListener("click", e => {
    if (e.target === confirmDialog) closeConfirmDialog();
  });
  confirmDialog?.addEventListener("close", () => document.body.classList.remove("modal-open"));

  // Workspace Tab Switching
  const tabBtns = document.querySelectorAll(".portal-tab-btn");
  const panels = document.querySelectorAll(".dir-tab-panel");
  tabBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      tabBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const target = btn.dataset.dirTab;
      panels.forEach(p => { p.hidden = p.id !== target; });
    });
  });

  const refreshKPIs = () => {
    const bookings = StorageService.getBookings();
    const pkgs = Object.values(StorageService.getPackages());
    const elTotal = document.querySelector("#kpi-total-bookings");
    const elActive = document.querySelector("#kpi-active-bookings");
    const elPkgs = document.querySelector("#kpi-active-packages");
    const elRev = document.querySelector("#kpi-total-revenue");
    const elTickets = document.querySelector("#kpi-open-tickets");

    if (elTotal) elTotal.textContent = String(bookings.length);
    if (elActive) elActive.textContent = String(bookings.filter(b => b.status === "Pending" || b.status === "Confirmed").length);
    if (elPkgs) elPkgs.textContent = String(pkgs.filter(p => p.active !== false).length);
    if (elRev) {
      const rev = bookings.filter(b => b.status !== "Cancelled").reduce((s, b) => s + Number(b.totalAmount || 0), 0);
      elRev.textContent = peso.format(rev);
    }
    if (elTickets) {
      elTickets.textContent = String(StorageService.getTickets().filter(t => t.status !== "Resolved").length);
    }
  };

  // BOOKING QUEUE RENDER & FILTER
  const renderBookingsTable = () => {
    const wrap = document.querySelector("#dir-bookings-table-wrap");
    if (!wrap) return;
    const q = (document.querySelector("#dir-booking-search")?.value || "").trim().toLowerCase();
    const statusFilter = document.querySelector("#dir-booking-status")?.value || "all";

    const bookings = StorageService.getBookings().filter(b => {
      const matchesQ = !q ||
        b.invoiceRef.toLowerCase().includes(q) ||
        b.customerName.toLowerCase().includes(q) ||
        b.nation.toLowerCase().includes(q);
      const matchesStatus = statusFilter === "all" || b.status === statusFilter;
      return matchesQ && matchesStatus;
    });

    wrap.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Invoice Ref</th>
            <th>Customer</th>
            <th>Destination &amp; Date</th>
            <th>Pax &amp; Total</th>
            <th>Status</th>
            <th>Update Status</th>
          </tr>
        </thead>
        <tbody>
          ${bookings.length === 0 ? `<tr><td colspan="6">No matching bookings found.</td></tr>` : bookings.map(b => `
            <tr>
              <td><span class="invoice-chip">${escapeHTML(b.invoiceRef)}</span></td>
              <td><strong>${escapeHTML(b.customerName)}</strong><br><small style="color:var(--muted);">${escapeHTML(b.customerEmail)}</small></td>
              <td><strong>${escapeHTML(b.nation)}</strong> — ${escapeHTML(b.packageTitle)}<br><small style="color:var(--muted);">Departure: ${escapeHTML(b.travelDate)}</small></td>
              <td>${b.travelersCount} Pax<br><strong>${peso.format(b.totalAmount)}</strong></td>
              <td><span class="status-badge status-${escapeHTML(b.status)}">${escapeHTML(b.status)}</span></td>
              <td>
                <select class="dir-status-select" data-booking-id="${escapeHTML(b.id)}" style="padding:6px 8px; background:var(--bg); color:var(--ink); border:1px solid var(--line);">
                  <option value="Pending" ${b.status === "Pending" ? "selected" : ""}>Pending</option>
                  <option value="Confirmed" ${b.status === "Confirmed" ? "selected" : ""}>Confirmed</option>
                  <option value="Cancelled" ${b.status === "Cancelled" ? "selected" : ""}>Cancelled</option>
                </select>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;

    wrap.querySelectorAll(".dir-status-select").forEach(sel => {
      sel.addEventListener("change", () => {
        const bookingsAll = StorageService.getBookings();
        const target = bookingsAll.find(b => b.id === sel.dataset.bookingId);
        if (target) {
          target.status = sel.value;
          target.paymentStatus = sel.value === "Confirmed" ? "Paid" : sel.value === "Cancelled" ? "Voided" : "Unpaid";
          StorageService.saveBookings(bookingsAll);
          renderBookingsTable();
          refreshKPIs();
          showToast("Booking status updated.", "success");
        }
      });
    });
  };

  document.querySelector("#dir-booking-search")?.addEventListener("input", renderBookingsTable);
  document.querySelector("#dir-booking-status")?.addEventListener("change", renderBookingsTable);
  document.querySelector("#dir-booking-reset")?.addEventListener("click", () => {
    const s = document.querySelector("#dir-booking-search");
    const f = document.querySelector("#dir-booking-status");
    if (s) s.value = "";
    if (f) f.value = "all";
    renderBookingsTable();
  });

  // TOUR PACKAGES & SLOTS CRUD
  const pkgDialog = document.querySelector("#package-crud-dialog");
  const pkgForm = document.querySelector("#package-crud-form");

  const renderPackagesTable = () => {
    const wrap = document.querySelector("#dir-packages-table-wrap");
    if (!wrap) return;
    const entries = Object.entries(StorageService.getPackages());

    wrap.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Nation</th>
            <th>Package Title</th>
            <th>Rate / Pax</th>
            <th>Available Slots</th>
            <th>Visibility</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          ${entries.map(([key, p]) => `
            <tr>
              <td><strong>${escapeHTML(p.nation)}</strong><br><small style="color:var(--muted);">${escapeHTML(p.duration)}</small></td>
              <td>${escapeHTML(p.title)}</td>
              <td>${peso.format(p.price)}</td>
              <td><strong>${p.slots}</strong> slots</td>
              <td>${p.active !== false ? "Active" : "Archived"}</td>
              <td>
                <div class="table-actions">
                  <button type="button" class="btn-xs edit-pkg-btn" data-pkg-key="${escapeHTML(key)}">Edit</button>
                  <button type="button" class="btn-xs danger delete-pkg-btn" data-pkg-key="${escapeHTML(key)}">Delete</button>
                </div>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;

    wrap.querySelectorAll(".edit-pkg-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.pkgKey;
        const p = StorageService.getPackages()[key];
        if (!p || !pkgForm) return;
        document.querySelector("#pkg-modal-title").textContent = `Edit ${p.nation}`;
        document.querySelector("#pkg-key-input").value = key;
        document.querySelector("#pkg-nation-input").value = p.nation;
        document.querySelector("#pkg-eyebrow-input").value = p.eyebrow;
        document.querySelector("#pkg-title-input").value = p.title;
        document.querySelector("#pkg-price-input").value = p.price;
        document.querySelector("#pkg-slots-input").value = p.slots;
        document.querySelector("#pkg-duration-input").value = p.duration;
        document.querySelector("#pkg-active-input").value = String(p.active !== false);
        document.querySelector("#pkg-desc-input").value = p.description;
        pkgDialog?.showModal();
      });
    });

    wrap.querySelectorAll(".delete-pkg-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.pkgKey;
        const pkgs = StorageService.getPackages();
        const pkgName = pkgs[key]?.nation || "this package";
        requestDeleteConfirm({
          title: "Delete Tour Package?",
          message: `Remove "${pkgName}" from package inventory? This cannot be undone.`,
          confirmLabel: "Delete Package",
          onConfirm: () => {
            delete pkgs[key];
            StorageService.savePackages(pkgs);
            renderPackagesTable();
            refreshKPIs();
            showToast(`Deleted package: ${pkgName}`, "danger");
          }
        });
      });
    });
  };

  document.querySelector("#open-new-package-btn")?.addEventListener("click", () => {
    pkgForm?.reset();
    document.querySelector("#pkg-modal-title").textContent = "Create Tour Package";
    document.querySelector("#pkg-key-input").value = "";
    pkgDialog?.showModal();
  });

  document.querySelector("#close-pkg-modal")?.addEventListener("click", () => pkgDialog?.close());

  pkgForm?.addEventListener("submit", e => {
    e.preventDefault();
    const fd = new FormData(pkgForm);
    const pkgs = StorageService.getPackages();
    const existingKey = String(fd.get("pkgKey") || "").trim();
    const nation = String(fd.get("nation") || "").trim();
    const key = existingKey || nation.toLowerCase().replace(/[^a-z0-9]/g, "") || `pkg_${Date.now()}`;
    const prev = pkgs[key] || {};

    pkgs[key] = {
      ...prev,
      id: key,
      nation,
      eyebrow: String(fd.get("eyebrow") || "").trim(),
      title: String(fd.get("title") || "").trim(),
      price: Number(fd.get("price")) || 12000,
      slots: Number(fd.get("slots")) || 0,
      duration: String(fd.get("duration") || "3 Days / 2 Nights").trim(),
      active: fd.get("active") === "true",
      description: String(fd.get("description") || "").trim(),
      image: prev.image || "../static/images/mondstadt.webp",
      color: prev.color || "#287d73",
      stops: prev.stops || ["Central Landmark", "Scenic Overlook", "Cultural District"],
      itinerary: prev.itinerary || [["Arrival & Orientation", "Guided welcome tour.", "../static/images/cath.webp"]]
    };

    StorageService.savePackages(pkgs);
    pkgDialog?.close();
    renderPackagesTable();
    refreshKPIs();
    showToast("Package saved.", "success");
  });

  // PASSENGER RECORDS CRUD (READ / UPDATE / DELETE)
  const paxDialog = document.querySelector("#dir-pax-dialog");
  const paxForm = document.querySelector("#dir-pax-form");

  const renderPassengersTable = () => {
    const wrap = document.querySelector("#dir-passengers-table-wrap");
    if (!wrap) return;
    const q = (document.querySelector("#dir-pax-search")?.value || "").trim().toLowerCase();
    const bookings = StorageService.getBookings();

    const rows = [];
    bookings.forEach(b => {
      (b.passengers || []).forEach(px => {
        const matches = !q ||
          px.fullName.toLowerCase().includes(q) ||
          (px.passportNo || "").toLowerCase().includes(q) ||
          b.invoiceRef.toLowerCase().includes(q);
        if (matches) rows.push({ booking: b, pax: px });
      });
    });

    wrap.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Passenger Name</th>
            <th>Age</th>
            <th>Passport / Travel ID</th>
            <th>Invoice &amp; Nation</th>
            <th>Dietary / Notes</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          ${rows.length === 0 ? `<tr><td colspan="6">No passenger records found.</td></tr>` : rows.map(({ booking, pax }) => `
            <tr>
              <td><strong>${escapeHTML(pax.fullName)}</strong></td>
              <td>${escapeHTML(pax.age)}</td>
              <td><code>${escapeHTML(pax.passportNo)}</code></td>
              <td><span class="invoice-chip">${escapeHTML(booking.invoiceRef)}</span> · ${escapeHTML(booking.nation)}</td>
              <td>${escapeHTML(pax.dietary || "None")}</td>
              <td>
                <div class="table-actions">
                  <button type="button" class="btn-xs edit-dir-pax" data-booking-id="${escapeHTML(booking.id)}" data-pax-id="${escapeHTML(pax.id)}">Edit</button>
                  <button type="button" class="btn-xs danger del-dir-pax" data-booking-id="${escapeHTML(booking.id)}" data-pax-id="${escapeHTML(pax.id)}">Delete</button>
                </div>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;

    wrap.querySelectorAll(".edit-dir-pax").forEach(btn => {
      btn.addEventListener("click", () => {
        const b = StorageService.getBookings().find(item => item.id === btn.dataset.bookingId);
        const px = b?.passengers.find(p => p.id === btn.dataset.paxId);
        if (!b || !px) return;
        document.querySelector("#dir-pax-booking-id").value = b.id;
        document.querySelector("#dir-pax-id").value = px.id;
        document.querySelector("#dir-pax-name").value = px.fullName;
        document.querySelector("#dir-pax-age").value = px.age;
        document.querySelector("#dir-pax-passport").value = px.passportNo;
        document.querySelector("#dir-pax-dietary").value = px.dietary || "";
        paxDialog?.showModal();
      });
    });

    wrap.querySelectorAll(".del-dir-pax").forEach(btn => {
      btn.addEventListener("click", () => {
        const all = StorageService.getBookings();
        const bIndex = all.findIndex(item => item.id === btn.dataset.bookingId);
        if (bIndex === -1) return;
        const b = all[bIndex];

        if (b.passengers.length <= 1) {
          requestDeleteConfirm({
            title: "Delete Booking & Restore Slot?",
            message: `This is the only passenger on ${b.invoiceRef}. Delete the booking record and restore 1 slot?`,
            confirmLabel: "Delete Booking",
            onConfirm: () => {
              const pkgs = StorageService.getPackages();
              if (pkgs[b.packageKey]) {
                pkgs[b.packageKey].slots += 1;
                StorageService.savePackages(pkgs);
              }
              all.splice(bIndex, 1);
              StorageService.saveBookings(all);
              renderPassengersTable();
              renderBookingsTable();
              renderPackagesTable();
              refreshKPIs();
              showToast(`Booking ${b.invoiceRef} deleted and 1 slot restored.`, "danger");
            }
          });
          return;
        }

        requestDeleteConfirm({
          title: "Remove Passenger?",
          message: `Remove this passenger from ${b.invoiceRef}, recalculate the total, and restore 1 slot?`,
          confirmLabel: "Remove Passenger",
          onConfirm: () => {
            b.passengers = b.passengers.filter(p => p.id !== btn.dataset.paxId);
            b.travelersCount = b.passengers.length;
            b.totalAmount = b.unitPrice * b.travelersCount;

            const pkgs = StorageService.getPackages();
            if (pkgs[b.packageKey]) {
              pkgs[b.packageKey].slots += 1;
              StorageService.savePackages(pkgs);
            }

            StorageService.saveBookings(all);
            renderPassengersTable();
            renderBookingsTable();
            renderPackagesTable();
            refreshKPIs();
            showToast(`Passenger removed from ${b.invoiceRef}; 1 slot restored.`, "danger");
          }
        });
      });
    });
  };

  document.querySelector("#dir-pax-search")?.addEventListener("input", renderPassengersTable);
  document.querySelector("#dir-pax-reset")?.addEventListener("click", () => {
    const s = document.querySelector("#dir-pax-search");
    if (s) s.value = "";
    renderPassengersTable();
  });

  document.querySelector("#close-dir-pax-modal")?.addEventListener("click", () => paxDialog?.close());
  paxForm?.addEventListener("submit", e => {
    e.preventDefault();
    const fd = new FormData(paxForm);
    const all = StorageService.getBookings();
    const b = all.find(item => item.id === fd.get("bookingId"));
    const px = b?.passengers.find(p => p.id === fd.get("paxId"));
    if (px) {
      px.fullName = String(fd.get("fullName") || px.fullName).trim();
      px.age = Number(fd.get("age")) || px.age;
      px.passportNo = String(fd.get("passportNo") || px.passportNo).trim();
      px.dietary = String(fd.get("dietary") || "None").trim();
      StorageService.saveBookings(all);
    }
    paxDialog?.close();
    renderPassengersTable();
    showToast("Passenger record updated.", "success");
  });

  const refreshTicketBadge = () => {
    const badge = document.querySelector("#dir-open-tickets-count");
    if (!badge) return;
    const openCount = StorageService.getTickets().filter(t => t.status !== "Resolved").length;
    badge.textContent = String(openCount);
  };

  const ticketDialog = document.querySelector("#dir-ticket-dialog");
  const ticketForm = document.querySelector("#dir-ticket-form");

  const renderTicketsTable = () => {
    const wrap = document.querySelector("#dir-tickets-table-wrap");
    if (!wrap) return;
    refreshTicketBadge();

    const q = (document.querySelector("#dir-ticket-search")?.value || "").trim().toLowerCase();
    const kindFilter = document.querySelector("#dir-ticket-kind")?.value || "all";
    const statusFilter = document.querySelector("#dir-ticket-status")?.value || "all";

    const tickets = StorageService.getTickets().filter(t => {
      const matchesKind = kindFilter === "all" || t.kind === kindFilter;
      const matchesStatus = statusFilter === "all" || t.status === statusFilter;
      const matchesQ = !q ||
        t.ticketRef.toLowerCase().includes(q) ||
        t.name.toLowerCase().includes(q) ||
        t.email.toLowerCase().includes(q) ||
        t.topic.toLowerCase().includes(q) ||
        t.message.toLowerCase().includes(q);
      return matchesKind && matchesStatus && matchesQ;
    });

    wrap.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Ticket Ref</th>
            <th>Type &amp; Topic</th>
            <th>Customer Contact</th>
            <th>Message / Details</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          ${tickets.length === 0 ? `<tr><td colspan="6">No inquiries or service requests match your filters.</td></tr>` : tickets.map(t => `
            <tr>
              <td>
                <span class="invoice-chip">${escapeHTML(t.ticketRef)}</span><br>
                <small style="color:var(--muted);">${escapeHTML(new Date(t.createdAt).toLocaleDateString("en-PH", { month: "short", day: "numeric" }))}</small>
              </td>
              <td>
                <span class="ticket-type-badge ticket-type-${escapeHTML(t.kind)}">${escapeHTML(t.typeLabel)}</span><br>
                <strong style="display:block; margin-top:6px;">${escapeHTML(t.topic)}</strong>
              </td>
              <td>
                <strong>${escapeHTML(t.name)}</strong><br>
                <small style="color:var(--muted);">${escapeHTML(t.email)}</small><br>
                <small style="color:var(--muted);">${escapeHTML(t.phone || "—")}</small>
              </td>
              <td>
                <div class="ticket-message-preview">${escapeHTML(t.message)}</div>
                ${t.directorReply ? `
                  <div class="director-reply-box">
                    <strong>Replied</strong>
                    <span>${escapeHTML(t.directorReply)}</span>
                  </div>
                ` : ""}
              </td>
              <td><span class="status-badge status-${escapeHTML(t.status)}">${escapeHTML(t.status)}</span></td>
              <td>
                <div class="table-actions">
                  <button type="button" class="btn-xs reply-ticket-btn" data-ticket-id="${escapeHTML(t.id)}">Reply / Resolve</button>
                  <button type="button" class="btn-xs danger delete-ticket-btn" data-ticket-id="${escapeHTML(t.id)}">Delete</button>
                </div>
              </td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;

    wrap.querySelectorAll(".reply-ticket-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const t = StorageService.getTickets().find(item => item.id === btn.dataset.ticketId);
        if (!t || !ticketDialog) return;
        document.querySelector("#dir-ticket-id").value = t.id;
        document.querySelector("#dir-ticket-modal-title").textContent = `${t.typeLabel} · ${t.ticketRef}`;
        document.querySelector("#dir-ticket-customer-summary").textContent = `From ${t.name} (${t.email}${t.phone ? ` · ${t.phone}` : ""})`;
        document.querySelector("#dir-ticket-topic-label").textContent = t.topic;
        document.querySelector("#dir-ticket-body-text").textContent = t.message;
        document.querySelector("#dir-ticket-status-select").value = t.status;
        document.querySelector("#dir-ticket-reply-input").value = t.directorReply || "";
        ticketDialog.showModal();
      });
    });

    wrap.querySelectorAll(".delete-ticket-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const target = StorageService.getTickets().find(item => item.id === btn.dataset.ticketId);
        requestDeleteConfirm({
          title: "Delete Concierge Ticket?",
          message: `Remove ticket ${target?.ticketRef || ""}? This inquiry or service record will be permanently removed.`,
          confirmLabel: "Delete Ticket",
          onConfirm: () => {
            const updated = StorageService.getTickets().filter(item => item.id !== btn.dataset.ticketId);
            StorageService.saveTickets(updated);
            renderTicketsTable();
            refreshKPIs();
            showToast(`Ticket ${target?.ticketRef || ""} removed.`, "danger");
          }
        });
      });
    });
  };

  document.querySelector("#dir-ticket-search")?.addEventListener("input", renderTicketsTable);
  document.querySelector("#dir-ticket-kind")?.addEventListener("change", renderTicketsTable);
  document.querySelector("#dir-ticket-status")?.addEventListener("change", renderTicketsTable);
  document.querySelector("#dir-ticket-reset")?.addEventListener("click", () => {
    const s = document.querySelector("#dir-ticket-search");
    const k = document.querySelector("#dir-ticket-kind");
    const st = document.querySelector("#dir-ticket-status");
    if (s) s.value = "";
    if (k) k.value = "all";
    if (st) st.value = "all";
    renderTicketsTable();
  });

  document.querySelector("#close-dir-ticket-modal")?.addEventListener("click", () => ticketDialog?.close());
  ticketForm?.addEventListener("submit", e => {
    e.preventDefault();
    const fd = new FormData(ticketForm);
    const id = String(fd.get("ticketId") || "");
    const all = StorageService.getTickets();
    const target = all.find(item => item.id === id);
    if (target) {
      target.status = String(fd.get("status") || "Open");
      target.directorReply = String(fd.get("directorReply") || "").trim();
      target.updatedAt = new Date().toISOString();
      StorageService.saveTickets(all);
    }
    ticketDialog?.close();
    renderTicketsTable();
    refreshKPIs();
    showToast("Concierge response saved.", "success");
  });

  renderTicketsTable();
  renderBookingsTable();
  renderPackagesTable();
  renderPassengersTable();
  refreshKPIs();
}


// APPLICATION ROUTER & ENTRY POINT
function renderApp() {
  const app = document.querySelector("#app");
  if (!app) return;

  if (!sessionStorage.getItem("cp_t4_active_tab")) {
    StorageService.clearSession();
    sessionStorage.setItem("cp_t4_active_tab", "1");
  }

  const page = document.body.dataset.page || "home";
  const nation = document.body.dataset.nation;
  const session = StorageService.getSession();

  // Route Guard: Director page requires director role
  if (page === "director") {
    if (!session || session.role !== "director") {
      window.location.href = "index.html";
      return;
    }
    app.innerHTML = directorDashboardPage(session);
    initializeThemeAndHeader();
    initializeDirectorInteractions();
    return;
  }

  if (session?.role === "director") {
    window.location.href = "director.html";
    return;
  }

  // Nation page requires an active customer session
  if (page === "nation") {
    if (!session) {
      window.location.href = "index.html";
      return;
    }
    app.innerHTML = nationPage(nation, session);
    initializeThemeAndHeader();
    initializeCustomerInteractions(session);
    return;
  }

  // Home page: show Landing Preview + Auth when logged out, or Customer Portal when logged in
  if (!session) {
    app.innerHTML = landingGatePage();
    initializeThemeAndHeader();
    initializeLandingInteractions();
  } else {
    app.innerHTML = customerHomePage(session);
    initializeThemeAndHeader();
    initializeCustomerInteractions(session);
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", renderApp);
} else {
  renderApp();
}