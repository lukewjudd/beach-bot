// Sun and shade: where the sun is at a time, and which cells of a surface model are in shadow. The surface is the top of
// everything the LiDAR hit (ground, trees, buildings: bot/scripts/build_clovelly_depth.py), in a fine 1 m grid over the
// spot and a coarser one for the hills and houses round it. Each cell sends a ray towards the sun and is in shade if
// anything along it stands higher than the ray (the shadow casting ShadeMap and UMEP do). Trees are drawn as solid,
// so their shade is a little darker and fuller than the dappled real thing.

export interface SurfaceLayer {
  box: [number, number, number, number]; // west, south, east, north in MGA zone 56 (EPSG:7856), metres
  cell: number;
  w: number;
  h: number;
  step: number; // metres a step
  top: string; // base64 uint8 heights above AHD in steps, row by row from the north-west corner
}

export interface Surface {
  fine: SurfaceLayer;
  coarse: SurfaceLayer;
}

interface Layer {
  west: number;
  north: number;
  cell: number;
  w: number;
  h: number;
  top: Float32Array;
}

const decode = (b64: string) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
const layer = (l: SurfaceLayer): Layer => ({
  west: l.box[0],
  north: l.box[3],
  cell: l.cell,
  w: l.w,
  h: l.h,
  top: Float32Array.from(decode(l.top), (q) => q * l.step),
});

const RAD = Math.PI / 180;

// The sun's height and bearing (degrees, clockwise from north) at a UTC time: the low-precision solar position from
// the Astronomical Almanac, good to about a hundredth of a degree, far finer than the 1 m grid needs
export function sunAt(utcMs: number, lat: number, lon: number) {
  const n = utcMs / 86_400_000 - 10_957.5; // days since J2000
  const L = (280.46 + 0.9856474 * n) % 360;
  const g = ((357.528 + 0.9856003 * n) % 360) * RAD;
  const lam = (L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD;
  const eps = (23.439 - 4e-7 * n) * RAD;
  const dec = Math.asin(Math.sin(eps) * Math.sin(lam));
  const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam));
  const ha = ((280.46061837 + 360.98564736629 * n + lon) % 360) * RAD - ra;
  const p = lat * RAD;
  const alt = Math.asin(Math.sin(p) * Math.sin(dec) + Math.cos(p) * Math.cos(dec) * Math.cos(ha));
  const az = Math.atan2(-Math.sin(ha), Math.tan(dec) * Math.cos(p) - Math.sin(p) * Math.cos(ha));
  return { alt: alt / RAD, az: ((az / RAD) % 360 + 360) % 360 };
}

// Sydney clock time (a Date whose UTC fields are the local time, as the forecast writes it) to a real UTC time
export function sydneyToUtc(local: Date) {
  const guess = local.getTime() - 10 * 3600_000;
  const shown = new Date(new Date(guess).toLocaleString("en-US", { timeZone: "Australia/Sydney" }) + " UTC");
  return guess - (shown.getTime() - local.getTime());
}

const RAISE = 0.3; // m: shade at about where a person lying or sitting is, not the ground itself
const NEAR = 60; // m: step a metre at a time this close, then a little further each step
const REACH = 900; // m: past the coarse grid, nothing

export function shadeModel(s: Surface) {
  const fine = layer(s.fine);
  const coarse = layer(s.coarse);
  let highest = 0;
  for (const v of coarse.top) highest = Math.max(highest, v);
  for (const v of fine.top) highest = Math.max(highest, v);

  const heightAt = (x: number, y: number) => {
    let c = (x - fine.west) / fine.cell;
    let r = (fine.north - y) / fine.cell;
    if (c >= 0 && r >= 0 && c < fine.w && r < fine.h) return fine.top[(r | 0) * fine.w + (c | 0)];
    c = (x - coarse.west) / coarse.cell;
    r = (coarse.north - y) / coarse.cell;
    if (c >= 0 && r >= 0 && c < coarse.w && r < coarse.h) return coarse.top[(r | 0) * coarse.w + (c | 0)];
    return 0;
  };

  // 1 for each fine cell in shade, 0 in the sun; all shade once the sun is down
  const cast = (alt: number, az: number) => {
    const out = new Uint8Array(fine.w * fine.h);
    if (alt <= 0) return out.fill(1);
    const dx = Math.sin(az * RAD);
    const dy = Math.cos(az * RAD);
    const rise = Math.tan(alt * RAD);
    for (let r = 0; r < fine.h; r++) {
      const y = fine.north - (r + 0.5) * fine.cell;
      for (let c = 0; c < fine.w; c++) {
        const i = r * fine.w + c;
        const x = fine.west + (c + 0.5) * fine.cell;
        const z0 = fine.top[i] + RAISE;
        for (let d = 1; d < REACH; d += d < NEAR ? 1 : d * 0.02) {
          const z = z0 + d * rise;
          if (z > highest) break;
          if (heightAt(x + dx * d, y + dy * d) > z) {
            out[i] = 1;
            break;
          }
        }
      }
    }
    return out;
  };
  return { cast, w: fine.w, h: fine.h };
}
