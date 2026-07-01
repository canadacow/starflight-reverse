// Deterministic JS port of the engine's full-res planet surface generator
// (src/emul/fract.cpp: GetFullResPlanetData / FRACT_NEWCONTOUR). Produces the
// PLANET_WIDTH x PLANET_HEIGHT (2304x960) height map byte-for-byte identical
// to the C++ (validated against planet_extract.exe fullres dumps).
//
// Pipeline per 61x101 contour tile (38x10 tiles):
//   MERCATOR(48x24 native) -> MERC>CONANCHOR (4x3 anchors, sphere-wrapped)
//   -> CONANCHOR midpoints (HOR/VER/CNT1/CNT2, signed averages)
//   -> CONANCHOR>CONTOUR (anchors every 12x20 cells; sets X0'/Y0')
//   -> 5x5 FRACT-REGION midpoint-displacement fractal, seeded deterministically
//      from the absolute planet coordinate + GLOBALSEED (XYANCHOR), so every
//      tile is independent and the whole surface is a pure function of seed.
const SFFract = (function(){
'use strict';
const PLANET_W=2304, PLANET_H=960;
const MW=48, MH=24;             // MERCATOR
const AW=9,  AH=7;              // CONANCHOR
const CW=61, CH=101;            // CONTOUR tile
const USABLE_W=38, USABLE_H=10;
const FNULL=0x80;
// FRACTALIZE reads ratio1 from 0xe35e (=CONTOUR_RATIO_2) and ratio2 from
// 0xe360 (=CONTOUR_RATIO_1): NEWSTD is std*20882/32767 (decreasing).
const NUM=20882, DEN=32767, CSCALE=20;

function generate(nativeInt8, seed, opts){
  const GLOBALSEED = seed & 0xFFFF;
  // MERCATOR with the engine's row flip: merc row j <- native row (23-j).
  const merc = new Int8Array(MW*MH);
  for(let r=0;r<MH;r++)
    for(let i=0;i<MW;i++) merc[(MH-1-r)*MW+i] = nativeInt8[r*MW+i];
  const anch = new Int8Array(AW*AH);
  const cont = new Uint8Array(CW*CH);
  let SEED=0, X0=0, Y0=0;

  // ---- 16-bit exact RRND (SEED = SEED*0x7abd + 0x1b0f) ----
  function rrnd(lo, range){
    SEED = ((Math.imul(SEED,0x7abd)&0xFFFF) + 0x1b0f) & 0xFFFF;
    const bx = (range - lo) & 0xFFFF;
    return (Math.floor(SEED*bx/65536) + lo) & 0xFFFF;
  }

  // ---- MERCATOR read with SWRAP (sphere wrap) + the engine's rowTable quirk:
  // wrapped rows 24/25 hit zeroed memory -> row offset 0 (row 0). ----
  function mercRead(x,y){
    let ax=y, cx=x;
    if(ax<0){ ax=-(ax+1); cx+=MW>>1; }
    else if(ax>=MH){ ax=MH-ax+MH+1; cx+=MW>>1; }
    if(cx<0) cx+=MW; else if(cx>=MW) cx-=MW;
    const off = (ax<MH) ? ax*MW : 0;
    return merc[off+cx];
  }

  // ---- CONANCHOR midpoint fill (signed averages; SIGNEXTEND is on) ----
  function avMid(x1,y1,x2,y2){
    const avg = (anch[y1*AW+x1] + anch[y2*AW+x2]) >> 1;
    anch[((y1+y2)>>1)*AW + ((x1+x2)>>1)] = avg;
  }
  function anchorPhase(XCON,YCON){
    const x2=Math.floor(XCON/0x30), y2=Math.floor(YCON/0x28);
    for(let i=0;i<4;i++) for(let j=0;j<3;j++)
      anch[(i*2)*AW + j*4] = mercRead(j+x2, y2+i);
    for(let i=0;i<4;i++) for(let j=0;j<2;j++){        // HOR
      avMid(j*4, i*2, j*4+4, i*2);
      avMid(j*4, i*2, j*4+2, i*2);
      avMid((j+1)*4, i*2, (j+1)*4-2, i*2);
    }
    for(let i=0;i<3;i++) for(let j=0;j<3;j++)          // VER
      avMid(j*4, i*2, j*4, i*2+2);
    for(let i=0;i<3;i++) for(let j=0;j<2;j++)          // CNT1
      avMid(j*4, i*2+1, j*4+4, i*2+1);
    for(let i=0;i<3;i++) for(let j=0;j<4;j++)          // CNT2
      avMid(j*2+1, i*2, j*2+1, i*2+2);
    // CONANCHOR>CONTOUR: copy 6x6 anchors onto the 12x20 contour grid and set
    // the absolute origin X0'/Y0' used by the deterministic displacement.
    const a1=Math.floor((XCON%0x30)/0xC), b1=Math.floor((YCON%0x28)/0x14);
    X0=((Math.floor(XCON/0x30)*0x30) + a1*0xC) & 0xFFFF;
    Y0=((Math.floor(YCON/0x28)*0x28) + b1*0x14) & 0xFFFF;
    for(let i=0;i<6;i++) for(let j=0;j<6;j++)
      cont[(i*0x14)*CW + j*0xC] = anch[(b1+i)*AW + (a1+j)] & 0xFF;
  }

  // ---- CONTOUR cell access (sign-extended reads; first-write-wins) ----
  function rc(x,y){ return (cont[y*CW+x]<<24)>>24; }
  function store(x,y,v){ const i=y*CW+x; if(cont[i]===FNULL) cont[i]=v&0xFF; }

  // ---- deterministic displacement (XYANCHOR): seed from absolute coords ----
  function displacement(x,y,std){
    x=(x+X0)&0xFFFF; y=(y+Y0)&0xFFFF;
    if(y&0x8000){ y=(-(y+1))&0xFFFF; x=(x+0x480)&0xFFFF; }
    else if(y>=0x3c0){ y=(0x3c0-y+0x3c0+1)&0xFFFF; x=(x+0x480)&0xFFFF; }
    SEED=y; const r1=rrnd(1,0xFFFF);
    SEED=x; const r2=rrnd(1,0xFFFF);
    SEED=(r2^GLOBALSEED^r1)&0xFFFF;
    return rrnd((-std)&0xFFFF, std&0xFFFF);
  }
  function cpl(d, b){                       // C+LIMIT: int16 sum clamped to +-127
    const a=(d<<16)>>16;
    let s=((a+b)<<16)>>16;
    return s<-127?-127:(s>127?127:s);
  }

  // ---- the midpoint-displacement fractal (exact recursion order) ----
  function fractal(xll,yll,xur,yur,std){
    const dx=(xur-xll-1)>0, dy=(yur-yll-1)>0;
    if(!dx && !dy) return;
    const xm=(xll+xur)>>1, ym=(yll+yur)>>1;
    if(dy){                                  // EDGES: vertical midpoints
      if(xll===0) yshift(xll);
      yshift(xur);
    }
    if(dx){                                  // EDGES: horizontal midpoints
      if(yll===0) xshift(yll);
      xshift(yur);
    }
    if(dx&&dy){                              // CENTER
      const sum=((rc(xm,yll)+rc(xm,yur)+rc(xll,ym)+rc(xur,ym))<<16>>16)>>2;
      store(xm,ym, cpl(displacement(xm,ym,std), sum));
    }
    let ns=Math.floor(std*NUM/DEN); if(ns<=0) ns=1;   // NEWSTD
    fractal(xll,yll,xm,ym,ns); fractal(xm,yll,xur,ym,ns);
    fractal(xll,ym,xm,yur,ns); fractal(xm,ym,xur,yur,ns);

    function xshift(ty){
      const avg=((rc(xll,ty)+rc(xur,ty))<<16>>16)>>1;
      const bx=((xll+xur)<<16>>16)>>1;
      store(xm,ty, cpl(displacement(bx,ty,std), avg));
    }
    function yshift(tx){
      const avg=((rc(tx,yll)+rc(tx,yur))<<16>>16)>>1;
      const bx=((yll+yur)<<16>>16)>>1;
      store(tx,ym, cpl(displacement(tx,bx,std), avg));
    }
  }

  function newContour(XCON,YCON){
    cont.fill(FNULL);
    anchorPhase(XCON,YCON);
    for(let i=0;i<5;i++) for(let j=0;j<5;j++){         // FRACT_CONTOUR 5x5
      const sx=j*12, sy=i*20;
      if(cont[(sy+1)*CW+sx+1]===FNULL && cont[(sy+19)*CW+sx+11]===FNULL)
        fractal(sx,sy,sx+12,sy+20,CSCALE);
    }
  }

  // ---- assemble the full-res image (same crop/flip as GetFullResPlanetData) --
  const img=new Uint8Array(PLANET_W*PLANET_H);
  const y0=(opts&&opts.rowFrom)||0, y1=(opts&&opts.rowTo!==undefined)?opts.rowTo:USABLE_H;
  for(let yat=y0; yat<y1; yat++){
    for(let xat=0; xat<USABLE_W; xat++){
      newContour(xat*61, yat*101);
      for(let y=0;y<CH;y++){
        const iy=965 - yat*101 - y;
        if(iy<0||iy>=PLANET_H) continue;
        const row=iy*PLANET_W, xbase=xat*61-7;
        for(let x=0;x<CW;x++){
          const ix=xbase+x;
          if(ix>=0&&ix<PLANET_W) img[row+ix]=cont[y*CW+x];
        }
      }
    }
  }
  return img;
}

// Generate a band of tile-rows into a caller-provided image (for chunked,
// non-blocking generation in the browser).
function generateInto(img, nativeInt8, seed, yat){
  const part=generate(nativeInt8, seed, {rowFrom:yat, rowTo:yat+1});
  const lo=Math.max(0, 965-yat*101-100), hi=Math.min(PLANET_H-1, 965-yat*101);
  for(let iy=lo; iy<=hi; iy++)
    img.set(part.subarray(iy*PLANET_W,(iy+1)*PLANET_W), iy*PLANET_W);
}

return { generate, generateInto, PLANET_W, PLANET_H, USABLE_H };
})();
if (typeof module!=='undefined') module.exports = SFFract;
