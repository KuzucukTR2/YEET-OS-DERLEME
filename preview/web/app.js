(() => {
  const MODE_LABELS = {
    ultra: "⚡ ULTRA TURBO",
    game: "🎮 OYUN & MAX FPS",
    dev: "💻 YAZILIM & DERLEME",
    cyber: "🛡️ SİBER KALKAN",
    eco: "🔋 EKO PİL",
  };

  let zCounter = 60;
  let storeApps = [];
  let activeStoreCat = "Tümü";
  const installedIds = new Set(["nmap", "wireshark", "keepassxc", "vlc", "libreoffice", "docker"]);

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function toast(msg) {
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    $("#toast-container").appendChild(el);
    setTimeout(() => el.remove(), 3400);
  }

  // --- Boot Splash Sequence ---
  function runBootAnimation() {
    const splash = $("#boot-splash");
    const fill = $("#boot-fill");
    const status = $("#boot-status");
    splash.classList.remove("done");
    fill.style.width = "0%";

    const steps = [
      [25, "XanMod 6.12-x64v3 Ultra Çekirdek yükleniyor..."],
      [55, "ZRAM (ZSTD %50) & TCP BBR + FQ etkinleştiriliyor..."],
      [82, "UFW Güvenlik Duvarı, AppArmor & DNS-over-TLS doğrulanıyor..."],
      [100, "KDE Plasma 6 Wayland (YEET Obsidian) başlatıldı."],
    ];
    let idx = 0;
    const timer = setInterval(() => {
      if (idx >= steps.length) {
        clearInterval(timer);
        setTimeout(() => splash.classList.add("done"), 320);
        return;
      }
      const [pct, text] = steps[idx++];
      fill.style.width = pct + "%";
      status.textContent = text;
    }, 340);

    $("#skip-boot").onclick = () => {
      clearInterval(timer);
      splash.classList.add("done");
    };
  }

  // --- Clock ---
  function updateClock() {
    const now = new Date();
    $("#tray-clock").textContent = now.toLocaleTimeString("tr-TR", {
      hour: "2-digit",
      minute: "2-digit",
    });
  }
  updateClock();
  setInterval(updateClock, 10000);

  // --- Window Management & Dragging ---
  function focusWindow(win) {
    $$(".os-window").forEach((w) => w.classList.remove("focused"));
    win.classList.remove("hidden");
    win.classList.add("focused");
    win.style.zIndex = ++zCounter;
    const title = win.querySelector(".win-title")?.textContent?.trim() || "YEET OS";
    $("#active-window-title").textContent = title;

    $$(".dock-item").forEach((d) => {
      d.classList.toggle("active", d.dataset.open === win.id);
    });
  }

  function openWindow(id) {
    const win = document.getElementById(id);
    if (!win) return;
    focusWindow(win);
    $("#launcher-menu").classList.add("hidden");
    if (id === "win-terminal" && !$("#term-output").dataset.booted) {
      $("#term-output").dataset.booted = "1";
      sendTerminalCmd("yeetfetch");
    }
  }

  $$("[data-open]").forEach((btn) => {
    btn.addEventListener("click", () => openWindow(btn.dataset.open));
  });

  $$("[data-close]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const win = document.getElementById(btn.dataset.close);
      if (win) win.classList.add("hidden");
    });
  });

  $$(".os-window").forEach((win) => {
    win.addEventListener("mousedown", () => focusWindow(win));
  });

  $$("[data-drag]").forEach((bar) => {
    bar.addEventListener("mousedown", (e) => {
      if (e.target.closest("button")) return;
      const win = document.getElementById(bar.dataset.drag);
      if (!win) return;
      focusWindow(win);
      const startX = e.clientX;
      const startY = e.clientY;
      const origLeft = win.offsetLeft;
      const origTop = win.offsetTop;

      function onMove(ev) {
        const nx = Math.max(8, Math.min(window.innerWidth - 120, origLeft + (ev.clientX - startX)));
        const ny = Math.max(58, Math.min(window.innerHeight - 90, origTop + (ev.clientY - startY)));
        win.style.left = nx + "px";
        win.style.top = ny + "px";
      }
      function onUp() {
        window.removeEventListener("mousemove", onMove);
        window.removeEventListener("mouseup", onUp);
      }
      window.addEventListener("mousemove", onMove);
      window.addEventListener("mouseup", onUp);
    });
  });

  $("#btn-launcher").addEventListener("click", (e) => {
    e.stopPropagation();
    $("#launcher-menu").classList.toggle("hidden");
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest("#launcher-menu") && !e.target.closest("#btn-launcher")) {
      $("#launcher-menu").classList.add("hidden");
    }
  });
  $("#top-mode-pill").addEventListener("click", () => openWindow("win-control"));
  $("#tray-shield").addEventListener("click", () => openWindow("win-cyber"));
  $("#btn-replay-boot").addEventListener("click", () => {
    $("#launcher-menu").classList.add("hidden");
    runBootAnimation();
  });

  // --- API Hydration ---
  function applyModeUI(mode) {
    document.body.dataset.mode = mode;
    $("#top-mode-text").textContent = MODE_LABELS[mode] || mode.toUpperCase();
    $$(".mode-card").forEach((c) => {
      c.classList.toggle("active", c.dataset.modePick === mode);
    });
    $("#stat-latency").textContent =
      mode === "game" ? "0.25 ms" : mode === "ultra" ? "0.40 ms" : mode === "eco" ? "1.10 ms" : "0.55 ms";
  }

  async function refreshSystem() {
    try {
      const res = await fetch("/api/system");
      const data = await res.json();
      if (data.status?.mode) applyModeUI(data.status.mode);
      if (data.fetch?.memory) $("#stat-mem").textContent = data.fetch.memory;
    } catch (err) {
      console.error(err);
    }
  }

  async function switchMode(mode) {
    try {
      const res = await fetch("/api/mode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode }),
      });
      const data = await res.json();
      applyModeUI(mode);
      const lines = [
        `⚡ Mod Aktif: ${data.name || mode}`,
        data.desc || "",
        "",
        ...(data.applied || []).map((x) => `✓ ${x}`),
      ];
      $("#control-output").textContent = lines.join("\n");
      toast(`YEET Turbo: ${data.name || mode} aktif!`);
    } catch (err) {
      toast("Mod değiştirilemedi: " + err.message);
    }
  }

  $$("[data-mode-pick]").forEach((btn) => {
    btn.addEventListener("click", () => switchMode(btn.dataset.modePick));
  });

  $("#btn-run-clean").addEventListener("click", async () => {
    const res = await fetch("/api/clean", { method: "POST" });
    const data = await res.json();
    $("#control-output").textContent =
      "🧹 YEET Sistem Temizliği:\n" +
      (data.actions || []).map((a) => `✓ ${a.cmd}`).join("\n");
    toast("Sistem önbelleği temizlendi!");
  });

  async function loadGamingCheck() {
    const res = await fetch("/api/gaming-check");
    const data = await res.json();
    const ul = $("#gaming-checklist");
    ul.innerHTML = "";
    (data.items || []).forEach((item) => {
      const li = document.createElement("li");
      li.innerHTML = `<span>${item.name}</span><span class="check-ok">${item.ready ? "✓ " : "✗ "}${item.detail}</span>`;
      ul.appendChild(li);
    });
  }

  async function loadSecAudit(notify = false) {
    const res = await fetch("/api/sec-audit");
    const data = await res.json();
    const score = data.score ?? 100;
    $("#cyber-score-val").textContent = score;
    $("#tray-sec-score").textContent = `${score}/100`;
    const ul = $("#sec-checklist");
    ul.innerHTML = "";
    (data.checks || []).forEach((c) => {
      const li = document.createElement("li");
      li.innerHTML = `<span>${c.name}</span><span class="check-ok">${c.passed ? "✓" : "✗"} ${c.detail}</span>`;
      ul.appendChild(li);
    });
    if (notify) toast(`🛡️ Siber Güvenlik Denetimi Tamamlandı: ${score}/100`);
  }
  $("#btn-run-audit").addEventListener("click", () => loadSecAudit(true));

  // --- YEET Mağaza ---
  function renderStore() {
    const q = ($("#store-search").value || "").trim().toLowerCase();
    const grid = $("#store-grid");
    grid.innerHTML = "";
    storeApps
      .filter((app) => activeStoreCat === "Tümü" || app.cat === activeStoreCat)
      .filter((app) => !q || (app.name + " " + app.desc + " " + app.pkg).toLowerCase().includes(q))
      .forEach((app) => {
        const isInst = installedIds.has(app.id);
        const card = document.createElement("div");
        card.className = "app-card";
        card.innerHTML = `
          <div>
            <strong>${app.name}</strong>
            <small>${app.desc}</small>
            <div class="app-meta">${app.cat.toUpperCase()} • ${app.method.toUpperCase()}: ${app.pkg}</div>
          </div>
          <button class="install-btn ${isInst ? "installed" : ""}">${isInst ? "✓ Kurulu" : "Kur"}</button>
        `;
        card.querySelector("button").addEventListener("click", () => {
          if (installedIds.has(app.id)) {
            toast(`${app.name} zaten sistemde hazır.`);
            return;
          }
          installedIds.add(app.id);
          renderStore();
          toast(`🛒 ${app.name} (${app.method}: ${app.pkg}) kuruldu!`);
        });
        grid.appendChild(card);
      });
  }

  async function loadStore() {
    const res = await fetch("/api/store");
    const data = await res.json();
    storeApps = Array.isArray(data.apps) ? data.apps : [];
    renderStore();
  }

  $("#store-search").addEventListener("input", renderStore);
  $$("#store-cats .cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$("#store-cats .cat-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeStoreCat = btn.dataset.cat;
      renderStore();
    });
  });

  $$("[data-bundle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cat = btn.dataset.bundle;
      let count = 0;
      storeApps.filter((a) => a.cat === cat).forEach((a) => {
        if (!installedIds.has(a.id)) {
          installedIds.add(a.id);
          count++;
        }
      });
      renderStore();
      toast(`⚡ ${cat} Paketi hazır! (${count} yeni uygulama eklendi)`);
    });
  });

  // --- Konsole Terminal ---
  async function sendTerminalCmd(cmd) {
    const outBox = $("#term-output");
    if (cmd.trim() === "clear") {
      outBox.textContent = "";
      return;
    }
    outBox.textContent += `⚡ yeet@yeetos ~ ❯ ${cmd}\n`;
    const res = await fetch("/api/terminal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cmd }),
    });
    const data = await res.json();
    if (data.clear) {
      outBox.textContent = "";
    } else if (data.output) {
      outBox.textContent += data.output + "\n\n";
    }
    outBox.scrollTop = outBox.scrollHeight;
    if (data.refresh_state) refreshSystem();
  }

  $("#term-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const inp = $("#term-input");
    const cmd = inp.value.trim();
    if (!cmd) return;
    inp.value = "";
    sendTerminalCmd(cmd);
  });

  $$("[data-term]").forEach((btn) => {
    btn.addEventListener("click", () => sendTerminalCmd(btn.dataset.term));
  });

  // --- ISO Blueprint ---
  async function loadIsoBlueprint() {
    const res = await fetch("/api/iso-blueprint");
    const bp = await res.json();
    $("#iso-summary").textContent = `${bp.base} • ${bp.kernel} • ${bp.total_core_packages}+ çekirdek paket`;
    const ul = $("#iso-pkg-lists");
    ul.innerHTML = "";
    (bp.package_lists || []).forEach((pl) => {
      const li = document.createElement("li");
      li.innerHTML = `<span>${pl.file}</span><span class="check-ok">${pl.count} paket</span>`;
      ul.appendChild(li);
    });
  }

  // Initialize everything
  runBootAnimation();
  refreshSystem();
  loadGamingCheck();
  loadSecAudit(false);
  loadStore();
  loadIsoBlueprint();
})();
