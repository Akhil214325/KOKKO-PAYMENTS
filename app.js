"use strict";
const $ = id => document.getElementById(id);
const n = x => Number(x).toLocaleString("en-IE");
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };

function bars(box, items, max) {
  box.replaceChildren(...items.map(([label, value, strong]) => {
    const row = el("div", null, "bar" + (strong ? " strong" : ""));
    const track = el("div", null, "track"), fill = el("div", null, "fill");
    fill.style.width = (100 * value / max) + "%";
    track.append(fill);
    row.append(el("span", label), track, el("b", value.toFixed(1) + "%"));
    return row;
  }));
}

fetch("summary.json").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(show).catch(() => {
  $("answer").textContent = "The stored summary could not be loaded. Open this page from its web address, not as a file on your computer.";
});

function show(s) {
  const F = Object.fromEntries(s.findings.map(f => [f.id, f]));
  const src = f => `Source: ${f.file}. Filter: ${f.filter}. Label: ${f.evidence_label}; ${f.type}.`;
  const h = F.F3.values, w = F.F7.values, need = F.F4.values, e = F.F5.values;

  $("answer").textContent = `Yes, in two phases. ${n(h.complaints)} failed automated complaints (${h.pct_of_unresolved_automated}%) never reached a person, because today's rule only passes on high-complexity ones.`;
  $("hf").textContent = h.pct_of_unresolved_automated + "%";
  $("hfText").textContent = ` of unresolved automated complaints never reached a person: ${n(h.complaints)} of ${n(h.unresolved_automated)}. ${n(h.never_contacted_again)} of those customers never got in touch again.`;
  $("hfSrc").textContent = src(F.F3) + " Bars: the same complaints divided by all Automated complaints, by support_need.";
  bars($("needBars"), Object.entries(need).map(([k, v]) => [k, v.pct_of_automated, k !== "Standard"]), 40);

  const opts = {
    now: [`People handle ${n(w.cases_people_handle_now)} complaints. ${n(h.complaints)} failed automated complaints stay with nobody.`, "Only high-complexity failures are passed on."],
    p1: [`${n(w.phase_1_cases)} more cases go to people: ${w.phase_1_extra_pct}% more than now.`, "Unresolved complaints from customers with a language or accessibility need go first."],
    all: [`${n(w.extra_cases)} more cases go to people: ${w.extra_pct}% more than now, about ${w.extra_cases_per_day} a day.`, "Every unresolved automated complaint goes to a person."]
  };
  const pick = () => {
    const o = opts[document.querySelector("input[name=opt]:checked").value];
    $("optOut").replaceChildren(el("strong", o[0]), el("p", o[1]));
  };
  document.querySelectorAll("input[name=opt]").forEach(r => r.addEventListener("change", pick)); pick();
  $("optSrc").textContent = src(F.F7);

  bars($("escBars"), [["Escalated", e.escalated_resolved_pct], ["Not escalated", e.not_escalated_resolved_pct], ["Handled by a person from the start", e.human_handled_resolved_pct, true]], 100);
  $("escText").textContent = `Share resolved. Escalated cases look worse because ${n(e.escalated_after_automation_failed)} of them reached a person only after automation had already failed. The gap does not show that people do worse.`;
  $("escSrc").textContent = src(F.F5);

  const words = k => k.replace(/_/g, " ").replace(/\bpct\b/g, "%");
  const flat = v => Object.entries(v).map(([k, x]) => typeof x === "object"
    ? `${k}: ${n(x.complaints)} of ${n(x.automated_complaints)} (${x.pct_of_automated}%)` : `${words(k)}: ${n(x)}`);
  $("all").replaceChildren(...s.findings.map(f => {
    const d = el("details"), ul = el("ul");
    flat(f.values).forEach(t => ul.append(el("li", t)));
    d.append(el("summary", `${f.id}. ${f.question}`), ul, el("p", src(f), "src"));
    return d;
  }));
  $("cannot").replaceChildren(...s.cannot_tell.map(t => el("li", t)));
  $("rows").textContent = n(s.rows);
  $("period").textContent = s.period.join(" to ");
}

/* Voice route: simulated, stored in this browser only */
const T = {
  en: { title: "Raise a concern", intro: "Is your complaint unresolved, or did you need a person and not get one? Tell us here.",
    what: "What went wrong?", whats: ["I need to speak to a person", "My complaint was not fixed", "I could not understand or use the service", "Something else"],
    how: "How should we contact you?", hows: ["Phone", "Text message", "Email", "Letter", "Text relay or interpreter"],
    text: "Tell us in your own words, in any language", priv: "Please do not include card numbers, passwords or health details.",
    send: "Send concern", ok: "Saved. Your reference is", mine: "Your concerns", none: "None yet.", status: "Received. Waiting for a person.", del: "Delete" },
  pl: { title: "Zgłoś problem", intro: "Twoja reklamacja nie została rozwiązana albo nie udało Ci się porozmawiać z człowiekiem? Napisz do nas tutaj.",
    what: "Co poszło nie tak?", whats: ["Chcę porozmawiać z człowiekiem", "Moja reklamacja nie została rozwiązana", "Nie rozumiem usługi lub nie mogę z niej korzystać", "Coś innego"],
    how: "Jak mamy się z Tobą skontaktować?", hows: ["Telefon", "SMS", "E-mail", "List", "Tłumacz lub przekaz tekstowy"],
    text: "Opisz to własnymi słowami, w dowolnym języku", priv: "Nie podawaj numerów kart, haseł ani informacji o zdrowiu.",
    send: "Wyślij zgłoszenie", ok: "Zapisano. Twój numer zgłoszenia:", mine: "Twoje zgłoszenia", none: "Brak zgłoszeń.", status: "Otrzymano. Czeka na pracownika.", del: "Usuń" },
  ro: { title: "Semnalează o problemă", intro: "Reclamația ta nu a fost rezolvată sau nu ai putut vorbi cu o persoană? Scrie-ne aici.",
    what: "Ce nu a mers bine?", whats: ["Vreau să vorbesc cu o persoană", "Reclamația mea nu a fost rezolvată", "Nu am putut înțelege sau folosi serviciul", "Altceva"],
    how: "Cum să te contactăm?", hows: ["Telefon", "SMS", "E-mail", "Scrisoare", "Interpret sau mesaje text"],
    text: "Spune-ne cu cuvintele tale, în orice limbă", priv: "Te rugăm să nu incluzi numere de card, parole sau informații despre sănătate.",
    send: "Trimite", ok: "Salvat. Numărul tău de referință este", mine: "Problemele semnalate de tine", none: "Niciuna încă.", status: "Primită. Așteaptă o persoană.", del: "Șterge" }
};
const KEY = "kokko_concerns";
let mem = [];
try { mem = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { /* storage blocked: keep in memory */ }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) { /* in memory only */ } };
let t = T.en, lang = "en";

function options(sel, list) { const i = Math.max(sel.selectedIndex, 0); sel.replaceChildren(...list.map((x, k) => { const o = el("option", x); o.value = k; return o; })); sel.selectedIndex = i; }
function form() {
  $("concern").lang = lang;
  $("cTitle").textContent = t.title; $("cIntro").textContent = t.intro; $("lWhat").textContent = t.what; $("lHow").textContent = t.how;
  $("lText").textContent = t.text; $("cPriv").textContent = t.priv; $("cSend").textContent = t.send; $("cMine").textContent = t.mine;
  options($("cWhat"), t.whats); options($("cHow"), t.hows); list();
}
function list() {
  $("cList").replaceChildren(...(mem.length ? mem.map(c => {
    const d = el("div", null, "case"), b = el("button", t.del, "plain");
    b.type = "button"; b.setAttribute("aria-label", `${t.del} ${c.ref}`);
    b.onclick = () => { mem = mem.filter(x => x.ref !== c.ref); save(); list(); };
    d.append(el("strong", c.ref), el("span", " " + c.when, "small"), el("p", `${t.whats[c.what]}. ${t.hows[c.how]}.`), el("p", c.text), el("p", t.status, "status"), b);
    return d;
  }) : [el("p", t.none)]));
  $("mgr").textContent = mem.length >= 3 ? `${mem.length} concerns raised.` : "Fewer than three concerns, so no count is shown.";
}
document.querySelectorAll("input[name=lang]").forEach(r => r.addEventListener("change", () => { lang = r.value; t = T[lang]; $("cMsg").textContent = ""; form(); }));
$("cForm").addEventListener("submit", ev => {
  ev.preventDefault();
  const text = $("cText").value.trim(); if (!text) return;
  let ref; do { ref = "KC-" + Math.floor(100000 + Math.random() * 900000); } while (mem.some(c => c.ref === ref));
  mem.unshift({ ref, when: new Date().toLocaleString("en-IE", { dateStyle: "medium", timeStyle: "short" }), what: +$("cWhat").value, how: +$("cHow").value, text });
  save(); $("cText").value = ""; $("cMsg").textContent = `${t.ok} ${ref}.`; list();
});
form();
