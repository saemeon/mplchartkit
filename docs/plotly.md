# Plotly gallery

The kit draws with matplotlib, and `to_plotly` turns the figures into interactive ones:

```python
mck.to_plotly(fig).show()
```

It uses [matplotlylib](https://github.com/plotly/matplotlylib) of the plotly team as far as possible, and adds what the charts of the kit need and matplotlylib does not do yet.

Here is each chart of the [gallery](auto_examples/index.rst) twice: with matplotlib on the left, and exported on the right. A note says what the export gets wrong.

```{raw} html
<style>
.pair { display: flex; flex-wrap: wrap; gap: 1rem; align-items: flex-start; }
.pair > * { flex: 1 1 240px; min-width: 0; max-width: 100%; }
.pair img { background: white; }
.note { border-left: 3px solid #d9822b; padding-left: .6rem; }
.fine { border-left: 3px solid #3a9c5a; padding-left: .6rem; }
</style>
<p id="tally"></p>
<div id="charts"></div>
<script src="_static/plotly.min.js"></script>
<script src="_static/plotly_charts.js"></script>
<script>
const add = (parent, tag, set = {}) =>
  parent.appendChild(Object.assign(document.createElement(tag), set));
const all = SECTIONS.flatMap(section => section.charts);
const fine = all.filter(chart => !chart.note).length;
document.getElementById("tally").textContent =
  `${fine} of ${all.length} charts come through without a visible fault.`;
// a chart is drawn when it comes into view
const seen = new IntersectionObserver(entries => {
  for (const {isIntersecting, target} of entries) {
    if (!isIntersecting) continue;
    seen.unobserve(target);
    const {data, layout} = target.chart.figure;
    const scale = Math.min(1, target.clientWidth / layout.width);
    target.style.height = `${layout.height * scale}px`;
    const inner = add(target, "div");
    inner.style.cssText = `transform:scale(${scale});transform-origin:0 0;width:${layout.width}px`;
    Plotly.newPlot(inner, data, layout, {displaylogo: false});
  }
}, {rootMargin: "400px"});
for (const section of SECTIONS) {
  add(document.getElementById("charts"), "h2", {textContent: section.title});
  for (const chart of section.charts) {
    const [folder, file] = chart.name.split("/");
    const heading = add(document.getElementById("charts"), "h3");
    add(heading, "a", {textContent: chart.title, href: `auto_examples/${chart.name}.html`});
    add(document.getElementById("charts"), "p", {
      className: chart.note ? "note" : "fine", textContent: chart.note || "No visible fault."});
    const pair = add(document.getElementById("charts"), "div", {className: "pair"});
    add(pair, "img", {src: `_images/sphx_glr_${file}_001.png`, alt: chart.title, loading: "lazy", className: "dark-light"});
    const plot = add(pair, "div", {chart});
    plot.style.minHeight = "250px";
    seen.observe(plot);
  }
}
</script>
```
