(() => {
  const holder = document.querySelector("#experiment");
  holder.innerHTML = `<h2>把快门拨慢一点</h2>
    <div class="shutter"><img src="../../gallery/shutter-road.jpg" alt="固定机位下的汽车尾灯">
      <i aria-hidden="true"></i></div>
    <label>曝光时间 <input type="range" min="50" max="500" step="5" value="250"></label>
    <output></output>
    <p>车速保持每秒 600 像素。这里测的是 1080 像素宽的原始画面，光晕不计入长度。</p>`;
  const knob = holder.querySelector("input");
  function paint() {
    const seconds = knob.valueAsNumber / 1000;
    const length = Math.round(600 * seconds);
    holder.querySelector("i").style.width = length / 1080 * 100 + "%";
    holder.querySelector("output").textContent = seconds + " 秒 × 600 = " + length + " 像素";
    knob.setAttribute("aria-valuetext", seconds + " 秒");
  }
  knob.oninput = paint;
  paint();
})();
