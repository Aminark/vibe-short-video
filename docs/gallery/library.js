const get = selector => document.querySelector(selector);
if (get("#search")) {
  function filter() {
    const query = get("#search").value.trim().toLowerCase();
    const group = get("#group").value;
    let count = 0;
    for (const link of document.querySelectorAll(".film")) {
      const visible = (!group || link.dataset.group === group) &&
        link.textContent.toLowerCase().includes(query);
      link.style.display = visible ? "" : "none";
      if (visible) count++;
    }
    get("#total").textContent = count ? count + " 部" : "未找到，试试其他片名";
  }
  get("#search").oninput = get("#group").onchange = filter;
  filter();
}
const video = get("video");
if (video) {
  const cues = [...document.querySelectorAll("[data-time]")];
  for (const row of cues) {
    row.onclick = () => {
      video.currentTime = Number(row.dataset.time);
      if (video.getBoundingClientRect().top < 0) video.scrollIntoView({block:"center"});
      video.play().catch(() => video.focus());
    };
  }
  video.ontimeupdate = () => {
    for (let i = 0; i < cues.length; i++) {
      const active = video.currentTime >= Number(cues[i].dataset.time) &&
        (i === cues.length - 1 || video.currentTime < Number(cues[i+1].dataset.time));
      cues[i].setAttribute("aria-current", String(active));
    }
  };
}
if (get("#question")) {
  const options = document.querySelectorAll(".choices button");
  for (const choice of options) {
    choice.onclick = () => {
      for (const item of options) item.setAttribute("aria-pressed", String(item === choice));
      const correct = choice.dataset.index === get("#question").dataset.answer;
      get("#result").textContent = correct ? "答对了。看看推导过程。" : "再试一次，或者展开推导找线索。";
      get("#why").open = correct;
    };
  }
}
