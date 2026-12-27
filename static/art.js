// Vaani Setu pictures. Every drawing is original vector art kept in this file, so nothing loads from another site.
// The strings are constants written here; no text from a person or the engine is ever placed inside them.
const wrap = (w, h, cls, body, extra = "") => `<svg class="art ${cls}" viewBox="0 0 ${w} ${h}" aria-hidden="true" ${extra}>${body}</svg>`;
const rep = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const SKIN = "#c98658", SHADE = "#b06f45", INK = "#2b2320";

// ------------------------------------------------------------------ people
const eyes = (x1, x2, y) => `<g class="eyes"><ellipse cx="${x1}" cy="${y}" rx="3.6" ry="4.4" fill="${INK}"/><ellipse cx="${x2}" cy="${y}" rx="3.6" ry="4.4" fill="${INK}"/><circle cx="${x1 + 1.2}" cy="${y - 1.6}" r="1.2" fill="#fff"/><circle cx="${x2 + 1.2}" cy="${y - 1.6}" r="1.2" fill="#fff"/></g>`;

/** The guide: a munim, the bookkeeper every old shop trusted with its ledger. 200 x 220, waist up. */
const munimBody = `
  <g class="breathe">
    <path d="M22 224c0-46 22-66 56-73l22 14 22-14c34 7 56 27 56 73z" fill="#fff4dc"/>
    <path d="M140 156c23 9 38 30 38 68h-26c2-28-2-50-12-68z" fill="#ecd9b2"/>
    <path d="M62 155 86 224H40c0-34 6-58 22-69zM138 155l-24 69h46c0-34-6-58-22-69z" fill="#9c2f3c"/>
    <path d="M138 155l-24 69h12c3-28 7-50 18-66z" fill="#7d2330"/>
    <path d="M78 151l22 26 22-26-8-8H86z" fill="#fff9ec"/><path d="M100 177v44" stroke="#e2cfa8" stroke-width="2"/>
    <circle cx="100" cy="190" r="2.2" fill="#c59a3a"/><circle cx="100" cy="206" r="2.2" fill="#c59a3a"/>
    <path d="M142 196h17v10c0 4-17 4-17 0z" fill="#7d2330"/><path d="M147 200v-17M153 200v-13" stroke="#f5b02e" stroke-width="3.4" stroke-linecap="round"/>
  </g>
  <g class="head">
    <path d="M84 128h32v22c0 12-32 12-32 0z" fill="${SHADE}"/>
    <ellipse cx="55" cy="96" rx="8" ry="12" fill="${SHADE}"/><ellipse cx="145" cy="96" rx="8" ry="12" fill="${SHADE}"/>
    <path d="M57 78c0-30 86-30 86 0 2 38-10 66-43 66S55 116 57 78z" fill="${SKIN}"/>
    <path d="M125 60c14 4 18 12 18 22 2 34-8 60-36 62 20-12 26-46 18-84z" fill="${SHADE}" opacity=".5"/>
    <path d="M57 84c-3 12-2 20 1 28 4-6 5-16 4-28zM143 84c3 12 2 20-1 28-4-6-5-16-4-28z" fill="#e8e4dc"/>
    <path d="M50 76C54 40 74 26 104 24c28-2 44 18 46 50-30-12-70-12-100 2z" fill="#fffdf6"/>
    <path d="M50 76c30-14 70-14 100-2l-1 9c-30-11-68-11-98 2z" fill="#e6dcc6"/><path d="M70 50c18-12 44-16 66-8" stroke="#e6dcc6" stroke-width="2.5" fill="none"/>
    <path class="brows" d="M69 86q9-6 18-1M113 85q9-5 18 1" stroke="#d9d3c8" stroke-width="4" fill="none" stroke-linecap="round"/>
    ${eyes(79, 121, 97)}
    <g fill="rgb(255 255 255 / .22)" stroke="#8a5a17" stroke-width="2.4"><circle cx="79" cy="97" r="14"/><circle cx="121" cy="97" r="14"/><path d="M93 95q7-4 14 0M65 95l-9-3M135 95l9-3" fill="none"/></g>
    <path d="M100 98c-3 8-7 12-3 15 3 2 6 1 8-1" fill="none" stroke="#935935" stroke-width="2.6" stroke-linecap="round"/>
    <path class="mouth" d="M89 126q11 9 22 0 0 9-11 9t-11-9z" fill="#7a2a24"/>
    <path d="M100 116c-10-3-22 0-30 11 10 3 22 3 30-3 8 6 20 6 30 3-8-11-20-14-30-11z" fill="#f4f0e8"/><path d="M100 116c8-2 18 0 26 7-10 0-18-2-26-7z" fill="#d9d3c8"/>
  </g>`;
const handEar = `<g class="hand-ear"><path d="M178 224c10-30 6-56-6-82l-18 8c8 26 6 48-2 74z" fill="#fff4dc"/><path d="M152 144c-6-12-8-26-6-40 1-6 7-6 8 0l2 12 4-22c2-6 9-5 8 1l-2 20 7-14c3-5 9-2 7 3-4 14-6 26-8 40z" fill="${SKIN}"/></g>`;
const ledger = `<g class="ledger"><path d="M34 214 100 204l66 10v26H34z" fill="#a3172a"/><path d="M40 208q30-12 60-2 30-10 60 2v16q-30-10-60 0-30-10-60 0z" fill="#fff8e6"/><path d="M100 206v18" stroke="#d8c79f" stroke-width="2"/><path d="M50 211q20-6 40-1M50 217q20-6 40-1M110 210q20-5 40 1M110 216q20-5 40 1" stroke="#c9b98f" stroke-width="1.6" fill="none"/>
  <g class="pen"><path d="M136 210l17-22 5 4-17 21-7 3z" fill="#0b6e64"/><path d="M150 184c10-6 22 0 26 12l-14 14c-8-2-14-6-18-12z" fill="${SKIN}"/></g></g>`;
export const munim = () => wrap(200, 224, "munim", munimBody + handEar + ledger);

/** The shopkeeper in the home picture, drawn behind the counter. Local size about 90 x 110. */
const keeper = `<g class="keeper">
  <path d="M6 112c0-30 12-42 30-46l9 7 9-7c18 4 30 16 30 46z" fill="#2f7fb5"/><path d="M62 69c14 6 22 20 22 43H70c1-18-1-32-8-43z" fill="#236695"/><path d="M36 66l9 14 9-14-4-4H40z" fill="#fff"/>
  <path d="M38 52h15v14c0 6-15 6-15 0z" fill="${SHADE}"/><ellipse cx="23.5" cy="37" rx="4" ry="6" fill="${SHADE}"/><ellipse cx="66.5" cy="37" rx="4" ry="6" fill="${SHADE}"/>
  <path d="M25 30c0-20 40-20 40 0 1 18-5 30-20 30S24 48 25 30z" fill="#d6965f"/><path d="M23 33C20 8 34 2 48 4c14 1 21 12 19 29-3-8-6-13-10-15-10 3-20 2-28-1-3 4-5 9-6 16z" fill="#231a18"/>
  <g transform="translate(-14 -10) scale(.61)">${eyes(83, 110, 72)}</g>
  <path d="M45 34c-2 5-4 7-1 8" fill="none" stroke="#a5683c" stroke-width="1.8" stroke-linecap="round"/><path d="M45 44c-5-2-10 0-12 3 5 2 9 2 12 0 3 2 7 2 12 0-2-3-7-5-12-3z" fill="#231a18"/><path d="M39 50q6 5 12 0" stroke="#7a2a24" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <g class="wave"><path d="M80 88c10-6 16-18 18-32l10 3c-2 20-10 36-24 46z" fill="#2f7fb5"/><path d="M97 58c-4-6-6-14-4-18 2-3 4 0 5 4l1-10c1-4 5-3 5 0l0 9 3-8c2-3 5-1 4 2l-2 9 3-3c2-1 4 1 2 4-2 5-4 9-6 14z" fill="#d6965f"/></g></g>`;

// ------------------------------------------------------------------ the shop on the home screen
const jar = (x, y, c, lid) => `<g transform="translate(${x} ${y})"><rect width="19" height="24" rx="4" fill="#e9f6f4"/><path d="M0 9h19v11a4 4 0 0 1-4 4H4a4 4 0 0 1-4-4z" fill="${c}"/><rect x="1" y="-5" width="17" height="6" rx="2" fill="${lid}"/><path d="M4 3v16" stroke="#fff" stroke-width="2" opacity=".6" stroke-linecap="round"/></g>`;
const pack = (x, y, w, h, c, b) => `<g transform="translate(${x} ${y})"><rect width="${w}" height="${h}" rx="2" fill="${c}"/><rect y="${h * .3}" width="${w}" height="${h * .34}" fill="${b}"/></g>`;
const strip = (x, i, c) => `<g class="sway" style="--i:${i}"><path d="M${x} 128v8" stroke="#6b4a2c" stroke-width="1.5"/>${rep(4, (k) => `<rect x="${x - 7}" y="${135 + k * 15}" width="14" height="13" rx="2" fill="${c[k % c.length]}"/><rect x="${x - 4}" y="${139 + k * 15}" width="8" height="4" rx="1" fill="#fff" opacity=".7"/>`)}</g>`;
const sack = (x, y, c, d, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M3 14C-3 36-2 52 5 60h44c8-8 9-24 3-46z" fill="#d9b98a"/><path d="M42 14c5 20 4 38-3 46h10c8-8 9-24 3-46z" fill="#c09d6b"/><path d="M3 14c2-10 8-14 24-14s23 4 25 14c-12 6-37 6-49 0z" fill="${c}"/><path d="M12 9c6-5 20-6 30-1" stroke="${d}" stroke-width="3" stroke-linecap="round" fill="none" stroke-dasharray="1 5"/><path d="M1 17c14 6 40 6 53 0" stroke="#efd8b0" stroke-width="6" fill="none" stroke-linecap="round"/></g>`;
const AWN = ["#d8432f", "#fff6e3"];
export const shop = () => wrap(400, 330, "shop", `
  <defs><linearGradient id="g-wall" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#7a4a2b"/><stop offset="1" stop-color="#5b341e"/></linearGradient></defs>
  <circle class="sun" cx="330" cy="52" r="26" fill="#ffd36b"/>
  <g fill="#f3cfa2"><path class="far-l" d="M-300 330V120h60V86h52v34h30V64h70v80h38V108h50v222z"/><path d="M400 330V96h44V70h58v50h36V88h70v40h92v202z"/></g>
  <g fill="#e9b98a"><path class="far-l" d="M-300 330V178h90v-32h66v32h84v-24h62v176z"/><path d="M398 330V150h56v30h70v-44h66v40h110v154z"/></g>
  <g fill="#fbe6c4">${rep(10, (i) => `<rect class="far-l" x="${-280 + i * 28}" y="${200 + (i % 2) * 6}" width="12" height="16" rx="2"/><rect x="${414 + i * 28}" y="${200 + (i % 3) * 5}" width="12" height="16" rx="2"/>`)}</g>
  <path d="M-900 292h2200v60H-900z" fill="#c98f5c"/><path d="M-900 292h2200v7H-900z" fill="#dba873"/>
  <g class="bush"><path d="M-6 294c-14-34 8-58 22-50 8-18 30-10 28 8 14 6 12 30 0 42z" fill="#3f8a4c"/><path d="M20 294c12-10 18-24 16-38 10 8 10 28 2 38z" fill="#2f6e3c"/></g>
  <rect x="38" y="70" width="324" height="226" fill="#f0b64a"/><rect x="338" y="70" width="24" height="226" fill="#d99a30"/>
  <rect x="58" y="118" width="280" height="176" fill="url(#g-wall)"/>
  <g fill="#a86d41"><rect x="58" y="164" width="280" height="5"/><rect x="58" y="206" width="280" height="5"/></g>
  ${rep(4, (i) => jar(70 + i * 24, 140, ["#e8890c", "#c62828", "#f5d04a", "#6a9d3a"][i], ["#c62828", "#0b6e64", "#c62828", "#0b6e64"][i]))}
  ${pack(70, 180, 17, 26, "#0b6e64", "#ffd36b")}${pack(90, 184, 17, 22, "#d8432f", "#fff")}${pack(110, 178, 17, 28, "#f5b02e", "#8c2f1b")}${pack(130, 184, 20, 22, "#2f7fb5", "#fff")}
  ${pack(248, 138, 17, 26, "#d8432f", "#ffd36b")}${pack(268, 142, 19, 22, "#0b6e64", "#fff")}${pack(290, 136, 17, 28, "#7a3b8f", "#ffd36b")}${pack(310, 142, 19, 22, "#f5b02e", "#c62828")}
  ${rep(4, (i) => jar(248 + i * 22, 182, ["#f0e0b6", "#8c4a1f", "#e8890c", "#c62828"][i], "#e8890c"))}
  <g transform="translate(152 126) scale(1.08)">${keeper}</g>
  ${strip(68, 0, ["#2f7fb5", "#e8890c"])}${strip(328, 2, ["#6a9d3a", "#d8432f"])}${strip(309, 1, ["#f5b02e", "#7a3b8f"])}
  <path d="M50 236h298v60H50z" fill="#0b6e64"/><path d="M322 236h26v60h-26z" fill="#08574f"/><rect x="42" y="228" width="314" height="11" rx="3" fill="#c98f5c"/><rect x="42" y="228" width="314" height="4" rx="2" fill="#e3b27d"/>
  <g fill="none" stroke="#f5b02e" stroke-width="2" opacity=".75">${rep(4, (i) => `<rect x="${64 + i * 66}" y="248" width="54" height="38" rx="4"/>`)}</g>
  <g transform="translate(74 190)"><path d="M10 38h34l-4-10H14z" fill="#8a949c"/><rect x="24" y="12" width="6" height="18" fill="#aab4bb"/><path class="scale" d="M4 13h46" stroke="#5e6a72" stroke-width="3.5" stroke-linecap="round"/><path d="M-4 14h20q-2 9-10 9t-10-9zM38 14h20q-2 9-10 9t-10-9z" fill="#c3ccd2"/></g>
  <g transform="translate(270 200)">${jar(0, 5, "#f28bb0", "#c62828")}${jar(24, 5, "#ffd36b", "#0b6e64")}</g>
  <path d="M26 66h348l14 44H12z" fill="${AWN[1]}"/>${rep(6, (i) => { const a = 26 + i * 58, b = 12 + i * 62.67; return `<path d="M${a} 66h29l${(b + 31.3 - a - 29).toFixed(1)} 44h-31.3z" fill="${AWN[0]}"/>`; })}
  ${rep(12, (i) => `<path d="M${(12 + i * 31.33).toFixed(1)} 109h31.4v7a15.7 13 0 0 1-31.4 0z" fill="${AWN[i % 2]}"/>`)}<path d="M12 109h376" stroke="#9c2f1f" stroke-width="2" opacity=".35"/>
  <rect x="70" y="24" width="260" height="46" rx="8" fill="#0c3b37"/><rect x="75" y="29" width="250" height="36" rx="5" fill="none" stroke="#f5b02e" stroke-width="2"/>
  <text x="200" y="56" text-anchor="middle" font-family="Baloo 2, Mukta, sans-serif" font-weight="700" font-size="25" fill="#ffe2a0">शर्मा जनरल स्टोर</text>
  <g class="garland">${rep(21, (i) => { const x = 60 + i * 14, y = 72 + Math.sin((i % 7) / 6 * Math.PI) * 12; return `<circle cx="${x}" cy="${y.toFixed(1)}" r="5.2" fill="${i % 2 ? "#ffb21e" : "#f07d12"}"/>`; })}</g>
  ${sack(14, 246, "#fff3d6", "#d8c08a", 1.08)}${sack(76, 256, "#e9a13a", "#b86f12", .9)}
  <g transform="translate(286 262)"><path d="M0 12h84l-7 34H7z" fill="#a86d41"/><path d="M0 12h84l-2 9H2z" fill="#c98f5c"/><g><circle cx="14" cy="8" r="10" fill="#d8432f"/><circle cx="33" cy="5" r="11" fill="#e2553d"/><circle cx="52" cy="8" r="10" fill="#d8432f"/><path d="M60 12c0-14 18-18 22-4l-2 6z" fill="#4f9a4a"/><path d="M33-6l3 5h-6zM14-2l3 4h-6zM52-2l3 4h-6z" fill="#3f8a4c"/></g><path d="M12 26l4 18M30 26l1 18M52 26l-1 18M72 26l-4 18" stroke="#8a5530" stroke-width="2"/></g>
`, 'preserveAspectRatio="xMidYMax slice"');

// ------------------------------------------------------------------ verdict pictures, 300 x 210
const petals = rep(16, (i) => `<ellipse class="petal" style="--i:${i}" cx="${12 + i * 18.5}" cy="-8" rx="4" ry="6" fill="${["#ffb21e", "#f07d12", "#ffe08a"][i % 3]}"/>`);
export const VERDICT = {
  REQUIRED: () => wrap(300, 210, "v-art", `<ellipse cx="150" cy="196" rx="112" ry="10" fill="#000" opacity=".14"/>
    <g transform="rotate(-5 150 110)"><rect x="76" y="22" width="138" height="170" rx="10" fill="#8c5a34"/><rect x="84" y="34" width="122" height="150" rx="4" fill="#fffaf0"/><rect x="120" y="14" width="50" height="22" rx="6" fill="#aab4bb"/><rect x="132" y="8" width="26" height="14" rx="7" fill="#8a949c"/>
    <rect x="96" y="50" width="64" height="9" rx="4" fill="#0b6e64"/><g fill="#d9e2df">${rep(5, (i) => `<rect x="96" y="${70 + i * 15}" width="${[96, 82, 96, 60, 74][i]}" height="6" rx="3"/>`)}</g></g>
    <g class="seal"><circle cx="168" cy="140" r="36" fill="none" stroke="#c62828" stroke-width="5"/><circle cx="168" cy="140" r="28" fill="none" stroke="#c62828" stroke-width="2"/><text x="168" y="148" text-anchor="middle" transform="rotate(-14 168 140)" font-family="Baloo 2, Mukta, sans-serif" font-weight="800" font-size="21" fill="#c62828">ज़रूरी</text></g>
    <g class="stamper"><path d="M150 52c-8-22 6-36 18-36s26 14 18 36l-4 34h-28z" fill="#0c3b37"/><path d="M176 20c10 6 14 18 10 32l-4 34h-10c6-24 8-46 4-66z" fill="#062724"/><rect x="134" y="86" width="68" height="17" rx="5" fill="#6d4427"/><rect x="138" y="102" width="60" height="8" rx="2" fill="#c62828"/></g>`),
  NOT_REQUIRED: () => wrap(300, 210, "v-art", `<ellipse cx="150" cy="196" rx="118" ry="10" fill="#000" opacity=".14"/>
    <rect x="72" y="74" width="156" height="120" fill="#f0b64a"/><rect x="86" y="108" width="128" height="86" fill="#5b341e"/><path d="M64 58h172l12 34H52z" fill="#fff6e3"/>${rep(4, (i) => `<path d="M${64 + i * 43} 58h21.5l${-12 + i * 6 + 3} 34h-24.5z" fill="#d8432f"/>`)}${rep(8, (i) => `<path d="M${52 + i * 24.5} 92h24.5v5a12 10 0 0 1-24.5 0z" fill="${AWN[i % 2]}"/>`)}
    <rect x="96" y="28" width="108" height="30" rx="6" fill="#0c3b37"/><text x="150" y="50" text-anchor="middle" font-family="Baloo 2, Mukta, sans-serif" font-weight="700" font-size="18" fill="#ffe2a0">किराना</text>
    <rect x="80" y="160" width="140" height="34" fill="#0b6e64"/><rect x="74" y="154" width="152" height="8" rx="3" fill="#e3b27d"/>${jar(100, 130, "#e8890c", "#c62828")}${jar(124, 130, "#f5d04a", "#0b6e64")}
    <g class="pop"><path d="M206 98l38 12v28c0 24-18 38-38 46-20-8-38-22-38-46v-28z" fill="#fff"/><path d="M206 108l28 9v22c0 18-13 28-28 35z" fill="#dff1e0"/><path class="tick" d="M188 140l13 14 24-28" fill="none" stroke="#2e7d32" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>${petals}`),
  AMBIGUOUS: () => wrap(300, 210, "v-art", `<path d="M150 210C130 176 90 160 26 152l-26 8v50zM150 210c20-34 60-50 124-58l26 8v50z" fill="#8f1d1d" opacity=".5"/><path d="M118 210c4-30-24-46-96-56l20-8c70 8 100 20 108 40 8-20 38-32 108-40l20 8c-72 10-100 26-96 56z" fill="#f3d9b4"/>
    <rect x="143" y="34" width="14" height="156" rx="4" fill="#6d4427"/><path d="M151 34h6v156h-6z" fill="#54321b"/>
    <g class="sign-a"><path d="M146 48H62L44 68l18 20h84z" fill="#fff6e3"/><rect x="72" y="59" width="58" height="7" rx="3" fill="#0b6e64"/><rect x="72" y="72" width="40" height="6" rx="3" fill="#c9d6d2"/></g>
    <g class="sign-b"><path d="M154 92h84l18 20-18 20h-84z" fill="#ffd36b"/><rect x="168" y="103" width="58" height="7" rx="3" fill="#8c2f1b"/><rect x="168" y="116" width="40" height="6" rx="3" fill="#d9a63e"/></g>
    <g class="pop"><circle cx="150" cy="28" r="25" fill="#fff"/><text x="150" y="41" text-anchor="middle" font-family="Baloo 2, sans-serif" font-weight="800" font-size="38" fill="#c62828">?</text></g>`),
  ESCALATE: () => wrap(300, 210, "v-art", `<ellipse cx="150" cy="200" rx="130" ry="9" fill="#000" opacity=".16"/><g transform="translate(24 44) scale(1.15)">${keeper.replace('class="wave"', 'opacity="0"')}</g>
    <g transform="translate(176 40) scale(1.15)"><path d="M6 112c0-30 12-42 30-46l9 7 9-7c18 4 30 16 30 46z" fill="#26343d"/><path d="M36 66l9 40 9-40-4-4H40z" fill="#fff"/><path d="M43 74h5l3 24-5 8-6-8z" fill="#e8890c"/><path d="M38 52h15v14c0 6-15 6-15 0z" fill="#a5683c"/><path d="M20 52C12 10 34 0 48 2c22 2 28 26 22 52-6 8-44 8-50-2z" fill="#231a18"/><path d="M27 32c0-18 36-18 36 0 1 17-5 28-18 28S26 49 27 32z" fill="#c98658"/><path d="M26 34C30 20 40 14 50 14c8 2 13 9 14 20C56 30 50 26 46 20c-4 8-12 12-20 14z" fill="#231a18"/>
      <g transform="translate(-14 -10) scale(.61)">${eyes(83, 110, 74)}</g><g fill="none" stroke="#f3efe6" stroke-width="1.6"><circle cx="36.6" cy="35" r="6.5"/><circle cx="53.2" cy="35" r="6.5"/><path d="M43 35h4"/></g><path d="M39 49q6 5 12 0" stroke="#7a2a24" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>
    <rect x="10" y="166" width="280" height="12" rx="4" fill="#e3b27d"/><rect x="22" y="178" width="256" height="24" fill="#a86d41"/>
    <g class="pass"><path d="M118 134h24l6 7h36v28h-66z" fill="#f5b02e"/><rect x="124" y="126" width="50" height="34" rx="2" fill="#fff"/><path d="M130 134h36M130 141h28M130 148h32" stroke="#b9c8c4" stroke-width="3" stroke-linecap="round"/><path d="M118 146h66v23h-66z" fill="#ffc64f"/></g>`),
};

// ------------------------------------------------------------------ the five situations, 200 x 130
const card = (sky, ground, body) => wrap(200, 130, "c-art", `<rect width="200" height="130" fill="${sky}"/><path d="M0 100h200v30H0z" fill="${ground}"/>${body}`, 'preserveAspectRatio="xMidYMid slice"');
const paper = (x, y, r, body = "", w = 54, h = 70) => `<g transform="translate(${x} ${y}) rotate(${r})"><rect x="2" y="3" width="${w}" height="${h}" rx="4" fill="#000" opacity=".15"/><rect width="${w}" height="${h}" rx="4" fill="#fffaf0"/>${body}</g>`;
const lines = (n, w = 38, c = "#cbd8d4") => rep(n, (i) => `<rect x="8" y="${24 + i * 9}" width="${w - (i % 3) * 7}" height="4" rx="2" fill="${c}"/>`);
export const CASE = {
  D1_changed_fact: () => card("#3a2368", "#2a184e", `${rep(9, (i) => `<circle class="twinkle" style="--i:${i}" cx="${12 + i * 23}" cy="${14 + (i * 17) % 30}" r="2.2" fill="#ffe08a"/>`)}
    <g>${[34, 48, 62, 86].map((h, i) => `<rect x="${92 + i * 24}" y="${108 - h}" width="17" height="${h}" rx="4" fill="${i === 3 ? "#ffb21e" : "#8d6bd0"}"/>`).join("")}<path d="M86 34h108" stroke="#fff" stroke-width="2.5" stroke-dasharray="5 5"/></g>
    <g transform="translate(18 70)"><path class="flame" d="M30 24c-12-10-2-20 0-30 8 10 12 20 0 30z" fill="#ffd36b"/><path d="M0 22h60c-2 18-14 24-30 24S2 40 0 22z" fill="#d8632f"/><path d="M36 22h24c-2 18-12 23-26 24 8-6 8-16 2-24z" fill="#b14a1e"/></g>`),
  D2_missing_document: () => card("#ffd98f", "#e9b04f", `${paper(26, 34, -8, `<rect x="8" y="10" width="24" height="6" rx="3" fill="#0b6e64"/>${lines(5)}`)}${paper(66, 26, -1, `<rect x="8" y="10" width="28" height="6" rx="3" fill="#2f7fb5"/>${lines(5)}`)}
    <g class="gap-doc" transform="translate(122 30) rotate(6)"><rect width="56" height="72" rx="5" fill="#fff" fill-opacity=".35" stroke="#c62828" stroke-width="3" stroke-dasharray="7 6"/><path d="M28 14a13 13 0 0 0-7 24v6h14v-6a13 13 0 0 0-7-24zM22 50h12" fill="none" stroke="#c62828" stroke-width="3.5" stroke-linecap="round"/></g>`),
  D3_ambiguous_condition: () => card("#f7b8c6", "#e58aa0", `<g transform="translate(30 12)"><rect width="58" height="104" rx="10" fill="#23303a"/><rect x="5" y="9" width="48" height="84" rx="4" fill="#fff"/><rect x="10" y="15" width="17" height="20" rx="3" fill="#f5b02e"/><rect x="31" y="15" width="17" height="20" rx="3" fill="#7a3b8f"/><rect x="10" y="40" width="17" height="20" rx="3" fill="#0b6e64"/><rect x="31" y="40" width="17" height="20" rx="3" fill="#d8432f"/><rect x="10" y="68" width="38" height="14" rx="7" fill="#2e7d32"/></g>
    <g class="hop"><path d="M108 62l36-12 36 12v44l-36 12-36-12z" fill="#c98f5c"/><path d="M144 74l36-12v44l-36 12z" fill="#a86d41"/><path d="M108 62l36 12 36-12-36-12z" fill="#e3b27d"/><path d="M122 57l36 12v12l8-3V66l-36-12z" fill="#fff2d6"/></g><circle cx="166" cy="32" r="17" fill="#fff"/><text x="166" y="41" text-anchor="middle" font-family="Baloo 2, sans-serif" font-weight="800" font-size="26" fill="#c62828">?</text>`),
  D4_fails_requirement: () => card("#a9dbe8", "#6d7b80", `<path d="M0 100V78q30-20 60-4t70-8 70 10v24z" fill="#5fa45f"/><path d="M0 113h200" stroke="#fff" stroke-width="3" stroke-dasharray="14 12"/>
    <g transform="translate(142 26)"><rect x="19" y="26" width="6" height="52" fill="#54606a"/><rect width="46" height="30" rx="4" fill="#0b6e64"/><rect x="3" y="3" width="40" height="24" rx="2" fill="none" stroke="#fff" stroke-width="1.5"/><text x="23" y="21" text-anchor="middle" font-family="Baloo 2, sans-serif" font-weight="700" font-size="15" fill="#fff">बिहार</text></g>
    <g class="drive"><rect x="22" y="52" width="68" height="44" rx="4" fill="#f07d12"/><path d="M22 66h68" stroke="#ffe08a" stroke-width="5"/><path d="M90 64h20l14 16v16H90z" fill="#d8432f"/><path d="M96 69h12l9 11H96z" fill="#dff3f7"/><circle cx="42" cy="98" r="10" fill="#23303a"/><circle cx="42" cy="98" r="4" fill="#c3ccd2"/><circle cx="106" cy="98" r="10" fill="#23303a"/><circle cx="106" cy="98" r="4" fill="#c3ccd2"/></g>`),
  D5_needs_human: () => card("#9cc7dd", "#5c8fab", `<g transform="translate(14 28) scale(.9)">${keeper.replace('class="wave"', 'opacity="0"')}</g>${paper(112, 22, 6, `<rect x="10" y="10" width="38" height="7" rx="3" fill="#0c3b37"/>${lines(6, 48)}<g transform="rotate(-16 32 48)"><rect x="-4" y="36" width="72" height="22" rx="4" fill="#fffaf0" stroke="#c62828" stroke-width="3"/><text x="32" y="53" text-anchor="middle" font-family="Baloo 2, sans-serif" font-weight="800" font-size="16" fill="#c62828">रद्द 2021</text></g>`, 64, 84)}`),
};

// ------------------------------------------------------------------ papers, 72 x 54. Plain look-alikes: no emblem, no real layout.
const plate = (c, body) => wrap(72, 54, "d-art", `<rect x="3" y="4" width="66" height="46" rx="6" fill="${c}"/>${body}`);
const face = (x, y) => `<rect x="${x}" y="${y}" width="17" height="21" rx="2" fill="#fff"/><circle cx="${x + 8.5}" cy="${y + 8}" r="4.2" fill="${SKIN}"/><path d="M${x + 1.5} ${y + 20}c0-9 14-9 14 0z" fill="#2f7fb5"/>`;
const bars = (x, y, w, n, c) => rep(n, (i) => `<rect x="${x}" y="${y + i * 7}" width="${w - i * 5}" height="3.4" rx="1.7" fill="${c}"/>`);
const sheet = (tint, body) => wrap(72, 54, "d-art", `<path d="M15 3h34l10 10v38H15z" fill="#fffaf0"/><path d="M49 3v10h10z" fill="#e2d6bc"/><rect x="15" y="3" width="5" height="48" fill="${tint}"/>${body}`);
const bill = () => sheet("#f5b02e", `<path d="M43 9 33 27h7l-3 14 12-19h-7z" fill="#e8890c"/>${bars(25, 40, 22, 1, "#cbd8d4")}`);
export const DOC = {
  pan: () => plate("#5e93c4", `${bars(10, 13, 34, 2, "#dcebf7")}<text x="10" y="42" font-family="Baloo 2, sans-serif" font-weight="800" font-size="16" fill="#fff">PAN</text>${face(47, 18)}`),
  aadhaar: () => plate("#fffaf0", `<path d="M3 10a6 6 0 0 1 6-6h54a6 6 0 0 1 6 6v2H3z" fill="#e8890c"/><path d="M3 43h66v1a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6z" fill="#2e7d32"/>${face(9, 17)}${bars(31, 19, 30, 2, "#cbd8d4")}<path d="M31 37h6m3 0h6m3 0h6" stroke="#51615e" stroke-width="3.5"/>`),
  photo: () => wrap(72, 54, "d-art", `<rect x="18" y="2" width="37" height="50" rx="3" fill="#fff"/><rect x="21" y="5" width="31" height="39" fill="#a9dbe8"/><circle cx="36.5" cy="20" r="8" fill="${SKIN}"/><path d="M28.5 19c0-14 16-14 16 0-3-5-13-5-16 0z" fill="#231a18"/><path d="M23 44c0-18 27-18 27 0z" fill="#d8432f"/>`),
  rent_agreement: () => sheet("#0b6e64", `${bars(25, 10, 22, 2, "#cbd8d4")}<path d="M26 36c3-7 6-7 6 0s4 4 6-2" fill="none" stroke="#2f7fb5" stroke-width="2"/><circle cx="48" cy="38" r="7" fill="#c62828"/><circle cx="48" cy="38" r="4" fill="#e57368"/>`),
  consent_letter: () => sheet("#7a3b8f", `${bars(25, 10, 26, 3, "#cbd8d4")}<path d="M26 43c4-8 7-8 7 0s5 4 8-3" fill="none" stroke="#2f7fb5" stroke-width="2.2"/>`),
  lessor_ownership: bill, own_bill: bill, owner_ownership: bill,
  undertaking: () => sheet("#e8890c", `<path d="M25 11h20M25 18h26M25 25h22" stroke="#cbd8d4" stroke-width="3.4" stroke-linecap="round"/><path d="m28 38 5 5 10-11" fill="none" stroke="#2e7d32" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>`),
  affidavit: () => sheet("#c62828", `<rect x="25" y="8" width="20" height="12" rx="2" fill="#f3c7a8" stroke="#c98658" stroke-width="1.5"/>${bars(25, 26, 28, 2, "#cbd8d4")}<path d="M26 45c4-7 7-7 7 0s5 3 9-3" fill="none" stroke="#2f7fb5" stroke-width="2.2"/>`),
  ancestor_doc: () => sheet("#8c5a34", `<path d="m27 26 13-11 13 11z" fill="#d8432f"/><path d="M30 26h20v13H30z" fill="#f0b64a"/><path d="M37 30h6v9h-6z" fill="#5b341e"/>${bars(27, 43, 26, 1, "#cbd8d4")}`),
  death_certificate: () => sheet("#51615e", `${bars(25, 13, 28, 4, "#cbd8d4")}<circle cx="48" cy="42" r="5" fill="none" stroke="#51615e" stroke-width="2"/>`),
  bank_proof: () => plate("#0c3b37", `<path d="M36 11 18 21h36z" fill="#f5b02e"/><path d="M21 24v12M31 24v12M41 24v12M51 24v12" stroke="#ffe2a0" stroke-width="4"/><path d="M17 40h38" stroke="#f5b02e" stroke-width="4" stroke-linecap="round"/>`),
  other: () => sheet("#6b7280", bars(25, 12, 28, 4, "#cbd8d4")),
};
export const papersArt = () => wrap(220, 150, "empty-art", `<ellipse cx="110" cy="138" rx="86" ry="8" fill="#0c3b37" opacity=".1"/>${paper(40, 38, -10, lines(5))}${paper(120, 34, 9, lines(5))}<g transform="translate(74 26)"><path d="M0 12h28l7 9h38v80H0z" fill="#e8890c"/><path d="M0 34h73v67a5 5 0 0 1-5 5H5a5 5 0 0 1-5-5z" fill="#f5b02e"/><path d="M22 66h30M22 78h20" stroke="#fff3d6" stroke-width="5" stroke-linecap="round"/></g>`);
/** Two ends of the progress bridge. */
/** The road to the answer, 390 x 340. The shopkeeper rides from the shop to the gate; app.js moves #rider along #road. */
const tree = (x, y, k, a = "#3f8f5c", b = "#2f7349") => `<g transform="translate(${x} ${y}) scale(${k})"><rect x="-3" y="-4" width="6" height="22" fill="#6d4427"/><circle cy="-18" r="19" fill="${a}"/><path d="M5-36a19 19 0 0 1-6 37A24 24 0 0 0 5-36z" fill="${b}"/></g>`;
const house = (x, y, w, h, c, d, roof = "") => `<g transform="translate(${x} ${y - h})"><rect width="${w}" height="${h}" fill="${c}"/><rect x="${w * .72}" width="${w * .28}" height="${h}" fill="${d}"/><rect x="-2" y="-4" width="${w + 4}" height="5" fill="${d}"/>${rep(Math.floor(h / 18), (r) => rep(2, (k) => `<rect x="${w * .13 + k * w * .3}" y="${7 + r * 17}" width="${w * .17}" height="9" rx="1.5" fill="#fff3cf" opacity="${(r + k) % 2 ? .95 : .5}"/>`))}${roof}</g>`;
const tank = '<path d="M5-4v-6M17-4v-6" stroke="#3d4a52" stroke-width="2"/><rect x="2" y="-20" width="18" height="12" rx="3" fill="#2e3a42"/>';
const stone = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})"><ellipse cx="2" cy="1" rx="12" ry="3" fill="#000" opacity=".16"/><path d="M-9 0v-15a9 9 0 0 1 18 0V0z" fill="#fffaf0"/><path d="M-9-13a9 11 0 0 1 18 0z" fill="#ffb21e"/><path d="M5 0v-21a9 9 0 0 1 4 6V0z" fill="#000" opacity=".12"/></g>`;
const ROAD = "M34 268C150 282 118 212 206 208S262 158 336 154";
export const journey = () => wrap(390, 340, "journey", `<defs><linearGradient id="jsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b6e64"/><stop offset=".3" stop-color="#4fb0a5"/><stop offset=".5" stop-color="#ffe2a6"/></linearGradient><linearGradient id="jfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c3b37" stop-opacity="0"/><stop offset=".55" stop-color="#0c3b37" stop-opacity=".88"/><stop offset="1" stop-color="#0c3b37"/></linearGradient></defs>
  <rect x="-200" width="790" height="340" fill="url(#jsky)"/><circle cx="118" cy="116" r="54" fill="#fff1c4" opacity=".45"/><circle cx="118" cy="116" r="34" fill="#ffd05a"/>
  <path d="M-200 150Q-90 112 20 144T200 138t170-8 220 14v40H-200z" fill="#8fc7a4"/>
  <g>${house(-86, 172, 42, 56, "#e79b6c", "#cf7d50")}${house(-36, 174, 34, 40, "#f0c069", "#d9a347", tank)}${house(8, 172, 34, 44, "#e58a7a", "#c96a5b")}${house(46, 174, 40, 30, "#f3d08a", "#dcb165")}${house(160, 166, 34, 50, "#e79b6c", "#cf7d50", tank)}${house(198, 166, 40, 32, "#f3d08a", "#dcb165")}${house(382, 160, 38, 58, "#e58a7a", "#c96a5b", tank)}${house(426, 162, 46, 38, "#f0c069", "#d9a347")}</g>
  ${tree(100, 162, .8)}${tree(148, 160, .62)}${tree(252, 152, .6)}${tree(-104, 166, .9)}${tree(486, 158, .9)}
  <path d="M-200 172Q40 156 210 164T590 150v190H-200z" fill="#74b878"/><path d="M-200 222Q0 190 150 226T590 196v144H-200z" fill="#5aa566"/>
  <path d="${ROAD}" fill="none" stroke="#4b8f57" stroke-width="40" stroke-linecap="round"/><path d="${ROAD}" fill="none" stroke="#46535b" stroke-width="32" stroke-linecap="round"/><path d="${ROAD}" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="10 9" opacity=".7"/>
  <path id="road" d="${ROAD}" pathLength="100" stroke-dasharray="0 200" fill="none" stroke="#ffb21e" stroke-width="6" stroke-linecap="round"/>
  ${stone(104, 244, 1.1)}${stone(168, 196, .95)}${stone(228, 236, 1)}${stone(262, 160, .8)}
  <g transform="translate(-16 196)"><rect x="4" y="22" width="56" height="42" fill="#f0b64a"/><rect x="12" y="34" width="24" height="30" fill="#5b341e"/><path d="M0 6h64l5 18H-5z" fill="#fff6e3"/>${rep(4, (i) => `<path d="M${2 + i * 16} 6h8l${i - 1} 18h-10z" fill="#d8432f"/>`)}</g>
  <g transform="translate(310 82)"><rect x="2" y="24" width="9" height="50" fill="#fff6e3"/><rect x="49" y="24" width="9" height="50" fill="#fff6e3"/><path d="M7 24h4v50H7zM54 24h4v50h-4z" fill="#d9c79c"/><path d="M-4 26V14Q30-6 64 14v12Q30 12-4 26z" fill="#d8432f"/><path d="M30 2v-20" stroke="#fff6e3" stroke-width="2.5"/><path d="M31-18h20l-5 6 5 6H31z" fill="#ffb21e"/></g>
  ${tree(384, 176, .8, "#4aa06a", "#358053")}${tree(290, 262, 1.2, "#3c8f55", "#2c6f42")}${tree(432, 246, 1.3, "#3c8f55", "#2c6f42")}
  <g id="rider"><ellipse cy="1" rx="25" ry="4" fill="#000" opacity=".22"/><g transform="translate(-12 -62) scale(.36)">${keeper.replace('class="wave"', 'opacity="0"')}</g><path d="M-24-16c0-8 8-10 16-9l10 1 4 9 8 0 5-20 6 1-4 26H-16c-5 0-8-3-8-8z" fill="#0b6e64"/><path d="M-20-25h20" stroke="#23303a" stroke-width="5" stroke-linecap="round"/><path d="M4-34l14-4" stroke="#d6965f" stroke-width="5" stroke-linecap="round"/><path d="M16-39l9 1" stroke="#23303a" stroke-width="3.5" stroke-linecap="round"/>${[-14, 18].map((x) => `<circle cx="${x}" cy="-6" r="7.5" fill="#23303a"/><circle cx="${x}" cy="-6" r="3" fill="#cfd6da"/>`).join("")}</g>
  <rect x="-200" y="214" width="790" height="126" fill="url(#jfade)"/>`, 'preserveAspectRatio="xMidYMid slice"');

// ------------------------------------------------------------------ kinds of shop, 84 x 84, each filling its round frame
const kind = (c, body) => wrap(84, 84, "k-art", `<rect width="84" height="84" fill="${c}"/><path d="M0 62h84v22H0z" fill="#000" opacity=".09"/>${body}`);
export const KIND = {
  kirana: () => kind("#ffd98f", `<path d="M14 34C10 52 12 66 18 72h26c7-8 6-24 2-38z" fill="#d9b98a"/><path d="M36 34c5 16 3 32-3 38h11c7-8 6-24 2-38z" fill="#bd9763"/><ellipse cx="30" cy="34" rx="16" ry="6" fill="#fffaf0"/><path d="M17 33q13-16 26 0z" fill="#fff"/>${jar(50, 45, "#e8890c", "#c62828")}<rect x="50" y="24" width="20" height="20" rx="3" fill="#d8432f"/><rect x="50" y="31" width="20" height="7" fill="#fff6e3"/>`),
  clothes: () => kind("#f7b8c6", `<path d="M10 20h64" stroke="#6d4427" stroke-width="3.5" stroke-linecap="round"/><path d="M42 20q0-7 5-7" stroke="#54606a" stroke-width="2.5" fill="none"/><path d="M28 26l9-5q5 6 10 0l9 5 12 12-8 8-6-4v30H30V42l-6 4-8-8z" fill="#2f7fb5"/><path d="M47 21l9 5 12 12-8 8-6-4v30H45c4-18 5-34 2-51z" fill="#236695"/><path d="M37 21q5 6 10 0" fill="none" stroke="#fff" stroke-width="2.5"/>`),
  mobile: () => kind("#b9d9f2", `<g transform="rotate(-9 42 42)"><rect x="25" y="10" width="34" height="62" rx="7" fill="#23303a"/><rect x="28.5" y="16" width="27" height="48" rx="2" fill="#4fb0a5"/><path d="M28.5 52l9-12 7 8 5-5 6 8v13h-27z" fill="#0b6e64"/><circle cx="48" cy="26" r="4.5" fill="#ffd05a"/><path d="M38 68h8" stroke="#8a97a0" stroke-width="2" stroke-linecap="round"/></g>`),
  medicine: () => kind("#c9ead5", `<rect x="16" y="30" width="28" height="42" rx="5" fill="#e8890c"/><path d="M36 30h3a5 5 0 0 1 5 5v32a5 5 0 0 1-5 5h-3z" fill="#c26e05"/><rect x="18" y="20" width="24" height="11" rx="3" fill="#fff"/><rect x="16" y="42" width="28" height="20" fill="#fffaf0"/><path d="M30 45v14M23 52h14" stroke="#2e7d32" stroke-width="4.5"/><g transform="rotate(35 60 60)"><rect x="46" y="52" width="30" height="14" rx="7" fill="#fff"/><path d="M61 52h8a7 7 0 0 1 0 14h-8z" fill="#d8432f"/></g>`),
  sweets: () => kind("#ffc58f", `<ellipse cx="42" cy="66" rx="33" ry="8" fill="#aab4bb"/><ellipse cx="42" cy="63" rx="33" ry="8" fill="#e6ecef"/>${[[23, 54], [42, 56], [61, 54], [32, 40], [52, 40], [42, 26]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="10" fill="#ffb21e"/><path d="M${x + 3} ${y - 9.5}a10 10 0 0 1-6 19A13 13 0 0 0 ${x + 3} ${y - 9.5}z" fill="#e8890c"/><circle cx="${x - 3}" cy="${y - 4}" r="1.5" fill="#fff6e3"/>`).join("")}`),
  vegetables: () => kind("#cfe8a9", `<circle cx="28" cy="42" r="13" fill="#d8432f"/><path d="M33 30a13 13 0 0 1-6 25 16 16 0 0 0 6-25z" fill="#b12f1f"/><circle cx="52" cy="40" r="13" fill="#d8432f"/><path d="M57 28a13 13 0 0 1-6 25 16 16 0 0 0 6-25z" fill="#b12f1f"/><path d="M28 31q3-7 8-7M52 29q2-6 7-6" stroke="#2e7d32" stroke-width="3.5" fill="none" stroke-linecap="round"/><path d="M12 48h60l-6 25H18z" fill="#b87d45"/><path d="M13 55h58M16 64h53" stroke="#8c5a34" stroke-width="3"/><path d="M28 48l2 25M42 48v25M56 48l-2 25" stroke="#8c5a34" stroke-width="2"/>`),
  salon: () => kind("#d7c8f0", `<g fill="none" stroke-linecap="round"><path d="M28 14l22 38M56 14L34 52" stroke="#6b7a84" stroke-width="6"/><circle cx="29" cy="60" r="9" stroke="#d8432f" stroke-width="5.5"/><circle cx="55" cy="60" r="9" stroke="#d8432f" stroke-width="5.5"/></g><circle cx="42" cy="38" r="3" fill="#fff"/>`),
  hardware: () => kind("#c5d3da", `<g transform="rotate(-38 42 42)"><rect x="37" y="28" width="10" height="46" rx="4" fill="#e8890c"/><path d="M43 28h4v42a4 4 0 0 1-4 4z" fill="#b86a04"/><path d="M22 14h32q10 1 12 12H54v4H30v-4h-8z" fill="#54606a"/><path d="M22 22h42l2 4H54v4H30v-4h-8z" fill="#3d4a52"/></g>`),
};
export const bridge = () => wrap(360, 62, "bridge", `<g stroke="rgb(255 255 255 / .28)" stroke-width="4" stroke-linecap="round">${rep(7, (i) => { const u = (i + 1) / 8, x = 34 + 292 * u, y = 46 - 60 * u * (1 - u) * 2 * .5; return `<path d="M${x} ${y.toFixed(1)}V58"/>`; })}</g><path d="M34 46Q180 16 326 46" fill="none" stroke="rgb(255 255 255 / .28)" stroke-width="7" stroke-linecap="round"/><path id="bridgeDone" d="M34 46Q180 16 326 46" pathLength="100" stroke-dasharray="0 200" fill="none" stroke="#ffb21e" stroke-width="7" stroke-linecap="round"/>
  <g transform="translate(6 24)"><path d="M3 12h22v18H3z" fill="#f0b64a"/><path d="M1 2h26l3 10H-2z" fill="#d8432f"/><path d="M9 2h7v10H8zM22 2h5l3 10h-7z" fill="#fff6e3"/><rect x="9" y="17" width="10" height="13" fill="#5b341e"/></g>
  <g transform="translate(328 18)"><path d="M4 0v38" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M5 2h22l-6 8 6 8H5z" fill="#ffb21e"/></g>
  <g id="walker"><circle r="13" fill="#fff"/><g transform="translate(-10.5 -9.5) scale(.235)">${keeper.replace('class="wave"', 'opacity="0"').replace(/<path d="M6 112c[^>]+>/, "")}</g></g>`);
