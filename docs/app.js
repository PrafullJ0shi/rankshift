"use strict";

function row(dl, key, value) {
  const dt = document.createElement("dt");
  dt.textContent = key;
  const dd = document.createElement("dd");
  dd.textContent = value;
  dl.append(dt, dd);
}

fetch("./data/live-summary.json")
  .then((r) => r.json())
  .then((s) => {
    const dl = document.getElementById("live");
    row(dl, "Network", s.network);
    row(dl, "Endpoint", s.endpoint);
    row(dl, "Subnet", `${s.subnet && s.subnet.name ? s.subnet.name : ""} (netuid ${s.netuid})`);
    row(dl, "Block", String(s.block));
    row(dl, "Fetched at (UTC)", s.fetched_at);
    row(dl, "SDK", String(s.sdk || ""));
    row(dl, "Neurons", String(s.counts.neurons));
    row(dl, "Validator permits", String(s.counts.validators));
    row(dl, "Active", String(s.counts.active));
    row(dl, "Non-zero incentive", String(s.counts.incentive_nonzero));
    row(dl, "Non-zero emission", String(s.counts.emission_nonzero));
    document.getElementById("live-note").textContent = s.note;
    const tb = document.querySelector("#top tbody");
    for (const n of s.top_emission || []) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${n.uid}</td><td>${n.emission} ${n.emission_unit || ""}</td><td>${n.validator_permit ? "yes" : "no"}</td>`;
      tb.append(tr);
    }
  });

fetch("./data/fixture-brief.md")
  .then((r) => r.text())
  .then((md) => { document.getElementById("brief").textContent = md; });
