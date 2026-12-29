// 飞行模式网页上的几个小动作。不开脚本也能读，这里只管：切换深浅色、导出 PDF、
// 图上的提示、展开和收起折叠的内容、目录跟着滚动。
(() => {
  const root = document.documentElement;

  // 深色和浅色。没有点过就跟着系统走。
  const isDark = () =>
    root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const theme = document.querySelector(".theme");
  if (theme) {
    theme.addEventListener("click", () => {
      const next = isDark() ? "light" : "dark";
      root.dataset.theme = next;
      try {
        localStorage.setItem("theme", next);
      } catch (e) {}
    });
  }

  // 打印之前把折叠的内容都展开，打印完还原。
  const opened = [];
  let title = null;
  addEventListener("beforeprint", () => {
    document.querySelectorAll("article details:not([open])").forEach((d) => {
      d.open = true;
      opened.push(d);
    });
  });
  addEventListener("afterprint", () => {
    opened.splice(0).forEach((d) => (d.open = false));
    if (title !== null) {
      document.title = title;
      title = null;
    }
  });

  // 没有现成的 PDF 时，“导出 PDF”交给浏览器打印。标题先换成文件名，存下来的名字才对。
  document.querySelectorAll("[data-print]").forEach((button) => {
    button.addEventListener("click", () => {
      title = document.title;
      document.title = button.dataset.print;
      print();
    });
  });

  // 折叠的内容多于一处时，给一个全部展开的按钮。
  const folds = [...document.querySelectorAll("article details")];
  const meta = document.querySelector(".meta");
  if (folds.length > 1 && meta) {
    const all = document.createElement("button");
    all.type = "button";
    all.className = "btn quiet";
    const label = () => (all.textContent = folds.every((d) => d.open) ? "收起全部折叠" : "展开全部折叠");
    all.addEventListener("click", () => {
      const open = !folds.every((d) => d.open);
      folds.forEach((d) => (d.open = open));
      label();
    });
    folds.forEach((d) => d.addEventListener("toggle", label));
    label();
    meta.insertBefore(all, meta.querySelector("span"));
  }

  // 图上的提示：鼠标移上去、键盘聚焦、手指点一下都能看到。第一行是数值。
  const tip = document.createElement("div");
  tip.className = "tip";
  tip.setAttribute("role", "status");
  document.body.append(tip);
  let shown = null;
  const show = (el, x, y) => {
    if (shown !== el) {
      tip.replaceChildren();
      el.dataset.tip.split("\n").forEach((line, i) => {
        const row = document.createElement(i ? "span" : "b");
        row.textContent = line;
        tip.append(row);
      });
      shown = el;
    }
    const box = tip.getBoundingClientRect();
    const left = Math.min(Math.max(8, x + 14), innerWidth - box.width - 8);
    const top = y - box.height - 14 < 8 ? y + 18 : y - box.height - 14;
    tip.style.left = left + "px";
    tip.style.top = top + "px";
    tip.classList.add("on");
  };
  const hide = () => {
    tip.classList.remove("on");
    shown = null;
  };
  const marked = (target) => (target instanceof Element ? target.closest("[data-tip]") : null);
  addEventListener("pointermove", (e) => {
    const el = marked(e.target);
    if (el) show(el, e.clientX, e.clientY);
    else if (shown && document.activeElement !== shown) hide();
  });
  addEventListener("pointerdown", (e) => {
    const el = marked(e.target);
    if (el) show(el, e.clientX, e.clientY);
    else hide();
  });
  addEventListener("focusin", (e) => {
    const el = marked(e.target);
    if (!el) return;
    const box = el.getBoundingClientRect();
    show(el, box.left + box.width / 2, box.top);
  });
  addEventListener("focusout", hide);
  addEventListener("scroll", hide, { passive: true });

  // 右边的目录跟着滚动标出现在读到哪一节。
  const links = new Map();
  document.querySelectorAll(".toc a").forEach((a) => {
    const head = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (head) links.set(head, a);
  });
  if (links.size && "IntersectionObserver" in window) {
    const seen = new Set();
    const watch = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
        const first = [...links.keys()].find((h) => seen.has(h));
        if (first) {
          links.forEach((a) => a.classList.remove("on"));
          links.get(first).classList.add("on");
        }
      },
      { rootMargin: "-70px 0px -60% 0px" },
    );
    links.forEach((_, head) => watch.observe(head));
  }
})();
