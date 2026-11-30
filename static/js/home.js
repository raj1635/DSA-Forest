(() => {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Typing effect cycling through topics
  const typed = document.getElementById("typed");
  if (typed && !reduceMotion) {
    const words = typed.dataset.words.split("|").filter(Boolean);
    let w = 0, c = words[0].length, deleting = true;
    const tick = () => {
      const word = words[w];
      c += deleting ? -1 : 1;
      typed.textContent = word.slice(0, c);
      let delay = deleting ? 45 : 90;
      if (!deleting && c === word.length) { deleting = true; delay = 1600; }
      else if (deleting && c === 0) { deleting = false; w = (w + 1) % words.length; delay = 300; }
      setTimeout(tick, delay);
    };
    setTimeout(tick, 1600);
  }

  // Count-up stats
  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = Number(el.dataset.count) || 0, suffix = el.dataset.suffix || "";
    if (reduceMotion || target === 0) { el.textContent = target + suffix; return; }
    const start = performance.now(), dur = 1200;
    const step = (now) => {
      const p = Math.min((now - start) / dur, 1);
      el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3))) + suffix;
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });

  // Inorder traversal highlight on the tree
  const nodes = [...document.querySelectorAll(".dsa-tree .node")];
  const trace = document.getElementById("trace");
  const inorder = [7, 3, 8, 1, 4, 0, 9, 5, 2, 6, 10];
  if (nodes.length && trace && reduceMotion) {
    nodes.forEach((n) => n.classList.add("visited"));
    trace.textContent = inorder.map((i) => nodes[i].textContent.trim()).join(" → ");
  } else if (nodes.length && trace) {
    let k = 0;
    const visit = () => {
      if (k === 0) { trace.textContent = ""; nodes.forEach((n) => n.classList.remove("visited", "current")); }
      const n = nodes[inorder[k]];
      nodes.forEach((m) => m.classList.remove("current"));
      n.classList.add("visited", "current");
      trace.textContent += (k ? " → " : "") + n.textContent.trim();
      k = (k + 1) % inorder.length;
      setTimeout(visit, k === 0 ? 2200 : 650);
    };
    setTimeout(visit, 2400);
  }

  // Reveal sections on scroll
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }), { threshold: 0.12 });
    reveals.forEach((r) => io.observe(r));
  } else {
    reveals.forEach((r) => r.classList.add("in"));
  }
})();
