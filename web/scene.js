// Phong cảnh được vẽ bằng SVG. Cửa sổ đổi màu cùng đèn trong phòng.
function landscape(){
 const pine=(x,y,h,c)=>`<g transform="translate(${x} ${y}) scale(${h/100})" fill="${c}"><path d="M-2 0v-21L-25-18l13-19-9 3 12-20-7 3 10-20-5 3L0-100l11 32-5-3 10 20-7-3 12 20-9-3 13 19-23-3V0Z"/></g>`;
 const forest=(n,x,y,h,c)=>Array.from({length:n},(_,i)=>pine(x+i*13,y+7*Math.sin(i*4),h*(.72+.35*Math.sin(i*8.12)),c)).join('');
 const slats=(x,y,w,h,n)=>Array.from({length:n},(_,i)=>`<path d="M${x+i*w/n} ${y}v${h}" stroke="#392755" stroke-opacity=".26" stroke-width="1.8"/>`).join('');
 return `<svg class="scene" viewBox="0 0 720 230" preserveAspectRatio="none" aria-hidden="true">
 <defs>
 <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#aaaafc"/><stop offset=".48" stop-color="#e6c7f9"/><stop offset=".78" stop-color="#ffdcc5"/></linearGradient>
 <linearGradient id="fade"><stop stop-color="#eeedff"/><stop offset=".17" stop-color="#eeedff" stop-opacity=".93"/><stop offset=".49" stop-color="#eeedff" stop-opacity="0"/></linearGradient>
 <linearGradient id="roof" x2=".25" y2="1"><stop stop-color="#635fa7"/><stop offset="1" stop-color="#323171"/></linearGradient>
 <linearGradient id="wall" x2="1" y2=".4"><stop stop-color="#fff1eb"/><stop offset="1" stop-color="#d5c1eb"/></linearGradient>
 <linearGradient id="glass" x2=".3" y2="1"><stop stop-color="#ffc37c"/><stop offset=".55" stop-color="#ffebaf"/><stop offset="1" stop-color="#feaf75"/></linearGradient>
 <linearGradient id="bank" x2="1" y2="0"><stop stop-color="#998be2"/><stop offset="1" stop-color="#5250ae"/></linearGradient>
 <radialGradient id="haze"><stop stop-color="#fff9d3"/><stop offset="1" stop-color="#ffd0c1" stop-opacity="0"/></radialGradient>
 </defs>
 <path fill="url(#sky)" d="M0 0H720V230H0Z"/>
 <circle cx="281" cy="99" r="132" fill="url(#haze)"/><circle cx="281" cy="99" r="33" fill="#fff9dd"/>
 <g class="stars" fill="white">${Array.from({length:52},(_,i)=>`<circle cx="${(i*97)%720}" cy="${(i*53)%96}" r="${.6+i%3*.38}" opacity="${.34+i%5*.14}"/>`).join('')}</g>
 <g fill="#fff" opacity=".53" class="clouds"><path d="M101 64h138q-6-7-20-7-7-14-21-9-30-33-52 0-15-6-23 10-16-1-22 6M495 39h99q-5-4-19-5-6-9-14-6-18-26-38 1-11-3-16 6ZM602 78h148V53q-29-17-50 3-14-6-24 7-22-5-32 8Z"/><rect x="220" y="70" width="47" height="2" rx="1"/><rect x="551" y="44" width="59" height="2" rx="1"/></g>
 <g stroke="#6760ae" stroke-width="2" stroke-linecap="round" fill="none"><path d="M308 49q7-1 11 5 3-8 12-9M344 30q5 0 8 4 3-6 9-6M351 62q4 0 6 3 2-5 8-5"/></g>
 <path fill="#c2b2ee" d="M0 92L99 76 148 102 192 89 276 139 359 93 377 101 436 66 536 127 633 66 664 80 720 43V230H0Z"/>
 <path fill="#a39be6" d="M0 118L165 97 236 145 296 123 364 147 487 89 550 127 611 110 636 117 720 76V230H0Z"/>
 <path fill="#9089da" d="M0 151Q102 111 211 150T394 152L546 166 720 120V230H0Z"/>
 ${forest(16,176,182,41,'#9089da')}${forest(13,555,163,56,'#837ad3')}
 <path fill="#726cc5" d="M0 191Q142 133 267 179T483 167L720 142V230H0Z"/>
 ${forest(8,274,197,58,'#746cc5')}${forest(8,605,185,83,'#6860bd')}
 ${pine(357,194,106,'#5b55ae')}${pine(331,201,81,'#665fc1')}${pine(621,198,114,'#5750a6')}${pine(660,198,147,'#484195')}${pine(695,198,109,'#514ba0')}
 <path fill="url(#bank)" d="M0 219Q188 207 340 188T720 177V230H0Z"/>
 <g stroke-linejoin="round">
 <path fill="#484475" d="M526 83V41h21v49Z"/><path fill="#8371a3" d="M526 41h7v41h-7Z"/><path fill="#332f61" d="M523 39h27v6h-27Z"/>
 <path fill="#756ab0" d="M428 59L598 103V187L434 201Z"/>
 <path fill="url(#roof)" d="M430 42L558 57 610 112 488 107Z"/>
 ${Array.from({length:12},(_,i)=>`<path stroke="#9c93dc" stroke-width=".8" opacity=".48" d="M${441+i*10.1} ${44+i*1.17}l${57-i*.54} ${62-i*.84}"/>`).join('')}
 <path d="M491 104L610 110v6l-119-4Z" fill="#30295c"/>
 <path fill="url(#wall)" d="M373 105L430 47 490 105V198H373Z"/>
 <path d="M373 118L430 59 490 118v-14L430 46 373 104Z" fill="#bc9cca"/>
 <path d="M361 113L430 41 501 112" fill="none" stroke="#342e67" stroke-width="10"/><path d="M358 110L430 36 503 110" fill="none" stroke="#fff2ef" stroke-width="4"/>
 <path class="lit" fill="url(#glass)" stroke="#433566" stroke-width="5" d="M402 122V99L430 71 459 99V122Z"/>
 <path stroke="#554068" stroke-width="3.5" d="M430 73v49m-15-35v35m30-35v35m-43-22h57"/>
 <path fill="#514473" d="M495 116l97 3v26l-97-2Z"/><path class="lit" fill="url(#glass)" d="M502 119l81 2v19l-81-1Z"/><path d="M519 118v23m22-23v23m23-23v23" stroke="#4a3c6a" stroke-width="4"/>
 <path fill="#896690" d="M490 148l113-3v43l-113 10Z"/>${slats(494,149,105,40,25)}
 <path d="M361 142L489 141 618 145 601 137 491 131 375 132Z" fill="#4e477e"/>
 <path d="M360 141h130l128 3v8l-128-1H360Z" fill="#342e63"/><path d="M360 141h130" stroke="#ffeae8" stroke-width="4"/>
 <path fill="#805575" d="M439 151h35v46h-35Z"/>${slats(442,152,32,46,8)}
 <path fill="#fbe4c8" d="M465 171h2v12h-2Z"/>
 <g class="lit" fill="url(#glass)" stroke="#433566" stroke-width="4"><path d="M382 156h47v32h-47Z"/><path d="M506 157h78v25l-78 5Z"/></g>
 <path stroke="#503863" stroke-width="3" d="M398 156v32m15-32v32m-31-20h47m93-12v29m20-29v28m20-28v26"/>
 <path d="M368 195h126l114-9v6l-114 10H368Z" fill="#42376c"/><path d="M433 194h47v4h-47Zm-6 6h58v4h-58Z" fill="#f9d1cc"/>
 </g>
 <path fill="#d0abe1" d="M426 204h59q-5 5-57 10t11 16H321q-1-12 86-20Z"/>
 <path fill="#474398" d="M498 205q7-24 29-17 7-19 27-8 8-8 18-3 25-17 39 0 16-13 30-2 43-16 79-14v69H471Z"/>
 <path fill="#51499e" d="M197 230q0-23 19-25 14-23 35-13 24-18 42 3 20-9 31 2 12-21 34-13 16-19 35 0 24-2 26 17Z"/>
 <path fill="#36337c" d="M527 230q12-22 46-20 33-20 52-9 16-25 41-17 23-17 54-13v59Z"/>
 ${pine(713,222,187,'#373179')}${pine(284,225,71,'#524ca6')}
 <path fill="url(#fade)" d="M0 0h720v230H0Z"/></svg>`
}

function deviceArt(id){
 const repeat=(n,markup)=>Array.from({length:n},(_,i)=>`<g transform="rotate(${360*i/n})">${markup}</g>`).join('')
 const art={
 fan:`<ellipse cx="96" cy="162" rx="57" ry="7" fill="url(#shadow)"/>
 <g transform="translate(90 0)">
 <ellipse cy="154" rx="43" ry="10" fill="#9b9fc1"/>
 <ellipse cy="151" rx="43" ry="10" fill="url(#shell)"/>
 <path d="M-21 152Q-11 143-13 102H13Q10 144 21 152Q0 159-21 152" fill="url(#post)"/>
 <g transform="translate(0 68)">
 <circle r="64" fill="url(#post)"/><circle r="60" fill="#dee1f3" stroke="#9c9ebe" stroke-width="2"/>
 <circle r="54" fill="#f4f4fe" stroke="#fff" stroke-width="6"/>
 <g class="rotor">${repeat(5,'<path d="M-8-7C-34-41-3-67 27-45C40-35 23-15 5-6Z" fill="url(#blade)" stroke="#7163d8" stroke-width=".75"/><path d="M-8-8Q-28-64 27-45Q-3-55-8-8" fill="#dcd5ff"/>')}</g>
 <g fill="none" stroke="#fff" stroke-width="1.6" opacity=".76">
 ${repeat(36,'<path d="M0-13Q-7-38 0-58"/>')}<circle r="42"/><circle r="25"/></g>
 <circle r="58" fill="none" stroke="#fff" stroke-width="3"/>
 <circle cy="1.5" r="16" fill="#8484ab"/><circle r="16" fill="url(#shell)"/><circle r="11" fill="url(#post)"/>
 </g></g>`,
 lamp:`<ellipse cx="90" cy="161" rx="36" ry="6" fill="url(#shadow)"/>
 <g transform="rotate(14 90 85)">
 <circle class="glow" cx="90" cy="60" r="88" fill="url(#halo)"/>
 <path d="M75 138Q90 160 105 138" fill="#505164"/>
 <rect x="69" y="107" width="42" height="36" rx="10" fill="url(#silver)"/>
 ${[116,124,132].map(y=>`<rect transform="rotate(-5 90 ${y})" x="67" y="${y}" width="46" height="7" rx="3.5" fill="url(#silver)" stroke="#636477" stroke-width=".8"/>`).join('')}
 <path class="envelope" d="M68 115Q67 99 54 86A49 49 0 1 1 126 86Q113 99 112 115Q90 120 68 115" fill="url(#bulb)" stroke="#f7b336" stroke-width="1.4"/>
 <path d="M52 54Q54 26 80 22" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>
 <path class="filament" d="M81 113L72 65Q88 73 90 62Q93 74 108 65L99 113" fill="none" stroke="#ffac29" stroke-width="4"/>
 <path d="M81 113L72 65Q88 73 90 62Q93 74 108 65L99 113" fill="none" stroke="#fffefa" stroke-width="2"/>
 </g>`,
 ac:`<g transform="translate(0 19)">
 <rect x="8" y="14" rx="9" width="168" height="70" fill="#636885" opacity=".15" filter="url(#blur)"/>
 <rect x="6" y="8" width="169" height="69" rx="10" fill="url(#post)" stroke="#c0c6d7"/>
 <rect x="14" y="51" width="151" height="24" rx="4" fill="#39455c"/>
 <path d="M16 65H164L162 69H18Z" fill="#94a9c2"/>
 <path d="M15 70H165L161 74H19Z" fill="#b9c9d8"/>
 <path d="M6 17Q6 7 18 7H161Q174 7 174 19L169 58Q168 61 163 61H16Q10 61 10 56Z" fill="url(#shell)" stroke="#c4c9db"/>
 <path d="M13 15H168" stroke="white" stroke-width="2"/>
 <rect x="80" y="35" width="19" height="3" rx="1.5" fill="#b2bad1"/>
 <text x="139" y="45" font-size="12" fill="#5683b7" id="acScreen" font-weight="700"></text>
 <rect class="flap" x="14" y="61" width="151" height="15" fill="url(#shell)" rx="2"/>
 <g class="breeze" stroke="url(#air)" fill="none" stroke-linecap="round" stroke-width="4">
 ${[0,1,2,3,4].map((i)=>`<path d="M${36+i*27} 83q-9 9-1 19t-2 ${i%2?14:22}" style="animation-delay:${-.35*i}s"/>`).join('')}</g>
 </g>`};
 return `<svg aria-hidden="true" class="art" viewBox="0 0 180 170">${art[id]}</svg>`
}
function paints(){
 return `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
 <filter id="blur"><feGaussianBlur stdDeviation="4"/></filter>
 <linearGradient id="post"><stop stop-color="#a5aaca"/><stop offset=".26" stop-color="#fff"/><stop offset=".5" stop-color="#edf0fc"/><stop offset="1" stop-color="#999ebf"/></linearGradient>
 <linearGradient id="shell" x2=".15" y2="1"><stop stop-color="#eeeff9"/><stop offset=".37" stop-color="white"/><stop offset=".87" stop-color="#e5e9f6"/><stop offset="1" stop-color="#c8ccdc"/></linearGradient>
 <linearGradient id="blade" x2=".8" y2=".8"><stop stop-color="#c1b8ff"/><stop offset=".6" stop-color="#9587fc"/><stop offset="1" stop-color="#5946cb"/></linearGradient>
 <linearGradient id="silver"><stop stop-color="#777689"/><stop offset=".33" stop-color="#eeeefa"/><stop offset=".75" stop-color="#9a99a6"/><stop offset="1" stop-color="#56566c"/></linearGradient>
 <linearGradient id="air" x2="0" y2="1"><stop stop-color="#45adff"/><stop offset="1" stop-color="#b0eaff"/></linearGradient>
 <radialGradient id="shadow"><stop stop-color="#273263" stop-opacity=".35"/><stop offset="1" stop-color="#7881a9" stop-opacity="0"/></radialGradient>
 <radialGradient id="halo"><stop stop-color="#fff493"/><stop offset=".6" stop-color="#ffdf62" stop-opacity=".52"/><stop offset="1" stop-color="#ffda60" stop-opacity="0"/></radialGradient>
 <radialGradient id="bulb" cx=".4" cy=".37" r=".68"><stop stop-color="#fffef1"/><stop offset=".57" stop-color="#ffed89"/><stop offset=".82" stop-color="#ffcd44"/><stop offset="1" stop-color="#ffa021"/></radialGradient>
 </defs></svg>`
}
