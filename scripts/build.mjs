import {buildArt,blackhole,save} from './art.mjs';
await buildArt();
const weeks=Array.from({length:53},(_,w)=>Array.from({length:7},(_,d)=>({contributionCount:(w*13+d*7)%11<4?0:(w+d*3)%16})));
await save('black-hole.svg',blackhole(weeks,{demo:true}));
console.log('Created five SVG assets. Black-hole calendar is explicitly labeled as demo data.');
