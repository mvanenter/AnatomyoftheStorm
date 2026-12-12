'use strict';
const by = id => document.getElementById(id);
const palette = {34:'#45e6eb',50:'#e7ac61',64:'#ff806b'};
async function json(name) {
  const response = await fetch(name);
  if (!response.ok) throw new Error(name + ' returned HTTP ' + response.status);
  return response.json();
}
function chart(container, points, key, title, color, active) {
  const values = points.map(f => f.properties[key]);
  const times = points.map(f => Date.parse(f.properties.utc));
  const good = values.filter(Number.isFinite);
  const lo = Math.min(...good), hi = Math.max(...good);
  const x = i => 43 + 276 * (times[i]-times[0])/(times.at(-1)-times[0]);
  const y = value => 83 - 57*(value-lo)/Math.max(hi-lo,1);
  let path = '';
  values.forEach((v,i) => { if (Number.isFinite(v)) path += (i && Number.isFinite(values[i-1])?'L':'M')+x(i)+','+y(v); });
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns,'svg');
  svg.setAttribute('viewBox','0 0 328 108');
  svg.setAttribute('role','img'); svg.setAttribute('aria-label',title);
  svg.innerHTML = '<text x="43" y="13">'+title+'</text><path d="M43,26V83H319" fill="none" stroke="#56717b"/>'+
    '<text x="3" y="30">'+hi+'</text><text x="3" y="87">'+lo+'</text>'+
    '<text x="43" y="100">Nov '+new Date(times[0]).getUTCDate()+'</text><text x="278" y="100">Nov '+new Date(times.at(-1)).getUTCDate()+'</text>'+
    '<path d="'+path+'" fill="none" stroke="'+color+'" stroke-width="2"/>'+
    (Number.isFinite(values[active]) ? '<circle cx="'+x(active)+'" cy="'+y(values[active])+'" r="4" fill="'+color+'"/>' : '');
  container.append(svg);
}
async function start() {
  const [track, wind, countries, results] = await Promise.all(
    ['track.geojson','footprints.geojson','countries.geojson','results.json'].map(json));
  const fixes = track.features;
  const map = L.map('map',{attributionControl:true,crs:L.CRS.EPSG4326}).setView([13,132],4);
  map.attributionControl.setPrefix(false).addAttribution('Natural Earth · NOAA NCEI / JTWC');
  L.geoJSON(countries,{style:{weight:1,color:'#84968d',fillColor:'#51645b',fillOpacity:.55}}).addTo(map);
  const path = L.polyline(fixes.map(f => f.geometry.coordinates.slice().reverse()),{
    weight:2,color:'#f4e8d2',dashArray:'5 7'}).addTo(map);
  map.fitBounds(path.getBounds(),{padding:[24,24]});
  const marker = L.circleMarker([0,0],{radius:7,color:'#061821',weight:2,fillColor:'#ff806b',fillOpacity:1}).addTo(map);
  const footprints = L.geoJSON(null,{style:f=>({weight:1.6,color:palette[f.properties.wind_kt],fillOpacity:.18})}).addTo(map);
  const range = by('time');
  range.max = fixes.length-1;
  let timer;
  const checks = [...document.querySelectorAll('fieldset input')];
  function draw() {
    const index = Number(range.value), fix = fixes[index], p = fix.properties;
    marker.setLatLng(fix.geometry.coordinates.slice().reverse()).bringToFront();
    by('stamp').textContent = p.utc.replace('T',' ').replace('Z',' UTC');
    const thresholds = new Set(checks.filter(el=>el.checked).map(el=>Number(el.value)));
    const shapes = wind.features.filter(f=>f.properties.utc===p.utc && thresholds.has(f.properties.wind_kt));
    footprints.clearLayers().addData(shapes);
    marker.bringToFront();
    by('coverage').textContent = shapes.length ? shapes.map(f=>f.properties.wind_kt+' kt: '+f.properties.known_quadrants+'/4 radii archived').join(' · ') : 'No positive radii displayed for this fix and selection.';
    const charts = by('charts'); charts.replaceChildren();
    chart(charts,fixes,'wind_kt','Sustained wind (kt)',palette[34],index);
    chart(charts,fixes,'pressure_hpa','Central pressure (hPa)',palette[64],index);
    by('intensity').textContent = (p.wind_kt ?? 'Unavailable')+' kt · '+(p.pressure_hpa ?? 'Unavailable')+' hPa'+(p.ri_24h===true?' · ≥30 kt in 24 hours':'');
  }
  range.addEventListener('input',draw);
  checks.forEach(el=>el.addEventListener('change',draw));
  by('play').addEventListener('click',()=>{
    if (timer) {clearInterval(timer);timer=null;by('play').textContent='Play';return;}
    by('play').textContent='Pause';
    timer=setInterval(()=>{range.value=(Number(range.value)+1)%fixes.length;draw();},550);
  });
  function metrics(id, entries) {
    const dl = document.createElement('dl');
    for (const [name,value] of entries) {
      const term=document.createElement('dt'), amount=document.createElement('dd');
      term.textContent=name; amount.textContent=value; dl.append(term,amount);
    }
    by(id).append(dl);
  }
  if (results.exposure) {
    metrics('exposure',results.exposure.map(({scenario,estimated_people})=>[
      scenario.replaceAll('_',' '),Math.round(estimated_people).toLocaleString()]));
    by('exposure').append('WorldPop 2013 estimates. Scenarios overlap and cannot be added.');
  } else { by('exposure').textContent='WorldPop exposure results are pending.'; }
  if (results.rain) {
    metrics('rain',[['Domain maximum accumulation',results.rain.domain_max_total_mm.toFixed(1)+' mm'],
      ['Domain maximum rolling 24-hour rain',results.rain.domain_max_24h_mm.toFixed(1)+' mm']]);
    if (results.rain_overlay) {
      L.control.layers(null,{'IMERG maximum 24-hour rain':L.imageOverlay('rain_max24.png',results.rain_overlay,{opacity:.65})}).addTo(map);
      by('rain').append('Rainfall layer ranges from transparent cyan at 0 mm to coral at 400 mm and above.');
    }
  } else { by('rain').textContent='IMERG results require authenticated granules.'; }
  range.value=fixes.findIndex(f=>f.properties.wind_kt===results.track.peak_wind_kt);
  draw();
}
start().catch(error => {by('status').textContent='Could not load project data. '+error.message;});


