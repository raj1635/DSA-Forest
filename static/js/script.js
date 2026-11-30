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