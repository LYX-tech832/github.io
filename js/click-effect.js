/**
 * 🌸 点击特效 - 治愈系爱心/星星飘散
 * ovoxin的博客
 */
(function () {
  "use strict";

  // 可爱 emoji 池
  var emojis = ["💕", "✨", "🌸", "⭐", "🦋", "💫", "🎀", "🌷", "🍀", "💗", "☁️", "🫧", "💖", "🌟", "🧸", "🍰"];

  // 马卡龙配色
  var colors = [
    "#ffb7c5", "#ff9eb5", "#ffd4b8", "#ffc8a0",
    "#b5e8d5", "#a0dcc8", "#d5c6e0", "#c8b8d5",
    "#fff3b8", "#ffe8a0", "#ffccd5", "#ffb3c6"
  ];

  // 注入样式
  function injectStyles() {
    if (document.getElementById("click-effect-style")) return;
    var style = document.createElement("style");
    style.id = "click-effect-style";
    style.textContent =
      ".click-spark { position: fixed; pointer-events: none; z-index: 99999; font-size: 24px; " +
      "animation: spark-fly 1s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards; " +
      "user-select: none; -webkit-user-select: none; }" +
      "@keyframes spark-fly { " +
      "0% { opacity: 1; transform: translate(0, 0) scale(0.3) rotate(0deg); } " +
      "30% { opacity: 1; transform: translate(var(--dx), var(--dy)) scale(1.2) rotate(var(--dr)); } " +
      "100% { opacity: 0; transform: translate(var(--dx2), var(--dy2)) scale(0.5) rotate(var(--dr2)); } }";
    document.head.appendChild(style);
  }

  // 创建一个点击火花
  function spawnSpark(x, y) {
    var el = document.createElement("span");
    el.className = "click-spark";
    el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
    el.style.left = x + "px";
    el.style.top = y + "px";
    el.style.fontSize = (20 + Math.random() * 22) + "px";
    el.style.color = colors[Math.floor(Math.random() * colors.length)];

    // 随机飘动方向和距离
    var angle = Math.random() * Math.PI * 2;
    var dist = 40 + Math.random() * 80;
    var dx = Math.cos(angle) * dist;
    var dy = Math.sin(angle) * dist - 40 - Math.random() * 60; // 偏上

    el.style.setProperty("--dx", dx + "px");
    el.style.setProperty("--dy", dy + "px");
    el.style.setProperty("--dx2", (dx * 1.5) + "px");
    el.style.setProperty("--dy2", (dy * 1.8) + "px");
    el.style.setProperty("--dr", (Math.random() * 60 - 30) + "deg");
    el.style.setProperty("--dr2", (Math.random() * 120 - 60) + "deg");

    document.body.appendChild(el);

    // 动画结束后移除
    el.addEventListener("animationend", function () {
      if (el.parentNode) el.parentNode.removeChild(el);
    });
  }

  // 点击事件
  function onClick(e) {
    // 忽略代码块、输入框等
    var tag = e.target.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || tag === "BUTTON") return;
    if (e.target.closest("pre") || e.target.closest("code")) return;

    spawnSpark(e.clientX, e.clientY);
  }

  // 触摸事件（移动端）
  function onTouch(e) {
    var touch = e.changedTouches[0];
    if (!touch) return;
    spawnSpark(touch.clientX, touch.clientY);
  }

  // 初始化
  function init() {
    injectStyles();
    document.addEventListener("click", onClick, { passive: true });
    document.addEventListener("touchend", onTouch, { passive: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
