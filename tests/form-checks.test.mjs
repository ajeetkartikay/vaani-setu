// Run with: node --test tests/form-checks.test.mjs
import test from "node:test"; import assert from "node:assert/strict"; import * as C from "../static/form-checks.js";
const now = { today: "2026-12-25" }, kind = (r) => (r === null ? "ok" : r.bad ? "bad" : "warn"), is = (r, k) => assert.equal(kind(r), k, JSON.stringify(r));
test("PAN", () => { const d = { first: "Ramesh", last: "Sharma" }; is(C.pan("ABCPS1234K", d), "ok"); is(C.pan("ABCPK1234K", d), "warn"); is(C.pan("ABCCS1234K", d), "bad"); is(C.pan("ABCPS123K", d), "bad"); is(C.pan("ABCPS0000K", d), "bad"); is(C.pan("ABCPS0000K", { ...d, sample: true }), "ok"); is(C.pan("ABCPR1234K", { first: "Ramesh" }), "ok"); });
test("mobile", () => { for (const v of ["+91 98765 43210", "098765-43210", "9876543210", "919876543210"]) { assert.equal(C.clean.mobile(v), "9876543210"); } is(C.mobile("9876543210"), "ok"); is(C.mobile("5876543210"), "bad"); is(C.mobile("987654321"), "bad"); is(C.mobile("9999999999"), "bad"); assert.equal(C.clean.mobile("9198765432"), "9198765432"); });
test("email", () => { is(C.email("a.b@gmail.com"), "ok"); is(C.email("a@shop.co.in"), "ok"); is(C.email("a@gmial.com"), "warn"); is(C.email("a@gmail"), "bad"); is(C.email("agmail.com"), "bad"); });
test("dates", () => {
  is(C.born("1984-06-12", {}, now), "ok"); is(C.born("2008-12-25", {}, now), "ok"); is(C.born("2008-12-26", {}, now), "warn"); is(C.born("2027-01-01", {}, now), "bad"); is(C.born("1984-02-31", {}, now), "bad"); is(C.born("1890-01-01", {}, now), "bad");
  is(C.began("2019-04-01", { born: "1984-06-12" }, now), "ok"); is(C.began("1980-01-01", { born: "1984-06-12" }, now), "bad"); is(C.began("2027-01-01", {}, now), "warn");
  is(C.liable("2026-11-25", {}, now), "ok"); is(C.liable("2026-11-24", {}, now), "warn"); is(C.liable("2026-12-26", {}, now), "bad"); is(C.liable("2019-03-31", { began: "2019-04-01" }, now), "bad");
});
test("PIN code and State", () => { is(C.pin("226018", "Uttar Pradesh"), "ok"); is(C.pin("800001", "Uttar Pradesh"), "warn"); is(C.pin("800001", "Bihar"), "ok"); is(C.pin("022601", "Bihar"), "bad"); is(C.pin("22601", "Bihar"), "bad"); });
test("bank and HSN", () => { is(C.ifsc("SBIN0001234"), "ok"); is(C.ifsc("SBINO001234"), "bad"); is(C.account("123456789"), "ok"); is(C.account("12345"), "warn"); is(C.account("12A45"), "bad"); is(C.same("1", { account: "2" }), "bad"); is(C.hsn("1905"), "ok"); is(C.hsn("190"), "bad"); });
test("names", () => { is(C.name("Ramesh K. D'Souza"), "ok"); is(C.name("रमेश"), "bad"); is(C.english("हज़रतगंज"), "warn"); });
