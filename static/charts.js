/* Native SVG charts rendered in the browser from Flask-supplied SQL aggregates.
   No external CDN, API key, or chart library required. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const ink = '#17312e', muted = '#5b6f6a', grid = '#dbe4de';
  const green = ['#11543f','#377e57','#77a76c','#b4cc88','#d6e4ac'];
  const svgNode = (tag, attrs = {}, text = null) => {
    const el = document.createElementNS(NS, tag);
    for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, String(value));
    if (text !== null) el.textContent = String(text);
    return el;
  };
  const short = value => Number(value).toLocaleString(undefined, {maximumFractionDigits: 1});
  const precise = value => (Number(value) / 1000).toLocaleString(undefined, {maximumFractionDigits: 3});
  function buildSvg(container, width, height, title) {
    const svg = svgNode('svg', {viewBox: `0 0 ${width} ${height}`, role: 'img',
      'aria-label': title, class: 'client-chart'});
    svg.append(svgNode('title', {}, title));
    container.replaceChildren(svg);
    container.classList.add('chart-ready');
    return svg;
  }
  function horizontal(container, data, title) {
    if (!Array.isArray(data) || !data.length) return;
    const width = 690, left = 175, right = 66, top = 24, step = 43;
    const height = top + data.length * step + 45, plot = width - left - right;
    const maxKg = Math.max(...data.map(row => Number(row.kg) || 0), 1);
    const svg = buildSvg(container, width, height, title);
    for (let i = 0; i <= 4; i++) {
      const x = left + plot * i / 4;
      svg.append(svgNode('line', {x1:x,y1:top-6,x2:x,y2:height-37,stroke:grid}));
      svg.append(svgNode('text', {x,y:height-17,'text-anchor':'middle',fill:muted,'font-size':12}, short(maxKg/1000*i/4)));
    }
    for (const [i, row] of data.entries()) {
      const y = top + i*step + 7, kg = Math.max(0,Number(row.kg)||0);
      svg.append(svgNode('text', {x:left-12,y:y+17,'text-anchor':'end',fill:ink,'font-size':13},row.label));
      const rect = svgNode('rect', {x:left,y,width:Math.max(0,plot*kg/maxKg),height:24,rx:3,fill:green[i%green.length],tabindex:0,
        'aria-label':`${row.label}: ${precise(kg)} tonnes CO2 equivalent`});
      rect.append(svgNode('title', {}, `${row.label}: ${precise(kg)} t CO₂e`));
      svg.append(rect);
      svg.append(svgNode('text', {x:width-2,y:y+17,'text-anchor':'end',fill:ink,'font-size':12},short(kg/1000)));
    }
  }
  function grouped(container, data, title) {
    if (!data?.years?.length || !data?.categories?.length) return;
    const categories = data.categories, years = data.years;
    const width = Math.max(750, categories.length*145+110), height = 370;
    const left=80,right=25,top=60,bottom=105,plotW=width-left-right,plotH=height-top-bottom;
    const maxima = categories.flatMap(c => c.values).filter(v => v !== null).map(Number);
    const maxKg=Math.max(1,...maxima);
    const svg = buildSvg(container,width,height,title);
    for(let i=0;i<=4;i++){
      const y=top+plotH-i*plotH/4;
      svg.append(svgNode('line',{x1:left,y1:y,x2:width-right,y2:y,stroke:grid}));
      svg.append(svgNode('text',{x:left-8,y:y+4,'text-anchor':'end',fill:muted,'font-size':12},short(maxKg/1000*i/4)));
    }
    svg.append(svgNode('text',{x:14,y:height/2,transform:`rotate(-90 14 ${height/2})`,fill:muted,'font-size':12,'text-anchor':'middle'},'Emissions (t CO₂e)'));
    const groupW=plotW/categories.length,barW=Math.min(27,groupW*.75/years.length);
    categories.forEach((c,i)=>{
      const center=left+(i+.5)*groupW;
      const labelWords=String(c.name).split(' '), text=svgNode('text',{x:center,y:height-bottom+23,'text-anchor':'middle',fill:ink,'font-size':12});
      // Split long labels without inserting HTML.
      if(c.name.length>17 && labelWords.length>1){
        const mid=Math.ceil(labelWords.length/2);
        text.append(svgNode('tspan',{x:center,dy:0},labelWords.slice(0,mid).join(' ')));
        text.append(svgNode('tspan',{x:center,dy:15},labelWords.slice(mid).join(' ')));
      } else text.textContent=c.name;
      svg.append(text);
      c.values.forEach((val,j)=>{
        if(val===null) return; // Missing observation is not zero.
        const kg=Math.max(0,Number(val)||0), h=plotH*kg/maxKg;
        const x=center+(j-(years.length-1)/2)*barW-barW*.45;
        const rect=svgNode('rect',{x,y:top+plotH-h,width:barW*.9,height:h,fill:years[j].color||green[j%green.length],rx:2,tabindex:0,
          'aria-label':`${c.name}, ${years[j].year}: ${precise(kg)} tonnes CO2 equivalent`});
        rect.append(svgNode('title',{},`${c.name} · ${years[j].year}: ${precise(kg)} t CO₂e`));
        svg.append(rect);
      });
    });
    const legendY=22,space=110,offset=Math.max(left,(width-years.length*space)/2);
    years.forEach((year,i)=>{
      const x=offset+i*space;
      svg.append(svgNode('rect',{x,y:legendY,width:13,height:13,fill:year.color||green[i%green.length]}));
      svg.append(svgNode('text',{x:x+20,y:legendY+11,fill:ink,'font-size':12},year.year));
    });
  }
  for(const container of document.querySelectorAll('[data-chart]')){
    try{
      if(container.dataset.chart==='horizontal') horizontal(container,JSON.parse(container.dataset.points),container.dataset.title||'Emissions chart');
      if(container.dataset.chart==='grouped') grouped(container,JSON.parse(container.dataset.comparison),container.dataset.title||'Comparison');
    } catch(error) {
      console.error('Chart rendering failed', error);
      container.textContent='Chart unavailable. The numeric values remain available below.';
    }
  }
})();
