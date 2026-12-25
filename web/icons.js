const icons={
 overview:'<rect x="3" y="3" width="7" height="7" rx="1.6"/><rect x="14" y="3" width="7" height="7" rx="1.6"/><rect x="3" y="14" width="7" height="7" rx="1.6"/><rect x="14" y="14" width="7" height="7" rx="1.6"/>',
 fan:'<circle cx="12" cy="12" r="2.1"/>'+[0,90,180,270].map(a=>`<path transform="rotate(${a} 12 12)" d="M10 11C4 6 10 1 15 3Q18 5 14 7L12 10"/>`).join(''),
 lamp:'<path d="M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9Zm0 3h6m-5 2h4"/>',
 ac:'<path d="M12 2v20m-3-18 3 3 3-3M9 20l3-3 3 3M3.34 7l17.32 10M3 10.5l4.7-1L6.5 5M17.5 19l-1.2-4.5 4.7-1M3.34 17 20.66 7M3 13.5l4.7 1L6.5 19m11-14-1.2 4.5 4.7 1"/>',
 charts:'<path d="M3 3v16q0 2 2 2h16M8 16v-5m5 5V5m5 11V8"/>',
 weather:'<path d="M6 12A4.5 4.5 0 1 1 14 8M10 1v1M1 10h1m1-7 1.5 1.5M17 3l-1 1M7 21a4 4 0 1 1 .8-8 5.8 5.8 0 0 1 11.2 1 3.5 3.5 0 1 1 0 7Z"/>',
 log:'<path d="M3 11a9 9 0 1 1 2 7M3 5v6h5m4-4v6l3 2"/>',
 settings:'<circle cx="12" cy="12" r="3"/><path d="M10 2h4l.7 2.6 2.5 1.5L20 5.5l2 3.4-2 2V14l2 1.5-2 3.3-2.7-.7-2.6 1.5L14 22h-4l-.7-2.4-2.6-1.5-2.7.7-2-3.3L4 14v-3L2 9l2-3.5 2.8.6 2.5-1.5Z"/>',
 temp:'<path d="M9 13V5a3 3 0 0 1 6 0v8a5 5 0 1 1-6 0ZM12 9v8"/><circle cx="12" cy="17" r="1"/>',
 hum:'<path d="M12 2Q5 10 5 14a7 7 0 1 0 14 0Q19 10 12 2ZM9 15q0 2 2 2"/>',
 bolt:'<path d="M14 2 4 14h7l-1 8 10-13h-7Z"/>',
 power:'<path d="M12 2v10M7 5a9 9 0 1 0 10 0"/>',
 calendar:'<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 10h18"/>',
 bell:'<path d="M12 3a7 7 0 0 1 7 7q0 4 2 6 1 2-2 2H5q-3 0-2-2 2-2 2-6a7 7 0 0 1 7-7ZM10 21q2 2 4 0"/>',
 menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',
 down:'<path d="M6 9l6 6 6-6"/>',right:'<path d="M9 6l6 6-6 6"/>',
 plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>',
 sun:'<circle cx="12" cy="12" r="5"/>'+Array.from({length:8},(_,i)=>`<path transform="rotate(${45*i} 12 12)" d="M12 1v2"/>`).join(''),
 wind:'<path d="M3 8h9a3 3 0 1 0-3-3M2 12h17a3 3 0 1 0-3-3M5 16h7a3 3 0 1 1-3 3"/>',
 download:'<path d="M12 2v13m-5-5 5 5 5-5M3 15v5h18v-5"/>',
 chip:'<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3"/><rect x="9" y="9" width="6" height="6" rx="1"/>',
 time:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>'
}
function icon(id,size=20){
 return `<svg aria-hidden="true" viewBox="0 0 24 24" width="${size}" height="${size}" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" fill="none">${icons[id]}</svg>`
}
Object.assign(icons,{
 moon:'<path d="M20.8 14A9 9 0 0 1 10 3.2 9 9 0 1 0 20.8 14Z"/>',
 pin:'<path d="M12 22S4 14 4 9a8 8 0 1 1 16 0c0 5-8 13-8 13Z"/><circle cx="12" cy="9" r="3"/>',
 refresh:'<path d="M20 4v6h-6M4 20v-6h6M4 9a8.5 8.5 0 0 1 16-1M20 15a8.5 8.5 0 0 1-16 1"/>',
 rain:'<path d="M5 14a4 4 0 0 1 1-8 6 6 0 0 1 11.5 1A4 4 0 0 1 19 15M9 13l-2 4m7-4-4 8m8-4-2 4"/>',
 left:'<path d="m15 6-6 6 6 6"/>'
})
