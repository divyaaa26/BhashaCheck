const $ = (id) => document.getElementById(id);

async function loadLanguages() {
  const languages = await (await fetch("/api/languages")).json();
  for (const [code, name] of Object.entries(languages)) {
    $("answers").insertAdjacentHTML("beforeend",
      `<label for="${code}">${name}</label><textarea id="${code}" data-code="${code}"></textarea>`);
  }
}

function showResults(data) {
  let html = `<div class="card"><h2>Average score: ${data.average}/100</h2></div>`;

  for (const r of Object.values(data.results)) {
    const rows = Object.entries(r.scores).map(([name, value]) =>
      value === null
        ? `<p>${name}: not available</p>`
        : `<p>${name}: ${value}%</p><progress max="100" value="${value}"></progress>`
    ).join("");

    html += `<div class="card">
      <h2>${r.language_name}: ${r.overall}/100</h2>
      <h3 class="${r.verdict.split(" ")[0]}">${r.verdict}</h3>
      ${rows}
    </div>`;
  }
  $("results").innerHTML = html;
}

async function loadHistory() {
  const items = await (await fetch("/api/history")).json();
  $("history").replaceChildren(...items.map((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.question} - ${item.result.average}/100`;
    return li;
  }));
}

$("evaluate").addEventListener("click", async () => {
  const answers = {};
  document.querySelectorAll("[data-code]").forEach((box) => {
    if (box.value.trim()) answers[box.dataset.code] = box.value.trim();
  });

  $("evaluate").disabled = true;
  $("status").textContent = "Evaluating...";

  try {
    const response = await fetch("/api/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: $("question").value,
        reference: $("reference").value,
        answers,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    showResults(data);
    await loadHistory();
    $("status").textContent = "Done. Scroll down to see results.";
  } catch (error) {
    $("status").textContent = "Error: " + error.message;
  }
  $("evaluate").disabled = false;
});

loadLanguages();
loadHistory();