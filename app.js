const lightbox=document.querySelector('#lightbox');document.querySelectorAll('[data-zoom]').forEach(b=>b.addEventListener('click',()=>{document.querySelector('#lightbox-image').src=b.dataset.zoom;document.querySelector('#lightbox-image').alt=b.querySelector('img').alt;lightbox.showModal()}));document.querySelector('#close-lightbox').addEventListener('click',()=>lightbox.close());lightbox.addEventListener('click',e=>{if(e.target===lightbox)lightbox.close()});
const observer=new IntersectionObserver(entries=>{entries.forEach(e=>{if(e.isIntersecting){document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+e.target.id))}})},{rootMargin:'-15% 0px -60% 0px'});document.querySelectorAll('section[id]').forEach(s=>observer.observe(s));

const fewshot = window.CORE_EXPERIMENTS.fewshot;
const plotMethods = [
  { name: 'CORE++', color: '#2f5cff', width: 3.5 },
  { name: 'CORE (Qwen)', color: '#0f766e', width: 2 },
  { name: 'CORE (Gemma)', color: '#b7791f', width: 2 },
  { name: 'HAMMER', color: '#8795a9', width: 2 }
];
function renderFewshot(index) {
  const benchmark = fewshot.benchmarks[index];
  const offset = 1 + index * 5;
  const rows = fewshot.rows.map(row => [row[0], ...row.slice(offset, offset + 5)]);
  const maxima = Array.from({ length: 5 }, (_, column) => Math.max(...rows.map(row => row[column + 1])));
  const headers = ['Method', ...benchmark.sizes.map(String), 'Avg.'];
  document.querySelector('#fewshot-table').innerHTML = '<div class="table-scroll"><table><caption class="sr-only">' + benchmark.name + ' few-sample detection accuracy (%)</caption><thead><tr>' + headers.map(h => '<th scope="col">' + h + '</th>').join('') + '</tr></thead><tbody>' + rows.map(row => '<tr class="' + (row[0] === 'CORE++' ? 'highlight' : '') + '"><th scope="row">' + row[0] + '</th>' + row.slice(1).map((value, column) => '<td class="' + (value === maxima[column] ? 'best' : '') + '">' + value.toFixed(1) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>';
  const left = 58, right = 770, top = 28, bottom = 278;
  const minSize = benchmark.sizes[0], maxSize = benchmark.sizes[3];
  const x = size => left + (size - minSize) / (maxSize - minSize) * (right - left);
  const y = accuracy => bottom - (accuracy - 35) / 60 * (bottom - top);
  let svg = '<svg viewBox="0 0 800 330" role="img" aria-label="' + benchmark.name + ': detection accuracy versus adaptation samples, comparing CORE++, CORE Qwen, CORE Gemma, and HAMMER"><text class="chart-axis-title" x="58" y="15">Accuracy (%)</text>';
  for (let tick = 40; tick <= 90; tick += 10) {
    svg += '<line class="chart-grid" x1="' + left + '" x2="' + right + '" y1="' + y(tick) + '" y2="' + y(tick) + '"/><text class="chart-tick" x="46" y="' + (y(tick) + 4) + '" text-anchor="end">' + tick + '</text>';
  }
  benchmark.sizes.forEach(size => { svg += '<text class="chart-tick" x="' + x(size) + '" y="302" text-anchor="middle">' + size + '</text>'; });
  svg += '<text class="chart-axis-title" x="414" y="326" text-anchor="middle">Adaptation samples</text>';
  plotMethods.forEach(method => {
    const row = rows.find(row => row[0] === method.name);
    const points = benchmark.sizes.map((size, column) => x(size) + ',' + y(row[column + 1])).join(' ');
    svg += '<polyline points="' + points + '" fill="none" stroke="' + method.color + '" stroke-width="' + method.width + '" stroke-linejoin="round"/>';
    benchmark.sizes.forEach((size, column) => {
      svg += '<circle cx="' + x(size) + '" cy="' + y(row[column + 1]) + '" r="4" fill="white" stroke="' + method.color + '" stroke-width="2"><title>' + method.name + ': ' + row[column + 1].toFixed(1) + '% with ' + size + ' samples</title></circle>';
    });
  });
  svg += '</svg><div class="chart-legend">' + plotMethods.map(method => '<span><i style="background:' + method.color + '"></i>' + method.name + '</span>').join('') + '</div>';
  document.querySelector('#fewshot-chart').innerHTML = svg;
  document.querySelector('#fewshot-chart-caption').textContent = benchmark.name + ' detection accuracy vs. adaptation samples. Selected comparison curves; the table includes all 14 methods.';
  document.querySelectorAll('[data-benchmark]').forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.benchmark) === index)));
}
const benchmarkButtons = Array.from(document.querySelectorAll('[data-benchmark]'));
benchmarkButtons.forEach((button, index) => {
  button.addEventListener('click', () => renderFewshot(index));
  button.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const next = event.key === 'Home' ? 0 : event.key === 'End' ? benchmarkButtons.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + benchmarkButtons.length) % benchmarkButtons.length;
    benchmarkButtons[next].focus();
    renderFewshot(next);
  });
});
renderFewshot(0);
