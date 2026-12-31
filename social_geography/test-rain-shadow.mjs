import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {test} from "node:test";
const html=readFileSync(new URL("./rain-shadow-preview.html",import.meta.url),"utf8");
const renderer=html.match(/<script id="frame-renderer">([\s\S]*?)<\/script>/)?.[1];
assert.ok(renderer,"standalone offline frame renderer exists");
const frame=runInNewContext(renderer+"\n;rainShadowFrame");
test("all 531 decisecond samples are static, finite, portrait frames",()=>{
 for(let i=0;i<=530;i++){
  const s=frame(i/10);
  assert.match(s,/^<svg.*width="1080" height="1920" viewBox="0 0 1080 1920"/);
  assert.ok(s.endsWith("</svg>"));
  assert.doesNotMatch(s,/NaN|Infinity|<script|<foreignObject|https?:\/\/(?!www\.w3\.org)/);
  assert.equal(s,frame(i/10));
 }
});
test("two independent fifteen-second solve windows",()=>{
 assert.match(frame(3),/15 seconds/); assert.match(frame(17.999),/1 second/);
 assert.match(frame(36),/15 seconds/); assert.match(frame(50.999),/1 second/);
 for(const t of [3,17.999])assert.doesNotMatch(frame(t),/ANSWER A|Less rain|Windward/);
 for(const t of [36,50.999,51,53])assert.doesNotMatch(frame(t),/ANSWER A|ANSWER C|correct answer|Rain-shadow region/i);
 assert.match(frame(36),/Narmada/); assert.doesNotMatch(frame(51),/Narmada/);
});
test("physical process reveals in teaching order, not arbitrary political map",()=>{
 assert.match(frame(18),/Moist wind rises/);assert.doesNotMatch(frame(18),/Cools → rain|Less rain/);
 assert.match(frame(23),/Cools → rain/);assert.doesNotMatch(frame(23),/Less rain/);
 assert.match(frame(28),/Sinks \+ warms/);assert.match(frame(28),/Less rain/);
 assert.match(frame(28),/Schematic, not to scale/);assert.match(frame(28),/Arabian/);
 assert.notEqual(frame(29),frame(29.1),"arrow dash moves across frames");
});
test("no external assets or publish side effects",()=>{
 assert.doesNotMatch(html,/<script[^>]+src=|<link[^>]+href=|<img[^>]+src=|\bfetch\s*\(|XMLHttpRequest|<audio|<video|navigator\.sendBeacon/);
 assert.throws(()=>frame(NaN));assert.throws(()=>frame(Infinity));
 assert.equal(frame(-1),frame(0));assert.equal(frame(54),frame(53));
});
