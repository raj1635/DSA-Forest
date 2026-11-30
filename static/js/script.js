// Mobile navigation
const navToggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("nav");
if (navToggle && nav) {
  navToggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(open));
  });
}

// Bookmark toggle (saved in SQLite through POST /bookmarks/<id>)
const bookmarkBtn = document.getElementById("bookmark-btn");
if (bookmarkBtn) {
  bookmarkBtn.addEventListener("click", async () => {
    bookmarkBtn.disabled = true;
    try {
      const res = await fetch(bookmarkBtn.dataset.url, { method: "POST" });
      if (!res.ok) throw new Error("Request failed");
      const data = await res.json();
      bookmarkBtn.dataset.bookmarked = String(data.bookmarked);
      bookmarkBtn.textContent = data.bookmarked ? "Remove bookmark" : "Bookmark";
    } catch (err) {
      bookmarkBtn.textContent = "Could not save. Try again.";
    } finally {
      bookmarkBtn.disabled = false;
    }
  });
}

// Firefly particles behind every page
(() => {
  const canvas = document.getElementById("fireflies");
  if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ctx = canvas.getContext("2d");
  let flies = [], W = 0, H = 0;
  const resize = () => {
    const dpr = window.devicePixelRatio || 1;
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const count = Math.min(70, Math.round((W * H) / 22000));
    flies = Array.from({ length: count }, () => ({
      x: Math.random() * W, y: Math.random() * H,
      r: Math.random() * 1.8 + 0.6, vx: (Math.random() - 0.5) * 0.3, vy: -Math.random() * 0.35 - 0.05,
      phase: Math.random() * Math.PI * 2, hue: Math.random() < 0.6 ? 150 : 195,
    }));
  };
  const draw = (t) => {
    ctx.clearRect(0, 0, W, H);
    for (const f of flies) {
      f.x += f.vx + Math.sin(t / 1500 + f.phase) * 0.15; f.y += f.vy;
      if (f.y < -10) { f.y = H + 10; f.x = Math.random() * W; }
      if (f.x < -10) f.x = W + 10; else if (f.x > W + 10) f.x = -10;
      const a = 0.35 + 0.45 * Math.sin(t / 600 + f.phase) ** 2;
      const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * 6);
      g.addColorStop(0, `hsla(${f.hue}, 85%, 65%, ${a})`);
      g.addColorStop(1, `hsla(${f.hue}, 85%, 65%, 0)`);
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r * 6, 0, Math.PI * 2); ctx.fill();
    }
    requestAnimationFrame(draw);
  };
  resize();
  window.addEventListener("resize", resize);
  requestAnimationFrame(draw);
})();
