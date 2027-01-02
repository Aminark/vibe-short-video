const films = [
  {id: "spring", name: "八千岁为春", style: "国风工笔", length: "00:34",
    hook: "你活了八十年。\n这棵树的春天，才过了百分之一。"},
  {id: "abyss", name: "潜入马里亚纳海沟", style: "海洋探索", length: "00:37",
    hook: "拿珠峰当尺子量一量海沟。离海底还有两千多米，那里还有光吗？"},
  {id: "photon", name: "一粒光子的十万年", style: "太阳物理", length: "00:42",
    hook: "从太阳到你，究竟要八分钟，还是十万年？答案取决于你从哪里开始计时。"},
  {id: "first", name: "一棵树的春天", style: "两镜试剪", length: "00:05",
    hook: "同一句旁白，换成大字和两幅画。听到「百分之一」时，看看江城去了哪里。"},
];
const repo = "https://github.com/Aminark/vibe-short-video/blob/main/";
const find = selector => document.querySelector(selector);
const viewer = find("dialog");
const movie = find("video");

for (const film of films) {
  const card = document.createElement("a");
  card.href = "#" + film.id;
  card.innerHTML = `<img alt="" src="gallery/${film.id}.jpg"><span>${film.name}<small>${film.style} · ${film.length}</small></span>`;
  find("#films").append(card);
}

function selectFilm() {
  const film = films.find(item => "#" + item.id === location.hash) || films[0];
  if (viewer.open) viewer.close();
  for (const link of find("#films").children) {
    link.setAttribute("aria-current", String(link.hash === "#" + film.id));
  }
  find("#poster").src = "gallery/" + film.id + ".jpg";
  find("#detail").textContent = [film.style, film.length, "普通话"].join("　/　");
  find("h1").textContent = film.name;
  find("#hook").textContent = film.hook;
  find("#project").href = repo + "examples/" + film.id + "/film.json";
  find("#source").href = repo + "examples/" + (film.id === "first" ? "spring" : film.id) + "/sources.md";
  find("#download").href = film.id + ".mp4";
  document.title = film.name + " · Vibe Short Video";
}

find("#watch").onclick = () => {
  movie.src = find("#download").href;
  viewer.showModal();
  movie.play().catch(() => {}); // Native controls and the file link remain available.
};
find("#close").onclick = () => viewer.close();
viewer.onclick = event => { if (event.target === viewer) viewer.close(); };
viewer.onclose = () => { movie.pause(); movie.removeAttribute("src"); movie.load(); };
window.addEventListener("hashchange", selectFilm);
selectFilm();
