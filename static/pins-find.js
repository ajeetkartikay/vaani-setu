// Looks a PIN code up in the bundled list. Everything stays on the page.
import { DATA } from "./pins.js";

const byPin = new Map();
for (const [state, rows] of Object.entries(DATA)) for (const [district, steps] of Object.entries(rows)) { let pin = 0; for (const s of steps.split(" ")) { pin += parseInt(s, 36); const key = String(pin); if (byPin.has(key)) byPin.get(key).push({ state, district }); else byPin.set(key, [{ state, district }]); } }
/** The places that use this PIN code: [{ state, district }], usually one. */
export const lookup = (pin) => byPin.get(pin) || [];
export const districts = (state) => Object.keys(DATA[state] || {});
