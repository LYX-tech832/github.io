/**
 * 🌸 治愈系主题 - 装饰动效
 * ovoxin的博客
 */
(function() {
  'use strict';

  // ===== 1. 给文章卡片添加随机装饰 emoji =====
  function addCardDecorations() {
    const emojis = ['🌸', '💕', '✨', '🦋', '🌷', '🍀', '⭐', '💫', '☁️', '🎀', '🐣', '🍰'];
    const cards = document.querySelectorAll('.recent-post-info');
    cards.forEach(function(card) {
      if (!card.querySelector('.cute-decor')) {
        const decor = document.createElement('span');
        decor.className = 'cute-decor';
        decor.textContent = emojis[Math.floor(Math.random() * emojis.length)];
        decor.style.cssText = 'position:absolute;top:14px;right:18px;font-size:1.8em;animation:float-heart 3s ease-in-out infinite;pointer-events:none;opacity:0.7;';
        card.appendChild(decor);
      }
    });
  }

  // ===== 2. 页脚小装饰 =====
  function addFooterDecor() {
    const footer = document.getElementById('footer-wrap');
    if (footer && !footer.querySelector('.footer-cute')) {
      const div = document.createElement('div');
      div.className = 'footer-cute';
      div.style.cssText = 'text-align:center;margin-top:12px;font-size:1.2em;letter-spacing:6px;opacity:0.6;';
      div.textContent = '🌸 🦋 ✨ 🍀 💕';
      footer.appendChild(div);
    }
  }

  // ===== 3. 侧边栏添加装饰 =====
  function addSidebarDecor() {
    const authorInfo = document.querySelector('#aside-content .author-info__description');
    if (authorInfo && !authorInfo.querySelector('.sidebar-charms')) {
      const span = document.createElement('span');
      span.className = 'sidebar-charms';
      span.style.cssText = 'display:block;margin-top:10px;text-align:center;font-size:0.9em;';
      span.innerHTML = '🌸 今天也是美好的一天 ✨';
      authorInfo.parentNode.appendChild(span);
    }
  }

  // ===== 4. 初始化 =====
  function init() {
    addCardDecorations();
    addFooterDecor();
    addSidebarDecor();
  }

  // 等DOM加载完
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  // Pjax 后重新装饰（Butterfly用pjax）
  document.addEventListener('pjax:complete', function() {
    setTimeout(init, 100);
  });
})();
